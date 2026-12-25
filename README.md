# WhatsApp template check

A Claude Code hook that stops an agent from submitting a WhatsApp message template that breaks a limit Meta documents. It tells the agent what to fix, so the agent can correct the template and submit it again.

It checks lengths, variables, example values, button counts and order, link variables, and the fixed text of one-time code templates. It doesn't choose the template category. Pair it with a written guide for that.

The hook matches any MCP tool whose name contains `create_template`. It needs Python 3.

```bash
claude --plugin-dir plugins/whatsapp-templates
```

## Results

30 requests, written by a separate agent from Meta's documentation. The check was committed before they were run. Each request ran twice per model against a stand-in server. "Guide" is a WhatsApp provider's published template guide, pasted into the system prompt.

| Submitted templates that broke a rule | No help | Guide | Guide and this check |
|---|---|---|---|
| Haiku 5.5 | 13 of 52 | 8 of 44 | 0 of 46 |
| Sonnet 5.6 | 3 of 47 | 0 of 42 | 0 of 44 |

With the guide, all 8 wrong templates broke a limit and none had the wrong category. The check removed those 8. On Sonnet 5.6, the guide alone already made no mistakes, so the check added nothing there.

The rest of the 60 runs submitted nothing. Most of those asked for a link the request had left out.

### The skill that was removed

The first version also had its own skill for choosing the category. On the same requests:

| Skill and check, no guide | Broke a rule | Contained a made-up link |
|---|---|---|
| Haiku 5.5 | 8 of 58 | 22 of 58 |
| Sonnet 5.6 | 2 of 58 | 21 of 58 |

Every mistake was a wrong category, which the guide never got wrong. The skill also made agents submit links the user never gave, about twice as often as with no help (12 of 52 and 10 of 47). With the guide and the check it was 5 of 46 and 4 of 44. The skill is in the history at commit `430d872`.

### What these numbers don't show

- No template went to Meta. "Broke a rule" means Meta's written rules.
- The check and the grader share the same limit code, so the check can't miss a limit the grader counts.
- The guide and check were combined after the other results on these requests were known. The check itself had not changed.
- 30 requests run twice is a small sample.

[NOTES.md](evals/templates/NOTES.md) lists what changed after seeing results. Raw outputs are in [results](evals/templates/results).

## Run it

```bash
cd evals/templates
python -m unittest test_rules
python run.py cases-holdout-2.json out.json --plugin --guide your-guide.md --repeat 2
python links.py cases-holdout-2.json out.json
```
