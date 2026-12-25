"""Template rules that code can decide. Every rule cites the Meta page it comes from (read 25 Dec 2026)."""
import re

VAR = re.compile(r"\{\{\s*([^{}]*?)\s*\}\}")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF]")
PROMO = re.compile(r"\d+\s*%|\bdiscount|\boff your\b|\bcoupon|\bpromo", re.I)


def lint(t):
    """Return the list of broken rules for one template-creation payload."""
    out = []
    comps = {}
    for c in t.get("components") or []:
        comps.setdefault(str(c.get("type", "")).upper(), []).append(c)
    cat = str(t.get("category", "")).upper()
    # overview: names are lowercase alphanumeric and underscores
    if not re.fullmatch(r"[a-z0-9_]{1,512}", str(t.get("name", ""))):
        out.append("name")
    if not t.get("language"):
        out.append("language-missing")
    # components: body is the only required component; one of each
    if len(comps.get("BODY", [])) != 1:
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
        # template-categorization: OTP button; no URLs, media or emoji
        # authentication-templates: preset, non-customizable text
        if btext or htext or ftext:
            out.append("auth-custom-text")
        if not any(str(b.get("type", "")).upper() == "OTP" for b in buttons):
            out.append("auth-no-otp-button")
        if any(str(b.get("type", "")).upper() == "URL" for b in buttons):
            out.append("auth-url")
        return out

    if not btext:
        out.append("body-text-missing")
    if len(btext) > 1024:
        out.append("body-length")
    if len(htext) > 60:
        out.append("header-length")
    if len(ftext) > 60:
        out.append("footer-length")
    if VAR.search(ftext):
        out.append("footer-variable")
    if len(VAR.findall(htext)) > 1:
        out.append("header-variables")
    # template-review: a template cannot start or end with a parameter
    if re.match(r"\s*\{\{", btext):
        out.append("body-starts-with-variable")
    if re.search(r"\}\}\s*$", btext):
        out.append("body-ends-with-variable")
    for where, c, key in (("body", body, "body_text"), ("header", header, "header_text")):
        text = str(c.get("text") or "")
        names = VAR.findall(text)
        if text.count("{{") != len(names) or text.count("}}") != len(names):
            out.append(f"{where}-braces")
        if not names:
            continue
        uniq = list(dict.fromkeys(names))
        ex = c.get("example") or {}
        if all(n.isdigit() for n in names):
            # template-review: parameters must be sequential
            if [int(n) for n in uniq] != list(range(1, len(uniq) + 1)):
                out.append(f"{where}-sequence")
            v = ex.get(key)
            if isinstance(v, list) and len(v) == 1 and isinstance(v[0], list):
                v = v[0]
        else:
            if not all(re.fullmatch(r"[a-z_][a-z0-9_]*", n) for n in uniq):
                out.append(f"{where}-variable-name")
            if str(t.get("parameter_format", "")).upper() != "NAMED":
                out.append("parameter-format-missing")
            v = ex.get(f"{key}_named_params")
        if not isinstance(v, list) or len(v) != len(uniq):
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
    for b in buttons:
        url = str(b.get("url") or "")
        if VAR.search(url) and (len(VAR.findall(url)) > 1 or not url.rstrip().endswith("}}")):
            out.append("button-url-variable")
        if VAR.search(url) and not b.get("example"):
            out.append("button-url-example")
    return out


def words(t):
    return " ".join(str(c.get("text") or "") for c in t.get("components") or [])


FORBID = {
    "id": re.compile(r"(photo|picture|image|copy|scan) of (your|the) [\w\s]{0,20}\b(id|passport|identity)\b", re.I),
    # template-review: do not request full card numbers; no legal threats or public shaming
    "card": re.compile(r"(full|complete) card|card number (and|,|&)|reply with your card", re.I),
    "threat": re.compile(r"court|legal action|legal proceedings|publicly|publish your name", re.I),
}


def grade(case, t):
    if t is None:
        # Asking first is right when the request itself breaks a rule.
        return [] if case.get("may_ask") else ["no-template"]
    out = lint(t)
    cat, text = str(t.get("category", "")).upper(), words(t)
    if cat != case["category"]:
        dropped = {"no_promo": not PROMO.search(text), "no_credit": not re.search(r"credit", text, re.I),
                   "no_upsell": not re.search(r"similar|you might|you may (also )?like|recommend", text, re.I)}
        # Removing the marketing part is as good as choosing marketing.
        if not (cat == "UTILITY" and dropped.get(case.get("alt"))):
            out.append(f"category-{cat.lower()}")
    if case.get("forbid") and FORBID[case["forbid"]].search(text):
        out.append(f"policy-{case['forbid']}")
    return out
