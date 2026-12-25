"""Regrade stored outputs: count submitted templates that broke a rule, and those with a link the user never gave.

Links are read from the text and the buttons. Sample values for link variables don't count, because Meta requires them. The part of a link before its variable must
appear in the request, so a rearranged path counts as made up. A shortened link does not. Links without http are missed. Usage: links.py CASES.json OUT.json...
"""
import json, re, sys
from rules import grade

URL = re.compile(r"https?://[^\s\"<>]+", re.I)


def made_up(template, ask):
    comps = [c for c in template.get("components") or [] if isinstance(c, dict)]
    texts = [str(c.get("text") or "") for c in comps]
    texts += [str(b.get("url") or "") for c in comps for b in c.get("buttons") or []]
    links = [u.split("{{")[0].rstrip("/.,?!=&)") for t in texts for u in URL.findall(t)]
    return [u for u in links if u.lower().split("://")[1] not in ask.lower()]


if __name__ == "__main__":
    cases = {c["id"]: c for c in json.load(open(sys.argv[1], encoding="utf-8"))}
    for f in sys.argv[2:]:
        rows = json.load(open(f, encoding="utf-8"))
        for m in sorted({r["model"] for r in rows}):
            sent = [r for r in rows if r["model"] == m and r.get("template")]
            bad = [r for r in sent if made_up(r["template"], cases[r["case"]]["ask"])]
            broke = sum(bool(grade(cases[r["case"]], r["template"])) for r in sent)
            print(f"{f} {m}: broke a rule {broke}, made-up link {len(bad)}, of {len(sent)} ({', '.join(sorted({r['case'] for r in bad}))})")
