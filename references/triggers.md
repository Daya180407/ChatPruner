# ChatPruner Triggers and Bypass Phrases

Read this file when a user phrase may be a bypass, or when you need the full trigger and bypass list.

Match phrases as a case-insensitive substring of the user's message. When a bypass phrase and a trigger phrase appear in the same message, the bypass phrase wins for that turn.

## Bypass phrases (disable pruning for this turn)

| Phrase | Notes |
|---|---|
| read the whole chat | |
| use full context | |
| compare all attempts | |
| compare all our attempts | |
| compare every attempt | |
| read everything in this chat | |
| read the full history | |
| show me the full history | |
| keep all history | |
| full context | |
| full history | |
| don't prune | |
| do not prune | |
| ignore pruning | |
| disable chatpruner | |
| what did we try earlier | |
| list everything you tried | |
| audit the whole conversation | |
| summarize the whole chat | |
| review every turn | |

Implicit bypasses (no fixed phrase, still bypass this turn) when the user asks to:

- compare, rank, audit, or list earlier attempts, answers, or approaches
- summarize the whole conversation or everything so far
- quote or return to an earlier turn by number or position ("turn 12", "at the start")
- find where something was said earlier ("where did you mention the schema")
- restore or undo pruned history

## Near misses (do not bypass)

| Phrase | What it really asks | Action |
|---|---|---|
| read the whole file | Read one file in full | Read the file. Pruning stays on. |
| read the full schema | Read a schema file | Read the file. Pruning stays on. |
| use the full test suite | Run all tests | Run the tests. Pruning stays on. |
| compare both designs | Compare options named in this prompt | Compare them. Pruning stays on. |
| summarize this file | Summarize one artifact | Summarize it. Pruning stays on. |
| show the ledger | Show the 3-5 ledger bullets | Print the ledger. Pruning stays on. |
| clear history / start fresh | End this phase and start clean | Trigger: emit the Rule 4 handoff, then prune. |
| forget earlier turns | Drop old context now | Trigger: treat earlier turns as absent and continue. |

## Trigger phrases (activate pruning)

| Phrase | Action |
|---|---|
| context bloat, token waste, wasted tokens, too much context, context is getting long, long chat | Run Rules 1-4 this turn. |
| stop re-reading, prune the chat, prune context, trim the context, compress the history, reduce context, save tokens, read only what matters | Run Rules 1-4 this turn. |
| clear history, start fresh, clean slate, new topic, forget earlier turns, ignore old messages | Emit the Rule 4 handoff from the ledger first, then run Rules 1-4 on the next prompt. |

Implicit triggers (no phrase needed):

- a coding request on turn 6 or later (see Activation Order in SKILL.md)
- a prompt that repeats a path, error, or symbol already discussed (SAME TASK)
- a prompt that starts work on a new file, module, or error (NEW TASK)
- a session where the user mentions turn count or session length ("we're at turn 40", "this session is huge")

## Override lifetime

- A bypass phrase applies to one turn. Pruning returns on the next turn unless the user repeats the phrase.
- "don't prune", "do not prune", "ignore pruning", and "disable chatpruner" stay active until the user says "resume pruning" or starts a new session.
- "read the whole chat", "use full context", and "compare all attempts" always apply to one turn only.
