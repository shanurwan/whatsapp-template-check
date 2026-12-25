# What changed after seeing results

## Scoring

- After the first development run: a request that itself breaks a Meta rule (`may_ask`) no longer failed when the agent
  asked before submitting.
- After the second holdout run: no unsubmitted template counts as a failure. The earlier scoring marked agents down for
  asking for a missing link, which favoured the version that made links up. `run.py` now reports them separately. The
  `broken` field in the stored results still has the old `no-template` value.

## The plugin

- The first holdout set exposed a mistake in the skill, so that set stopped being unseen. A separate agent wrote the
  second set from Meta's documentation without seeing the skill.
- After the second holdout run: the skill was removed.
- After the guide-and-check run: the block message now says that Meta has not seen the template. Agents had been telling
  users that Meta rejected it. The limits did not change. Four requests were run again to confirm the new wording.

## Raw results

- `holdout-removed-skill-and-check.json`: one example shop name contained a person's name. It now reads "Example
  Store". The grade didn't depend on it.
- The provider's name is replaced with `<provider>` in two files.
- `holdout-*.json` come from the first set and `holdout-2-*.json` from the second.
