# What changed after seeing results

## Scoring

At first, a run that submitted nothing failed, unless the request itself broke a Meta rule and the agent asked first.
Under that scoring, the version with its own category skill did best on the second request set. Passes out of 60:

| | No help | Guide | Guide and check | Skill and check |
|---|---|---|---|---|
| Haiku 5.5 | 41 | 37 | 47 | 51 |
| Sonnet 5.6 | 48 | 46 | 48 | 58 |

Reading the outputs showed that most unsubmitted runs were asking for a link the request had left out, while the skill's
runs made one up. Since then, only submitted templates are graded, and made-up links are counted separately:

| | No help | Guide | Guide and check | Skill and check |
|---|---|---|---|---|
| Haiku 5.5: broke a rule | 12 of 52 | 8 of 44 | 0 of 46 | 8 of 58 |
| Haiku 5.5: made-up link | 8 of 52 | 2 of 44 | 5 of 46 | 20 of 58 |
| Sonnet 5.6: broke a rule | 3 of 47 | 0 of 42 | 0 of 44 | 2 of 58 |
| Sonnet 5.6: made-up link | 1 of 47 | 0 of 42 | 0 of 44 | 17 of 58 |

Every rule the skill's runs broke was a wrong category. The skill was removed.

- The `broken` field in stored results is the grade at the time of the run. `links.py` regrades with the current rules.
- The first version of `links.py` compared only site names and counted the sample values Meta requires.
- The check used to block variables that appear in another order, such as {{2}} before {{1}}. Meta's documentation
  doesn't clearly forbid that, and translations need it. Allowing it turned two stored failures into passes: one with no
  help, and one with the guide on the first request set.

## Request sets

- `cases-dev.json` was used while building.
- `cases-holdout.json` exposed a mistake in the skill, so it stopped being unseen. Broken rules there, Haiku 5.5 then
  Sonnet 5.6: no help 23 of 48 and 5 of 47, guide 16 of 46 and 1 of 46, skill and check 0 of 48 and 3 of 48. The guide
  submitted 3 wrong categories.
- `cases-holdout-2.json` was written by a separate agent that hadn't seen the skill. The guide-and-check combination was
  chosen after the other columns had been seen.

## The check

- The block message now says that Meta has not seen the template. Agents had been telling users that Meta rejected it.
- First review: the check used to crash on malformed templates and let them through. It also blocked some formats Meta
  documents. Two runs had moved a job number within a user's link, so the message now warns against that.
- Second review: the check blocked one-time code templates written the only way one real provider's tool accepts, and
  suggested fields that tool refuses. It also missed common tool names and let some unreadable templates through. The
  tests missed many deliberately broken rules.

## Raw results

- `holdout-*.json` come from the first set and `holdout-2-*.json` from the second. `rerun-1` and `rerun-2` followed the
  two reviews. In `rerun-1`, Haiku 5.5 made up 0 links and Sonnet 5.6 made up 4. In `rerun-2`, each made up 2.
- `strict-tool.json` has the two one-time code requests, three runs per model, with `--strict`.
- Claude Code gives the model the account email. One example shop name in the outputs came from it, and is replaced with
  "Example Store". The provider's name is replaced with `<provider>`.
