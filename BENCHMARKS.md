# Benchmarks

## Status

ChatPruner has **no public benchmark yet**. It makes no measured claim about token or cost savings.

Earlier README drafts showed example numbers (for example "72% savings"). Those were illustrative estimates, not measurements. They have been removed or marked as estimates.

## What to measure

Skill Mode guides selective retrieval. Engine Mode transforms an outgoing request before it is sent, and reports estimated budget units. Neither mode has a public provider-level benchmark yet. The main measure is input tokens per prompt over a long session. Also record:

- output tokens per prompt
- total session cost, from your provider's usage page
- time to the first useful answer
- whether the generated code passes its tests
- lost facts: constraints or paths the agent forgot after a task shift

## How to measure your own session

1. Pick one task that takes at least 20 turns. Use a real session or a scripted prompt list.
2. Run it twice: once with ChatPruner installed and once without. Use the same agent, model, starting commit, and prompt list.
3. Record the usage numbers the agent or provider reports after each turn: uncached input, cached input, and output tokens. Keep cached input separate; providers bill it at a lower rate. If no usage number is shown, count tokens with the tokenizer for your model.
4. Sum the input tokens for each run. Compute the change as `(baseline - chatpruner) / baseline` for total input, and for uncached input alone. Compute cost from the provider's prices for each token type.
5. Check the result, not only the tokens. If the pruned run drops a constraint, repeats work, or breaks a test, record that in the report.

### Rules for a valid number

- Same agent version, model, and settings in both runs.
- Same starting files. Write down the commit hash.
- No hint given to only one run.
- Report every run, not the best one.
- Name the tokenizer or provider field you counted.
- Keep the raw usage output. Put it in the issue or PR.

## Report template

Copy this table into your issue or pull request:

| Run | Agent and model | Turns | Input tokens | Output tokens | Cost (USD) | Tests pass | Lost facts |
|---|---|---|---|---|---|---|---|
| Without ChatPruner | | | | | | | |
| With ChatPruner | | | | | | | |

Add the prompt list, the commit hash, and the raw usage output below the table. Remove secrets, private paths, and any user data first.

## Known limits

- Turns 1-5 are warmup. The skill does not prune them, so short sessions show no change.
- Bypass phrases turn pruning off by design. Most apply to one turn only; sticky phrases such as "don't prune" or "disable chatpruner" stay off until the user says "resume pruning" or starts a new session. See `references/triggers.md`.
- Skill Mode changes what the agent reads; it cannot edit context already supplied to the model. Engine Mode selects messages in the outgoing text request, without deleting the original transcript. Its counter estimates are not provider token usage.
- Results depend on how closely your agent follows the instructions in `SKILL.md`.
