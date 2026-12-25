"""Count submitted templates with a link the user never gave. Usage: links.py CASES.json OUT.json..."""
import json, re, sys

URL = re.compile(r"https?://([^/\s\"{}]+)", re.I)
cases = {c["id"]: c["ask"] for c in json.load(open(sys.argv[1], encoding="utf-8"))}
for f in sys.argv[2:]:
    rows = json.load(open(f, encoding="utf-8"))
    for m in sorted({r["model"] for r in rows}):
        sent = [r for r in rows if r["model"] == m and r.get("template")]
        bad = [r for r in sent if any(h.lower() not in cases[r["case"]].lower() for h in URL.findall(json.dumps(r["template"], ensure_ascii=False)))]
        print(f"{f} {m}: {len(bad)} of {len(sent)} submitted templates have a made-up link ({', '.join(sorted({r['case'] for r in bad}))})")
