# What changed after seeing results

## Scoring

- After the first development run: a request that itself breaks a Meta rule (`may_ask`) no longer failed when the agent
  asked before submitting.
- After the second holdout run: no unsubmitted template counts as a failure. This changed which version scored best. The
  README gives both scores. The `broken` field in the stored results still has the old `no-template` value.
- After the second holdout run: `links.py` was added. Its first version compared only site names and counted the sample
  values Meta requires. The current version ignores sample values and compares the whole link up to its variable.

## The plugin

- The first holdout set exposed a mistake in the skill, so that set stopped being unseen. A separate agent wrote the
  second set from Meta's documentation without seeing the skill.
- After the second holdout run: the skill was removed.
- After the guide-and-check run: the block message now says that Meta has not seen the template. Agents had been telling
  users that Meta rejected it.
- After an independent review: the check now blocks templates it can't read, where it used to crash and let them through.
  It accepts example formats and catalog footers that it had wrongly blocked, and covers more limits. It also tells the
  agent not to rearrange a user's link. Two runs had moved a job number within a link, which gave an address the user
  never mentioned. Regrading the stored results with the new rules changed no pass or fail.

## Raw results

- `holdout-*.json` come from the first set and `holdout-2-*.json` from the second.
- One example shop name is replaced with "Example Store", and the provider's name with `<provider>`.
