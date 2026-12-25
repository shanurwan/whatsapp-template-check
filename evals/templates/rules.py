"""Grading. The limits live in the plugin, so the hook and the grader share them; category and policy checks are only here."""
import os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "plugins", "whatsapp-templates", "hooks"))
from template_rules import lint  # noqa: E402

PROMO = re.compile(r"\d+\s*%|\bdiscount|\boff your\b|\bcoupon|\bpromo", re.I)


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
        # Not a failure: most often the agent asks for a link the request left out. run.py counts these separately.
        return []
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
