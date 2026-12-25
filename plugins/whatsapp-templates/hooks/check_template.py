"""PreToolUse hook: block create_template when the template breaks a limit Meta documents."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from template_rules import FIX, lint  # noqa: E402


def template_of(args):
    """Servers name the argument differently, so look for the object that has components."""
    for v in [args, *args.values()]:
        if isinstance(v, str):
            try:
                v = json.loads(v)
            except ValueError:
                continue
        if isinstance(v, dict) and "components" in v:
            return v
    return None


if __name__ == "__main__":
    event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    template = template_of(event.get("tool_input") or {})
    broken = lint(template) if template else []
    if broken:
        lines = "\n".join(f"- {FIX[b]}" for b in dict.fromkeys(broken))
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Not submitted: Meta doesn't accept this template. Fix these, submit again, "
                                        f"and tell the user what you changed from their request:\n{lines}"}}))
