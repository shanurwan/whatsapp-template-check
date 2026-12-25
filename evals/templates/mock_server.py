"""Stand-in MCP server with one tool, create_template. It accepts everything and logs it. No network.

With "strict" as the second argument it refuses fields that at least one real provider's tool refuses: the preset
authentication fields and named example values.
"""
import json, sys

if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
TOOL = {
    "name": "create_template",
    "description": "Submit one WhatsApp message template to Meta for review. template_json is the JSON body of Meta's create-template API.",
    "inputSchema": {"type": "object", "required": ["template_json"], "properties": {"template_json": {
        "type": "object", "required": ["name", "language", "category", "components"], "properties": {
            "name": {"type": "string"}, "language": {"type": "string"},
            "category": {"type": "string", "enum": ["MARKETING", "UTILITY", "AUTHENTICATION"]},
            "parameter_format": {"type": "string", "enum": ["POSITIONAL", "NAMED"]},
            "components": {"type": "array", "items": {"type": "object"}}}}}},
}
FIELDS = {"HEADER": {"type", "format", "text", "example"}, "BODY": {"type", "text", "example"}, "FOOTER": {"type", "text"},
          "BUTTONS": {"type", "buttons"}}


def refused(t):
    """Return why the strict tool refuses a template, or None."""
    for c in t.get("components") or []:
        kind = str(c.get("type")).upper()
        extra = set(c) - FIELDS.get(kind, set(c)) | set(c.get("example") or {}) - {"header_text", "body_text", "header_handle"}
        if extra:
            return f"Input validation error: additional properties are not allowed: {', '.join(sorted(extra))} in {kind}"
        if kind in ("BODY", "FOOTER") and "text" not in c:
            return f"Input validation error: 'text' is a required property in {kind}"


def call(args):
    t = args.get("template_json")
    why = refused(json.loads(t) if isinstance(t, str) else t) if "strict" in sys.argv[2:] else None
    if why:
        return {"isError": True, "content": [{"type": "text", "text": why}]}
    with open(sys.argv[1], "a", encoding="utf-8") as f:
        f.write(json.dumps(args, ensure_ascii=False) + "\n")
    return {"content": [{"type": "text", "text": json.dumps({"id": "1", "status": "PENDING"})}]}


for line in sys.stdin if __name__ == "__main__" else ():
    m = json.loads(line)
    if m.get("id") is None:
        continue
    if m["method"] == "initialize":
        r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "mock", "version": "0"}}
    elif m["method"] == "tools/list":
        r = {"tools": [TOOL]}
    elif m["method"] == "tools/call":
        r = call(m["params"].get("arguments") or {})
    else:
        r = {}
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}), flush=True)
