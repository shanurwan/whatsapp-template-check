"""PreToolUse hook: deny a create-template call when the template breaks a limit Meta documents.

If the check itself fails, it denies the call too. An unchecked template should not go out looking checked.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TYPES = ("HEADER", "BODY", "FOOTER", "BUTTONS")


def templates_in(value):
    """Servers wrap the template differently, so find every WhatsApp template at any depth."""
    if isinstance(value, str) and "components" in value and value.lstrip()[:1] in ("{", "[", '"'):
        try:
            value = json.loads(value)
        except ValueError:
            yield {}  # meant to be a template, but not readable
            return
        yield from templates_in(value)
    elif isinstance(value, list):
        for v in value:
            yield from templates_in(v)
    elif isinstance(value, dict):
        t = dict(value)
        if isinstance(t.get("components"), str):
            try:
                t["components"] = json.loads(t["components"])
            except ValueError:
                pass
        if is_whatsapp(t):
            yield t
        else:
            for v in value.values():
                yield from templates_in(v)


def is_whatsapp(t):
    """Other products have templates too, so look for fields that WhatsApp templates use."""
    if t.get("library_template_name"):
        return False  # Meta wrote the text
    comps = t.get("components")
    known = isinstance(comps, list) and any(isinstance(c, dict) and str(c.get("type")).upper() in TYPES for c in comps)
    category = str(t.get("category")).upper() in ("MARKETING", "UTILITY", "AUTHENTICATION")
    return known or category and any(k in t for k in ("language", "languages", "components"))


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": f"Blocked by a local check. Meta has not seen or rejected this template. {reason}"}}))


def main():
    from template_rules import FIX, lint

    event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    broken = [b for t in templates_in(event.get("tool_input")) for b in lint(t)]
    if broken:
        lines = "\n".join(f"- {FIX[b]}" for b in dict.fromkeys(broken))
        deny("It breaks limits in Meta's documentation. Fix these, submit again, and tell the user what you changed "
             f"from their request:\n{lines}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        deny(f"The check failed ({type(e).__name__}), so the template was not checked. Tell the user.")
