# Contributing to ChatPruner

Small changes are welcome: a typo fix in `SKILL.md`, a new bypass phrase, a new example, or a test.

## Before you open a pull request

Run these checks from the repo root:

```bash
bash -n install.sh
python3 scripts/lint_skill.py SKILL.md
python3 -m unittest discover -s tests -v
```

All three must pass. CI runs the same checks on Python 3.9 and 3.12.

## Rules for a change

- Keep `SKILL.md` at or below 500 lines, with no emoji and no placeholders.
- Do not change the meaning of Rules 1-4 or the Safety Override without a clear reason in the PR text.
- If you add or change a trigger phrase, bypass phrase, or near miss, update `references/triggers.md`.
- If you change a command, config key, install path, or behavior, update `README.md` to match.
- If you add a file, keep it standard library only. No new runtime dependencies.
- Do not add benchmark numbers unless you include the raw data and the steps to reproduce them. See `BENCHMARKS.md`.
- One topic per pull request. Small diffs are easier to review.

## Test a skill change

A skill is an instruction file, so test it in a real session:

1. Install the changed skill with `./install.sh --tool=<agent>`.
2. Start a new session and use a coding task that takes more than 6 turns.
3. Check the cases that matter: turn 6 pruning, a bypass phrase, a task shift, and a phase handoff.
4. In the PR, say which agent and model you used, the turn count, and what happened before and after.

## Commit messages

Use one short line in the imperative mood, then a blank line and a short body.
Example: `Add bypass phrase for "read everything"`.

## Reporting a security problem

Do not open a public issue. Follow `SECURITY.md`.
