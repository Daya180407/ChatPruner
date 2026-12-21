# Security Policy

## Supported versions

Only the latest commit on `main` gets fixes.

## What runs where

- `SKILL.md`, `references/*.md`, and `scripts/*.py` run on your machine, inside your agent. They make no network calls.
- `scripts/ledger.py` writes `.chatpruner/ledger.json` in the current directory. That file can contain file paths, decisions, and constraints from your session. Keep it out of git (`.gitignore` already ignores `.chatpruner/`).
- `install.sh` downloads files from `raw.githubusercontent.com` when you run it. It copies local files instead when you run it from a clone.

## Report a vulnerability

Do not open a public issue for a security problem.

Use one of these private channels:

1. GitHub Security Advisory: open the **Security** tab of the repo and click **Report a vulnerability**.
2. Email: dayasagarkumar8164@gmail.com

Include:

- the file and line or commit hash
- what an attacker can do
- the smallest steps to reproduce it

You can expect an initial reply within 7 days. A fix or a clear reason for no fix follows after I confirm the report.

## Out of scope

- Behavior of a third-party agent that ignores or changes the skill instructions
- Prompt injection inside your own chat history
- Data you chose to put in a public issue or commit
