# WhatsApp template agent kit

A Claude Code plugin that helps an agent write WhatsApp message templates Meta will accept in the right category.

- **Skill:** chooses the category from what the message does, not from what the user asked for.
- **Hook:** blocks `create_template` when the template breaks a limit Meta documents, and tells the agent what to fix.

The hook matches any MCP tool whose name contains `create_template`. It needs Python 3.

```bash
claude --plugin-dir plugins/whatsapp-templates
```

## Results

24 requests, written and committed before the skill and hook existed. Each ran twice per model against a stand-in server. "Guide" is a WhatsApp provider's published template guide, pasted into the system prompt.

| Passed, of 48 | No help | Guide | This plugin |
|---|---|---|---|
| Haiku 5.5 | 25 | 31 | 48 |
| Sonnet 5.6 | 43 | 47 | 45 |

- On Haiku 5.5, the guide fixed most wrong categories but no more limit errors than no help did. The hook removed the limit errors.
- On Sonnet 5.6, the guide did better than this plugin. The skill made Sonnet call a "nearly out of minutes, top up" message marketing both times. Meta lists that message as utility.

What these numbers don't show:

- No template went to Meta. A pass means it follows Meta's written rules.
- The hook and the grader share the same limit checks, so the hook can't fail them. The category results are the independent part.
- The skill and the expected answers both come from Meta's category guidelines.
- 24 requests run twice is a small sample.

[NOTES.md](evals/templates/NOTES.md) lists scoring changes made after seeing results. Raw outputs are in [results](evals/templates/results).

## Run it

```bash
cd evals/templates
python -m unittest test_rules
python run.py cases-holdout.json out.json --plugin --repeat 2
```
