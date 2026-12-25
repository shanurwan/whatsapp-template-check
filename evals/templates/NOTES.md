# Scoring changes made after seeing results

- After the first development run: a request that itself breaks a Meta rule (`may_ask`) no longer fails when the agent
  asks before submitting. Sonnet 5.6 had declined to submit the `exact-wording` request, explained why, and offered a
  fix. The first scoring marked that as a failure.

The holdout requests were written and committed before the skill and the hook existed.
