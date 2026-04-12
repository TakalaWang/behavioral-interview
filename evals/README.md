# Evaluation queries for skill triggering

This directory contains evaluation data used to verify that the `behavioral-interview` skill triggers on the right prompts and stays dormant on the wrong ones. Pattern derived from https://agentskills.io/skill-creation/optimizing-descriptions.

## Files

- **`trigger_queries.json`** — A labeled set of user queries, each marked `should_trigger: true|false`, used to evaluate whether the `description` field in `SKILL.md` activates the skill appropriately.

## Coverage

| Category | Count | Purpose |
|---|---|---|
| Should-trigger (English) | 6 | Canonical hiring/interview prep phrasings |
| Should-trigger (中文) | 4 | Taiwanese HR user phrasings |
| Should-NOT-trigger (English) | 8 | Near-misses — share keywords but need different skills |
| Should-NOT-trigger (中文) | 2 | Near-misses in Chinese (candidate-side self-prep, performance reviews) |

## How to run a trigger eval

Any client with a skills runtime can consume this file. A rough workflow:

```bash
# Pseudocode — adapt to your agent client
for q in $(jq -c '.[]' evals/trigger_queries.json); do
  query=$(echo "$q" | jq -r '.query')
  expected=$(echo "$q" | jq -r '.should_trigger')
  # Send the query to the agent with skills loaded, capture
  # whether the behavioral-interview skill was invoked.
  # Compare against expected.
done
```

For Claude Code specifically, see the example script in
https://agentskills.io/skill-creation/optimizing-descriptions — you can
adapt it by replacing the skill-name match with `behavioral-interview`.

## Coverage principles

Per the agentskills.io guide, good eval sets include:

1. **Varied phrasing**: formal, casual, with typos
2. **Varied explicitness**: some name the domain ("behavioral interview"), some don't
3. **Varied complexity**: single-step and multi-step
4. **Strong near-misses** for negatives: shares keywords but needs a different capability
   - Example: "What's a good STAR schema for my PostgreSQL warehouse?" (STAR = data modeling, not behavioral interview)
   - Example: "面試自我介紹範本" (candidate-side, not interviewer-side)

## Using this set for description optimization

The standard optimization loop (see spec):

1. Split this set ~60/40 into train and validation
2. Run agent with current description on **train** — identify failures
3. Revise description to fix train failures (without peeking at validation)
4. Re-run on train until it passes
5. Run **validation** to check generalization
6. Repeat 5 iterations max

Do not add keywords from failed queries directly — that's overfitting. Find the underlying *category* of intent those queries represent and address it.

## Adding new queries

When you find a query in the wild that the skill mis-handles (false trigger or miss), add it here with a clear `rationale`. Over time this set becomes a regression suite.

```json
{
  "id": "st-en-07",
  "query": "(paste the actual user query here)",
  "should_trigger": true,
  "rationale": "(why this should trigger — what category of intent)"
}
```
