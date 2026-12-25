"""PreToolUse hook: deny a create-template call when the template breaks a limit Meta documents.

If the check itself fails, it denies the call too. An unchecked template should not go out looking checked.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def templates_in(value, depth=0):
    """Servers wrap the template differently, so find every object that has components."""
    if depth > 6:
        return
    if isinstance(value, str) and "components" in value:
        try:
            value = json.loads(value)
        except ValueError:
            return
    if isinstance(value, dict):
        if "components" in value:
            t = dict(value)
            if isinstance(t["components"], str):
                try:
                    t["components"] = json.loads(t["components"])
                except ValueError:
                    pass
            yield t
            return
        value = list(value.values())
    if isinstance(value, (list, str)):
        for v in value if isinstance(value, list) else [value] if depth < 6 and "components" in value else []:
            yield from templates_in(v, depth + 1)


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
