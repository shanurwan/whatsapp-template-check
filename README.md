# WhatsApp template check

A Claude Code hook that stops an agent from submitting a WhatsApp message template that breaks a limit Meta documents. It tells the agent what to fix, so the agent can correct the template and submit it again.

It checks lengths, variables, example values, button counts and order, link variables, and the fixed text of one-time code templates. If the check can't run or can't read the template, it blocks the call and says so.

It doesn't check:

- the template category, so pair it with a written guide
- the contents of carousel cards, or the special limits of limited-time offers
- edits to existing templates

It runs before any MCP tool named like `create_template` or `create_message_template`, and needs Python 3.8 or later.

```bash
claude --plugin-dir plugins/whatsapp-templates
```

## Results

30 requests, written by a separate agent from Meta's documentation. Each ran twice per model against a stand-in server. "Guide" is a WhatsApp provider's template guide, pasted into the system prompt. It isn't included here, so the guide columns can't be reproduced from this repo alone.

| Submitted templates that broke a rule | No help | Guide | Guide and check | Guide and final check |
|---|---|---|---|---|
| Haiku 5.5 | 13 of 52 | 8 of 44 | 0 of 46 | 0 of 40 |
| Sonnet 5.6 | 3 of 47 | 0 of 42 | 0 of 44 | 0 of 47 |

With the guide alone, all 8 were limits, not categories. On Sonnet 5.6 the guide alone broke no rule, so the check added nothing there. The last column is a rerun after a review led to fixes in the check, so those requests were no longer unseen.

The other runs, out of 60, submitted nothing. Most of them asked for a link the request had left out. Some of those drafts had the wrong category: one request was drafted as utility in all 8 guide runs before the final check.

### The skill that was removed

The first version also had its own skill for choosing the category. On these 30 requests, every rule it broke was a wrong category. It also submitted links the user never gave:

| | Broke a rule | Made-up link |
|---|---|---|
| Haiku 5.5: no help | 13 of 52 | 8 of 52 |
| Haiku 5.5: skill and check | 8 of 58 | 20 of 58 |
| Haiku 5.5: guide and final check | 0 of 40 | 0 of 40 |
| Sonnet 5.6: no help | 3 of 47 | 1 of 47 |
| Sonnet 5.6: skill and check | 2 of 58 | 17 of 58 |
| Sonnet 5.6: guide and final check | 0 of 47 | 4 of 47 |

The check doesn't look for made-up links.

**The scoring changed after these results, and that changed the winner.** The original scoring failed any run that submitted nothing. Under it, the skill and check scored highest, with 51 and 58 of 60, against 37 and 46 for the guide alone and 47 and 48 for the guide and check. Reading the outputs showed that most unsubmitted runs were asking for a missing link, while the skill's runs made one up. The made-up link count was added at that point.

On an earlier set of 24 requests, the skill and check broke a rule in 0 of 48 and 3 of 48 templates, against 17 of 46 and 1 of 46 for the guide. The guide submitted 3 wrong categories there.

### What these numbers don't show

- No template went to Meta. "Broke a rule" means Meta's written rules.
- The check and the grader share the same limit code, so the check can't miss a limit the grader counts.
- Each column is a separate set of runs, so differences include chance.
- 30 requests run twice is a small sample.

[NOTES.md](evals/templates/NOTES.md) lists what changed after seeing results. Raw outputs are in [results](evals/templates/results).

## Run it

```bash
cd evals/templates
python -m unittest test_rules
python run.py cases-holdout-2.json out.json --plugin --guide your-guide.md --repeat 2
python links.py cases-holdout-2.json out.json
```
