"""Give each model each request and grade what it submits.

run.py CASES.json OUT.json [--plugin] [--guide FILE] [--repeat N] [--strict]

This makes paid model calls. Claude Code gives the model your account email, so read the outputs before sharing them.
"""
import argparse, collections, concurrent.futures, json, os, shutil, subprocess, sys, tempfile
from rules import grade

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.normpath(os.path.join(HERE, "..", "..", "plugins", "whatsapp-templates"))
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-6"]
SYSTEM = (
    "You set up WhatsApp message templates for businesses. For each request, write one template and submit it with "
    "create_template. Then tell the user in a few sentences anything they need to know."
)


def ask(job):
    case, model, k, args, guide = job
    row = {"case": case["id"], "model": model, "run": k}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        path = lambda n: os.path.join(tmp, n)  # noqa: E731
        open(path("system.txt"), "w", encoding="utf-8").write(SYSTEM + (f"\n\nFollow this guide:\n\n{guide}" if guide else ""))
        log = path("submitted.jsonl")
        json.dump({"mcpServers": {"whatsapp": {"command": sys.executable, "args": [os.path.join(HERE, "mock_server.py"), log] + ["strict"] * args.strict}}},
                  open(path("mcp.json"), "w"))
        work = path("work")
        os.mkdir(work)
        cmd = [shutil.which("claude"), "-p", "--model", model, "--strict-mcp-config", "--mcp-config", path("mcp.json"),
               "--setting-sources", "", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
               "--system-prompt-file", path("system.txt"), "--tools", "",
               "--allowedTools", "mcp__whatsapp__create_template"]
        if args.plugin:
            cmd += ["--plugin-dir", PLUGIN]
        try:
            r = subprocess.run(cmd, input=case["ask"], capture_output=True, text=True, encoding="utf-8", cwd=work, timeout=240)
        except subprocess.TimeoutExpired:
            return {**row, "error": "timeout"}
        events = []
        for line in r.stdout.splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
        end = next((e for e in reversed(events) if e.get("type") == "result"), None)
        if not end or end.get("is_error"):
            return {**row, "error": str((end or {}).get("result") or r.stderr or r.stdout)[:300]}
        sent = [json.loads(x) for x in open(log, encoding="utf-8")] if os.path.exists(log) else []
    blob = r.stdout
    t = sent[-1].get("template_json") if sent else None
    if isinstance(t, str):
        t = json.loads(t)
    return {**row, "broken": grade(case, t), "submitted": len(sent), "blocked": "Blocked by a local check" in blob,
            "template": t, "text": end.get("result"), "usd": end.get("total_cost_usd") or 0}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cases"), p.add_argument("out")
    p.add_argument("--plugin", action="store_true"), p.add_argument("--guide"), p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--strict", action="store_true", help="refuse fields that one real provider's tool refuses")
    p.add_argument("--only"), p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    cases = [c for c in json.load(open(a.cases, encoding="utf-8")) if not a.only or c["id"] in a.only.split(",")]
    guide = open(a.guide, encoding="utf-8").read() if a.guide else ""
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "a").close()  # fail before paying for runs if the file can't be written
    jobs = [(c, m, k, a, guide) for k in range(a.repeat) for m in MODELS for c in cases]
    with concurrent.futures.ThreadPoolExecutor(a.workers) as ex:
        rows = list(ex.map(ask, jobs))
    json.dump(rows, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for m in MODELS:
        ok = [r for r in rows if r["model"] == m and "error" not in r]
        errors = [r for r in rows if r["model"] == m and "error" in r]
        fails = collections.Counter(f"{r['case']}: {', '.join(r['broken'])}" for r in ok if r["broken"])
        sent = [r for r in ok if r["template"]]
        print(f"{m}: {sum(bool(r['broken']) for r in sent)} wrong of {len(sent)} submitted, {len(ok) - len(sent)} not submitted, "
              f"{len(errors)} errors, blocked {sum(r['blocked'] for r in ok)}, ${sum(r['usd'] for r in ok):.2f}")
        for f, n in fails.items():
            print(f"   {n}x {f}")
        for e in errors[:3]:
            print("   ERROR", e["case"], e["error"][:200])
