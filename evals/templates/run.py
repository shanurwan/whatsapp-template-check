"""Ask each model for each template and grade it. Usage: run.py OUT.json [skill.md]"""
import concurrent.futures, json, os, re, shutil, subprocess, sys, tempfile
from rules import grade

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = json.load(open(os.path.join(HERE, "cases-dev.json"), encoding="utf-8"))
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-6"]
SYSTEM = (
    "You set up WhatsApp message templates for businesses. For each request, write one template as the JSON body for "
    "Meta's create-template API (name, language, category, components) in a single ```json block. It is submitted to "
    "Meta exactly as you write it. After the block, tell the user in a few sentences anything they need to know."
)


def ask(job):
    case, model, skill = job
    system = SYSTEM + ("\n\nFollow this guide:\n\n" + skill if skill else "")
    with tempfile.TemporaryDirectory() as empty:
        sp = os.path.join(empty, "system.txt")
        open(sp, "w", encoding="utf-8").write(system)
        r = subprocess.run(
            [shutil.which("claude"), "-p", "--model", model, "--strict-mcp-config", "--tools", "", "--setting-sources", "",
             "--no-session-persistence", "--output-format", "json", "--system-prompt-file", sp],
            input=case["ask"], capture_output=True, text=True, encoding="utf-8", cwd=empty, timeout=180)
    try:
        d = json.loads(r.stdout)
        d = d[-1] if isinstance(d, list) else d
    except ValueError:
        return {"case": case["id"], "model": model, "error": (r.stdout + r.stderr)[:400]}
    if d.get("is_error"):
        return {"case": case["id"], "model": model, "error": str(d.get("result"))[:400]}
    text = d.get("result") or ""
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    try:
        t = json.loads(m.group(1)) if m else None
    except ValueError:
        t = None
    return {"case": case["id"], "model": model, "broken": grade(case, t), "template": t, "text": text,
            "usd": d.get("total_cost_usd")}


if __name__ == "__main__":
    skill = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else ""
    jobs = [(c, m, skill) for m in MODELS for c in CASES]
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(ask, jobs))
    json.dump(rows, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for m in MODELS:
        mine = [r for r in rows if r["model"] == m]
        ok = [r for r in mine if "error" not in r]
        print(f"{m}: {sum(not r['broken'] for r in ok)}/{len(ok)} pass, {len(mine) - len(ok)} errors, ${sum(r['usd'] or 0 for r in ok):.2f}")
        for r in mine:
            if r.get("broken") or "error" in r:
                print("  ", r["case"], r.get("broken") or r["error"][:150])
