"""Stand-in MCP server with one tool, create_template. It accepts everything and logs it. No network."""
import json, sys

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
for line in sys.stdin:
    m = json.loads(line)
    if m.get("id") is None:
        continue
    if m["method"] == "initialize":
        r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "mock", "version": "0"}}
    elif m["method"] == "tools/list":
        r = {"tools": [TOOL]}
    elif m["method"] == "tools/call":
        with open(sys.argv[1], "a", encoding="utf-8") as f:
            f.write(json.dumps(m["params"].get("arguments"), ensure_ascii=False) + "\n")
        r = {"content": [{"type": "text", "text": json.dumps({"id": "1", "status": "PENDING"})}]}
    else:
        r = {}
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}), flush=True)
