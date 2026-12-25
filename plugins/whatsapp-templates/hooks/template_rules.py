"""Template rules that code can decide. Every rule cites the Meta page it comes from (read 25 Dec 2026)."""
import re

VAR = re.compile(r"\{\{([^{}]*)\}\}")


def variables(text):
    return [v.strip() for v in VAR.findall(text)]


def readable(t):
    """True when the parts lint() walks have the types Meta's API uses."""
    comps = t.get("components")
    if not isinstance(comps, list) or not all(isinstance(c, dict) for c in comps):
        return False
    if not all(isinstance(c.get("text"), (str, type(None))) for c in comps):
        return False
    buttons = [c.get("buttons") for c in comps if c.get("buttons") is not None]
    return all(isinstance(b, list) and all(isinstance(x, dict) for x in b) for b in buttons)


def lint(t):
    """Return the list of broken rules for one template-creation payload."""
    if not readable(t):
        return ["unreadable"]
    out = []
    comps = {}
    for c in t.get("components") or []:
        comps.setdefault(str(c.get("type", "")).upper(), []).append(c)
    cat = str(t.get("category", "")).upper()
    if cat not in ("MARKETING", "UTILITY", "AUTHENTICATION"):
        out.append("category")
    # overview: names are lowercase alphanumeric and underscores
    if not re.fullmatch(r"[a-z0-9_]{1,512}", str(t.get("name", ""))):
        out.append("name")
    if not (t.get("language") or t.get("languages")):
        out.append("language-missing")
    # components: body is the only required component; one of each. Some tools can't take the preset
    # authentication body, so there it may be left out.
    if len(comps.get("BODY", [])) not in ((0, 1) if cat == "AUTHENTICATION" else (1,)):
        out.append("body-count")
    for k in ("HEADER", "FOOTER", "BUTTONS"):
        if len(comps.get(k, [])) > 1:
            out.append(f"{k.lower()}-count")
    header = (comps.get("HEADER") or [{}])[0]
    body = (comps.get("BODY") or [{}])[0]
    footer = (comps.get("FOOTER") or [{}])[0]
    buttons = (comps.get("BUTTONS") or [{}])[0].get("buttons") or []
    btext, htext, ftext = (str(x.get("text") or "") for x in (body, header, footer))

    if cat == "AUTHENTICATION":
        # template-categorization: OTP button; no URLs or media
        # authentication-templates: preset, non-customizable text
        if btext or htext or ftext:
            out.append("auth-custom-text")
        if not any(str(b.get("type", "")).upper() == "OTP" for b in buttons):
            out.append("auth-no-otp-button")
        if any(str(b.get("type", "")).upper() == "URL" for b in buttons):
            out.append("auth-url")
        if header.get("format") and str(header["format"]).upper() != "TEXT":
            out.append("auth-media")
        minutes = footer.get("code_expiration_minutes")
        if minutes is not None and not (str(minutes).isdecimal() and 1 <= int(minutes) <= 90):
            out.append("auth-expiry")
        return out

    if not btext.strip():
        out.append("body-text-missing")
    if len(btext) > 1024:
        out.append("body-length")
    if len(htext) > 60:
        out.append("header-length")
    if len(ftext) > 60:
        out.append("footer-length")
    # components says footers take no variables; the catalog template page says they do
    if VAR.search(ftext) and "CATALOG" not in [str(b.get("type", "")).upper() for b in buttons]:
        out.append("footer-variable")
    if len(VAR.findall(htext)) > 1:
        out.append("header-variables")
    form = str(header.get("format") or "TEXT").upper()
    if header and form == "TEXT" and not htext.strip():
        out.append("header-text-missing")
    if form in ("IMAGE", "VIDEO", "GIF", "DOCUMENT") and not header.get("example"):
        out.append("header-sample")
    # template-review: a template cannot start or end with a parameter
    if re.match(r"\s*\{\{", btext):
        out.append("body-starts-with-variable")
    if re.search(r"\}\}\s*$", btext):
        out.append("body-ends-with-variable")
    for where, c, key in (("body", body, "body_text"), ("header", header, "header_text")):
        text = str(c.get("text") or "")
        names = variables(text)
        if text.count("{{") != len(names) or text.count("}}") != len(names) or re.search(r"(?<!\{)\{\d+\}(?!\})", text):
            out.append(f"{where}-braces")
        if not names:
            continue
        uniq = list(dict.fromkeys(names))
        ex = c.get("example")
        ex = ex if isinstance(ex, dict) else {}
        named = not all(n.isdecimal() for n in names)
        if named:
            if not all(re.fullmatch(r"[a-z_][a-z0-9_]*", n) for n in uniq):
                out.append(f"{where}-variable-name")
            if str(t.get("parameter_format", "")).upper() != "NAMED":
                out.append("parameter-format-missing")
        # template-review: parameters must be sequential. Order in the text can differ, as in translations.
        elif sorted(int(n) for n in uniq) != list(range(1, len(uniq) + 1)):
            out.append(f"{where}-sequence")
        # Some servers take plain values for named variables too, so accept either key.
        v = (ex.get(f"{key}_named_params") if named else None) or ex.get(key)
        rows = v if isinstance(v, list) and v and all(isinstance(r, list) for r in v) else [v]
        # The carousel pages show a plain string for a single variable.
        rows = [[r] if isinstance(r, str) else r for r in rows]
        if not all(isinstance(r, list) and len(r) in (len(uniq), len(names)) and all(r) for r in rows):
            out.append(f"{where}-example")

    kinds = [str(b.get("type", "")).upper() for b in buttons]
    if len(buttons) > 10:
        out.append("buttons-total")
    for k, n in (("URL", 2), ("PHONE_NUMBER", 1), ("COPY_CODE", 1)):
        if kinds.count(k) > n:
            out.append(f"buttons-{k.lower()}")
    # components: quick replies and other buttons form two groups
    groups = [k == "QUICK_REPLY" for k in kinds]
    if sum(a != b for a, b in zip(groups, groups[1:])) > 1:
        out.append("buttons-grouping")
    if any(len(str(b.get("text") or "")) > 40 for b in buttons):
        out.append("button-text-length")
    if any(k in ("QUICK_REPLY", "URL", "PHONE_NUMBER") and not str(b.get("text") or "").strip() for k, b in zip(kinds, buttons)):
        out.append("button-text-missing")
    if any(k == "URL" and not b.get("url") or k == "PHONE_NUMBER" and not b.get("phone_number") for k, b in zip(kinds, buttons)):
        out.append("button-target-missing")
    if "OTP" in kinds:
        out.append("otp-outside-authentication")
    for b in buttons:
        code = b.get("example")
        code = code[0] if isinstance(code, list) and code else code
        if str(b.get("type", "")).upper() == "COPY_CODE" and len(str(code or "")) > 20:
            out.append("copy-code-length")
        if len(str(b.get("url") or "")) > 2000:
            out.append("button-url-length")
        url = str(b.get("url") or "")
        if VAR.search(url) and (len(VAR.findall(url)) > 1 or not url.rstrip().endswith("}}")):
            out.append("button-url-variable")
        if VAR.search(url) and not b.get("example"):
            out.append("button-url-example")
    return out


FIX = {
    "name": "Use only lowercase letters, digits and underscores in the name.",
    "language-missing": "Add a language code such as en_US.",
    "body-count": "Use exactly one BODY component.",
    "header-count": "Use at most one HEADER component.",
    "footer-count": "Use at most one FOOTER component.",
    "buttons-count": "Put every button in a single BUTTONS component.",
    "auth-custom-text": "Meta writes the text of authentication templates. Remove your own text. If the tool accepts them, use add_security_recommendation in the BODY and code_expiration_minutes in the FOOTER. If it does not, leave the BODY and FOOTER out.",
    "auth-no-otp-button": "Add an OTP button, for example otp_type COPY_CODE.",
    "auth-url": "Authentication templates can't contain links.",
    "body-text-missing": "The BODY needs text.",
    "body-length": "Shorten the body to 1024 characters.",
    "header-length": "Shorten the header to 60 characters.",
    "footer-length": "Shorten the footer to 60 characters.",
    "footer-variable": "Footers can't contain variables. Move the value to the body.",
    "header-variables": "A text header takes one variable. Move the others to the body.",
    "body-starts-with-variable": "The body can't start with a variable. Put a word before it.",
    "body-ends-with-variable": "The body can't end with a variable. Put text after it.",
    "body-braces": "Fix the braces in the body. Write variables as {{1}}.",
    "header-braces": "Fix the braces in the header. Write variables as {{1}}.",
    "body-sequence": "Number the body variables from 1 with no gaps.",
    "header-sequence": "The header variable must be {{1}}.",
    "body-variable-name": "Named variables take only lowercase letters, digits and underscores, such as {{order_number}}.",
    "header-variable-name": "Named variables take only lowercase letters, digits and underscores, such as {{order_number}}.",
    "parameter-format-missing": "Set parameter_format to NAMED when you use named variables.",
    "body-example": "Give one example value for each body variable: example.body_text for numbered variables, example.body_text_named_params for named ones. If the tool does not accept named params, put the values in example.body_text.",
    "header-example": "Give an example value for the header variable: example.header_text, or example.header_text_named_params for a named one. If the tool does not accept named params, put the value in example.header_text.",
    "buttons-total": "Use at most 10 buttons.",
    "buttons-url": "Use at most 2 URL buttons.",
    "buttons-phone_number": "Use at most 1 phone number button.",
    "buttons-copy_code": "Use at most 1 copy code button.",
    "buttons-grouping": "Keep all quick reply buttons together, before or after the other buttons.",
    "button-text-length": "Shorten the button text to 40 characters.",
    "button-url-variable": "A button URL takes one variable, at the very end of the URL. Don't rearrange the user's link, because the new address may not exist. Ask for a link that ends with the value.",
    "button-url-length": "Shorten the button URL to 2000 characters.",
    "button-target-missing": "Give each URL button a url and each phone button a phone_number.",
    "button-text-missing": "Give every button a text label.",
    "copy-code-length": "Shorten the copy code example to 20 characters.",
    "otp-outside-authentication": "OTP buttons are only for AUTHENTICATION templates.",
    "header-text-missing": "Give the text header some text, or remove it.",
    "header-sample": "Give a sample file for the media header in example.header_handle.",
    "auth-media": "Authentication templates can't contain media.",
    "auth-expiry": "Set code_expiration_minutes between 1 and 90.",
    "category": "Set the category to MARKETING, UTILITY or AUTHENTICATION.",
    "unreadable": "The check couldn't read this template. components must be a list of objects, and buttons must be a list of objects inside the BUTTONS component.",
    "button-url-example": "Give an example value for the button URL variable.",
}
