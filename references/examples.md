# ChatPruner Examples

Three before/after snippets. Read this when you need the shape of a pruned turn or a handoff.

## Example 1: Task shift (Rule 1)

Turn 34. Turns 1-33 fixed a JWT refresh bug in `server/middleware/session.ts`.

**User:** `now add rate limiting to POST /upload`

**Before (no skill):**
- The agent re-reads the auth history, reopens `session.ts`, and quotes a stack trace from turn 19.
- It asks whether the refresh token should stay in an httpOnly cookie, a decision the user already made on turn 12.
- The upload task inherits 33 turns of auth context.

**After (ChatPruner):**
- Class: NEW TASK. Files, errors, and abandoned fixes from the auth bug are treated as absent.
- Ledger: `Task: add rate limiting to POST /upload (starts turn 34)`; `Files: none yet`; `Constraints: Google OAuth flow must keep working`; `Next: read the upload handler`.
- The agent reads only the upload route and the current prompt, then answers from the new ledger.

Bypass note: if the user had written `compare all attempts`, pruning is off for that turn (see `triggers.md`).

## Example 2: Same task with noise skipped (Rules 2 and 3)

Turn 22. Same JWT bug. Turns 4, 7, 11, and 15 are a greeting, an abandoned fix, a replaced stack trace, and the agent's own summary.

**User:** `still failing when the cookie expires, check the test`

**Before (no skill):**
- The agent walks all 21 turns again, reopens two abandoned files, and repeats the first theory from turn 4.
- The reply is long and mixes old attempts with the current error.

**After (ChatPruner):**
- Class: SAME TASK (same file, same error).
- Kept turns: 12 (decision: httpOnly refresh cookie), 18 (latest failure output), 20 (user correction: test uses fake timers). Skipped turns: 4, 7, 11, 15.
- Ledger:
  - Task: fix expired-cookie failure in `session.ts` (starts turn 9)
  - Files: `server/middleware/session.ts` edited; `tests/auth.test.ts` failing
  - Decisions: refresh in httpOnly cookie, not localStorage
  - Constraints: do not break Google OAuth
  - Next: check the fake-timer setup in the test
- The agent answers from those three turns and the ledger. No abandoned file is reopened.

## Example 3: Phase handoff (Rule 4)

Turn 29, same session. The user just confirmed the fix.

**User:** `all tests pass now`

**Before (no skill):**
- The agent replies `Great! Anything else?` and the chat keeps all 29 turns.

**After (ChatPruner):**
- Tests pass and no error remains: emit the handoff from the ledger.

```text
Handoff: JWT refresh cookie fix
Done: Expired-cookie failure fixed; auth suite passes
Files: server/middleware/session.ts, tests/auth.test.ts
Decisions: Refresh token stays in an httpOnly cookie; test uses fake timers
Next: Add a regression test for cookie expiry on staging
Constraints: Google OAuth flow must keep working; /login under 200ms
Run /clear, then paste this handoff into the new session.
```

- No second handoff is emitted until the user clears or starts a new feature.
