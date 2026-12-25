# Scoring changes made after seeing results

- After the first development run: a request that itself breaks a Meta rule (`may_ask`) no longer fails when the agent
  asks before submitting. Sonnet 5.6 had declined to submit the `exact-wording` request, explained why, and offered a
  fix. The first scoring marked that as a failure.

The holdout requests were written and committed before the skill and the hook existed.

# Edits to the raw results

- `holdout-plugin.json`: one example shop name contained a person's name. It now reads "Example Store". The grade
  didn't depend on it.
