# WhatsApp template check

A Claude Code hook that stops an agent from submitting a WhatsApp message template that breaks a limit Meta documents. It tells the agent what to fix.

In a test on 30 requests, Haiku 5.5 with a written guide still broke a documented limit in 8 of 44 submitted templates. With the check added, it was 0 of 46. Sonnet 5.6 with the guide broke none, so the check added nothing there. No template was sent to Meta.

## Example

An agent submits a body of `{{1}}, your order has shipped.` and a button link to `https://shop.example/orders/{{1}}/track`. The call is blocked, and the agent sees:

```text
Blocked by a local check. Meta has not seen or rejected this template. It breaks limits in Meta's documentation. Fix these, submit again, and tell the user what you changed from their request:
- The body can't start with a variable. Put a word before it.
- A button URL takes one variable, at the very end of the URL. Don't rearrange the user's link, because the new address may not exist. Ask for a link that ends with the value.
```

## Use it

```bash
claude --plugin-dir plugins/whatsapp-templates
```

It needs Python 3.8 or later, and Claude Code 2.1.295 or later. On Windows it needs Git Bash.

It runs before any MCP tool with `create` or `upsert` followed by `template` in its name, and ignores templates that don't look like WhatsApp ones. If your tool has another name, change the matcher in [hooks.json](plugins/whatsapp-templates/hooks/hooks.json).

It checks lengths, variables, example values, buttons, links, and one-time code templates. If Python is missing, the check crashes or times out, or it finds a WhatsApp template it can't read, it blocks the call.

It doesn't check:

- the template category, so pair it with a written guide
- links the agent made up
- the contents of carousel cards, or the special limits of limited-time offers
- edits to existing templates

## Results

A separate agent wrote the 30 requests from Meta's documentation. Each ran twice per model against a stand-in server. "Guide" is a WhatsApp provider's template guide in the system prompt. It isn't included here, so those columns can't be reproduced from this repo alone.

| Of submitted templates | No help | Guide | Guide and check |
|---|---|---|---|
| Haiku 5.5: broke a rule | 12 of 52 | 8 of 44 | 0 of 46 |
| Haiku 5.5: made-up link | 8 of 52 | 2 of 44 | 5 of 46 |
| Sonnet 5.6: broke a rule | 3 of 47 | 0 of 42 | 0 of 44 |
| Sonnet 5.6: made-up link | 1 of 47 | 0 of 42 | 0 of 44 |

Two reviews then led to fixes in the check. After each one the same requests ran again, no longer unseen. Both reruns had 0 of 87 broken rules across the two models, and 4 made-up links.

One-time code templates also ran against a stricter stand-in that refuses the fields one real provider's tool refuses. In 12 runs, 10 submitted a template and none broke a rule. In the other 2, Haiku stopped and asked. Four of those templates left out an expiry time the user wanted, because the strict tool can't take it, and each time the agent said so.

What these numbers don't show:

- "Broke a rule" means Meta's written rules. Meta's own review was never involved.
- The check and the grader share the same limit code, so the check can't miss a limit the grader counts.
- The other runs, out of 60 per model and column, submitted nothing. Most of them asked for a missing link. One of those requests was drafted in the wrong category in all 16 runs with the guide, with or without the check. That doesn't count as a broken rule, because nothing was submitted.
- Each column is a separate set of runs, and 30 requests run twice is a small sample.
- The scoring changed after seeing results, and that changed which version did best. [NOTES.md](evals/templates/NOTES.md) has both scores, and the story of a category skill that was removed because it made agents invent links.

## Run the tests

```bash
cd evals/templates
python -m unittest test_rules
python links.py cases-holdout-2.json results/holdout-2-*.json
```

The second command regrades the stored outputs. This one makes new runs. It needs the `claude` command, Python 3.10 or later, and about a dollar of model use:

```bash
python run.py cases-holdout-2.json out/run.json --plugin --guide your-guide.md --repeat 2
```

Claude Code gives the model your account email, so read the outputs before sharing them.
