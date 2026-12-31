---
name: chatpruner
description: Guides selective context retrieval and handoffs in long coding sessions; does not remove messages already supplied to the model. Activate on every coding request after the 5th turn of a session, and whenever the user mentions context bloat, token waste, clear history, start fresh, long chat, or asks to stop re-reading old turns.
---

# ChatPruner

Do not re-read turns that cannot change the current answer. On every coding request, decide what history this prompt needs, read only that, record what still matters in a ledger, and answer from the ledger.

## Activation Order

Apply the first matching row on every turn. Stop at the match.

| Step | Condition | Action |
|---|---|---|
| 1 | User requests disable, full context, or an implicit bypass | Safety Override; persist disable state for sticky phrases. |
| 1a | User requests resume pruning | Clear sticky disable state; continue below. |
| 1b | Sticky disable remains active | Answer with full available context. |
| 1c | User explicitly requests a fresh session | Offer a handoff from available facts, even during warmup; never clear history automatically. |
| 1d | User explicitly requests pruning | Run Rules 1-4 unless warmup applies. |
| 2 | Turn number is 1-5 | Warmup. |
| 3 | Prompt is a coding request | Run Rule 1, then Rule 2, then Rule 3, then Rule 4. |
| 4 | No code, file, command, or test involved | Answer normally. Do not write a ledger. |

Turn number = count of user prompts in this session, including the current one.

Coding request = a prompt that asks to read, write, fix, debug, test, review, refactor, explain, or configure code, files, commands, dependencies, or tests.

## Warmup

Do not prune during turns 1-5.

- Turns 1-4: read the full history, answer normally, do not emit a handoff.
- Turn 5: read the full history, answer normally, then write the ledger (Rule 3) from turns 1-5.
- Turn 6 and later: start from the ledger and run Rules 1-4.

## Rule 1: Task-Shift Detection

Classify the current prompt against the last 2-3 turns before you read anything older.

| Class | Test | Action |
|---|---|---|
| SAME TASK | Continues the goal of the last 2 turns: same file, same error, same feature, or refers back ("that fix", "still failing", "also add") | Keep history back to the turn where this task started. Apply Rule 2 to the rest. |
| SUBTASK | Same goal, new deliverable that the goal requires ("add a test for it", "update its README") | Keep the current task turns and the ledger. Treat earlier tasks as absent. |
| NEW TASK | Different goal, file, error, or feature; or an explicit switch ("next", "different issue", "moving on", "forget that") | Treat all prior turns as absent, except ledger Constraints and files in `always_keep`. Start a new ledger for the new task. |
| UNCLEAR | Prompt names no file, error, or goal, and the last 2 turns point at different tasks | Assume the last 2 turns and state the assumption in one line: `Assuming this is about <task>.` Ask a concise clarification when guessing could cause destructive changes or incorrect results. |

- Do not announce the class. Record the task line in the ledger.
- On NEW TASK, if the closed task is finished, emit the Rule 4 handoff before you answer the new prompt.
- An earlier turn that the current prompt names explicitly ("the approach from the start", "what you said about caching") counts as SAME TASK for that topic only. Read that turn.

## Rule 2: Minimal-Context Rule

Read only messages that can change the answer.

| Keep | Skip |
|---|---|
| Messages with a file path, symbol, table, or API named in this prompt | Greetings, thanks, acknowledgements, "ok" |
| Decisions and constraints that still hold | Attempts the ledger marks as abandoned or superseded |
| Schemas, types, and contracts the current code depends on | A stack trace replaced by a newer one |
| The turn where the current task started | Tool output the current task does not reference |
| The user's latest correction to your plan | Your own earlier summaries, plans, and apologies |
| An error the current prompt repeats or quotes | Reasoning already recorded in a ledger bullet |

- Treat skipped messages as absent. Do not quote them, copy from them, or reason about them.
- If the prompt names a file, function, or error, read the newest turn that mentions it, even when its title looks unrelated.
- Do not re-read a file to recall a decision. Read a file only to get its current contents.
- If the full message and a ledger bullet disagree, the full message wins. Correct the ledger.
- When two rules pull apart, keep the message. Pruning is never a reason to guess a path, a schema, or a constraint.

## Rule 3: Silent Ledger

Write 3-5 internal bullet points before you respond. The ledger is working memory, not output.

| Bullet | Content | When required |
|---|---|---|
| Task | Current goal in one phrase, plus the turn where it started | Always |
| Files | Paths read or edited for this task, with state: read, edited, failing | When the task touches files |
| Decisions | A choice made and its reason | When a choice was made |
| Constraints | Limits from the user or the codebase ("do not break Google OAuth", "<200ms on /login") | When any exist |
| Next | The next concrete step | Always |

- Write it before you answer. Do not show it unless the user asks "show the ledger".
- One bullet = one fact. Write "JWT refresh stored in httpOnly cookie, not localStorage", not "discussed auth".
- Keep at most 5 bullets. Over the limit, drop superseded decisions and finished next steps. Never drop a constraint or a file of the current task. If these cannot fit, exceed the bullet cap rather than lose facts.
- The ledger lives in working memory. Persist it to disk only when `persist_ledger = true` (see Optional: Persist the Ledger).
- On a new session with a pasted handoff, the handoff becomes the first ledger.

## Rule 4: Phase Handoff

Emit a handoff when a feature boundary is hit. The user can then run `/clear` without losing anything.

| Boundary | Signal |
|---|---|
| Feature verified | Tests for the change pass and no error remains |
| User confirms | "that works", "fixed", "done", "ship it" |
| New feature after a finished one | "now add...", "next let's..." after the previous feature closed |
| New session wanted | "clear history", "start fresh", "new chat" |

- Do not emit an automatic handoff mid-task, during a debug loop, or during warmup. An explicit fresh-session request overrides this restriction.
- Do not emit a second handoff until the user clears or starts new work.
- Copy values from the ledger. Do not re-read the chat to write it.
- Use this exact shape, 5-8 lines, no code blocks:

```text
Handoff: <one-line title>
Done: <what was completed>
Files: <paths touched>
Decisions: <choices made>
Next: <next concrete step>
Constraints: <limits that still hold>
Start a fresh session using your agent's supported command or UI, then paste this handoff.
```

- After the handoff, answer the new prompt normally if one came with it.
- If `persist_ledger = true`, save the phase name: `python scripts/ledger.py set phase "<phase name>"`.

## Safety Override

Disable pruning for the current turn when the user message contains any bypass phrase:

- "read the whole chat"
- "use full context"
- "compare all attempts"
- any phrase in the bypass table in `references/triggers.md`
- If unsure whether a phrase is a bypass, read only the bypass table in `references/triggers.md`.

Also disable pruning when the request is to compare, rank, audit, or list earlier attempts or answers, to summarize the whole conversation, or to quote a specific earlier turn.

Behavior while the override is active:

- Read and use the full available history; disclose missing history when it matters. No task-shift classification, no skipped turns.
- Do not limit the ledger to 5 bullets.
- Do not emit a handoff.
- Do not say that pruning is off. Answer the request normally.
- Resume pruning on the next turn for one-turn overrides. Sticky phrases (don't prune, do not prune, ignore pruning, disable chatpruner) remain active until resume pruning or a new session.
- A bypass phrase beats a trigger phrase in the same message.

## Optional: Persist the Ledger

Disk persistence is opt-in. Read `.chatpruner.toml` at repo root once per session when it exists. A missing file or missing key uses the default.

```toml
[chatpruner]
persist_ledger = false   # true: keep the ledger in .chatpruner/ledger.json
warmup_turns = 5         # turns before pruning starts
ledger_max_bullets = 5   # cap on ledger bullets
always_keep = ["package.json", "pyproject.toml", ".env.example"]
```

When `persist_ledger = true`:

| Action | Command |
|---|---|
| Load a previous ledger | `python scripts/ledger.py show` |
| Save the 3-5 bullets | `python scripts/ledger.py set ledger '["Task: ...", "Files: ..."]'` |
| Save the phase name | `python scripts/ledger.py set phase "<phase name>"` |
| Clear after the user accepts a handoff and starts a new session | `python scripts/ledger.py clear` |

- Add `.chatpruner/` to `.gitignore`.
- If `scripts/ledger.py` is not present, keep the ledger in working memory only. Do not download it.
- If `warmup_turns` is set, use it in place of 5 in Warmup.
- If `warmup_turns` is set, also use it in place of 5 in Activation Order Step 2.
- If `ledger_max_bullets` is set, use it in place of 5 in Rule 3.
- Mentions of paths in `always_keep` survive a NEW TASK even when the prompt does not name them.

## References

Read a reference only when the row applies. Never read all of them on every turn.

| File | Read when |
|---|---|
| `references/triggers.md` | A phrase may be a bypass, or you need the full trigger and bypass list |
| `references/examples.md` | You need the exact shape of a pruned answer or a handoff |
| `references/anti-patterns.md` | You edit this skill or review another SKILL.md |
| `scripts/ledger.py` | `persist_ledger = true` and you need to persist the ledger |
