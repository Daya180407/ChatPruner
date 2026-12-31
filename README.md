<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:6366f1,100:8b5cf6&height=220&section=header&text=ChatPruner&fontSize=80&fontColor=ffffff&fontAlignY=35&desc=Read%20only%20the%20turns%20that%20matter&descAlignY=58&descSize=20&animation=fadeIn" width="100%"/>

<br/>

<a href="https://github.com/Daya180407/ChatPruner/stargazers">
  <img src="https://img.shields.io/github/stars/Daya180407/ChatPruner?style=for-the-badge&logo=github&color=6366f1&labelColor=0f172a" alt="Stars"/>
</a>
<a href="https://github.com/Daya180407/ChatPruner/network/members">
  <img src="https://img.shields.io/github/forks/Daya180407/ChatPruner?style=for-the-badge&color=8b5cf6&labelColor=0f172a" alt="Forks"/>
</a>
<a href="https://github.com/Daya180407/ChatPruner/issues">
  <img src="https://img.shields.io/github/issues/Daya180407/ChatPruner?style=for-the-badge&color=f59e0b&labelColor=0f172a" alt="Issues"/>
</a>

<br/><br/>

<img src="https://img.shields.io/badge/Agent%20Skill-chatpruner-6366f1?style=for-the-badge&logo=probot&logoColor=white&labelColor=0f172a" alt="Agent Skill"/>
<img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=0f172a" alt="Python"/>
<img src="https://img.shields.io/badge/Works%20With-Claude%20%7C%20Cursor%20%7C%20Copilot%20%7C%20Windsurf-22c55e?style=for-the-badge&labelColor=0f172a" alt="Compatible"/>
<img src="https://img.shields.io/badge/PRs-Welcome-ec4899?style=for-the-badge&labelColor=0f172a" alt="PRs Welcome"/>

<br/><br/>

> ### Long conversations can repeatedly include old context.
> ### ChatPruner teaches your coding agent to read only the turns that matter.
>
> A small Agent Skill. No proxy, no API key, no external service.

<br/>

<a href="#the-problem"><b>The Problem</b></a> ·
<a href="#how-it-works"><b>How It Works</b></a> ·
<a href="#installation"><b>Install</b></a> ·
<a href="#usage"><b>Usage</b></a> ·
<a href="#persist-the-ledger-optional"><b>Config</b></a> ·
<a href="#repository-layout"><b>Files</b></a>

</div>

---

## Engine Mode (2.0 alpha)

ChatPruner now has two independent modes. **Skill Mode** remains the original
instruction-only agent skill. **Engine Mode** is an opt-in local Python library
and CLI that actually selects a smaller outgoing Chat Completions-compatible
text request before transmission.

```bash
python -m chatpruner optimize --context-window 16000 --output-reserve 2000 --recent-turns 2 --stats < request.json > optimized.json
```

The engine preserves system/developer instructions and user messages by default,
keeps tool transactions intact, supports explicit pins, and fails if mandatory
context cannot fit. It never modifies your original transcript. The budget uses
an estimate unless you provide a model-aware counter; estimated reductions are
not measured provider savings. No API key is required by the optimizer.

See [Engine architecture, installation and integration](docs/ENGINE.md) for the
Python API, CLI, optional SQLite checkpoints, limitations and examples. This
does not automatically change context in Claude Code, Cursor, Copilot or Windsurf.

## The Problem

In a long coding session, clients may resend much of the history:

- old code blocks and stack traces that no longer match the code
- abandoned attempts and superseded decisions
- greetings, thanks, and "ok"
- tool output that the current task does not use

Repeated context may increase input token usage and cost (depending on provider caching and context management). The model also has more text to ignore, so it can repeat an old theory or ask about a decision you already made.

<table>
<tr>
<th align="left">Without ChatPruner</th>
<th align="left">With ChatPruner</th>
</tr>
<tr>
<td>

Every prompt re-reads the **entire conversation**:

- all previous code blocks
- all stack traces
- all abandoned attempts
- all chatter

The agent answers from 40 turns of text, needed or not.

</td>
<td>

Before each response, the agent asks:

> *"Which part of this history can change the answer to THIS prompt?"*

It keeps a **silent ledger** of:

- the current task
- files touched
- decisions made
- constraints that still hold

Then it skips the rest and answers from the ledger.

</td>
</tr>
</table>

---

## How It Works

Skill Mode is not a proxy, a wrapper, or a compression service. It is an **Agent Skill**: one `SKILL.md` file, three reference files, and optional Python helper scripts.

The agent reads `SKILL.md` and changes one habit: it checks relevance before it reads old turns.

<div align="center">

```mermaid
flowchart LR
    A[User prompt] --> B{Bypass phrase?}
    B -->|Yes| Z[Read full history this turn]
    B -->|No| C{Turn 1-5?}
    C -->|Yes| W[Warmup: read all, no pruning]
    C -->|No| D{Task shift?}
    D -->|Same task| E[Keep turns for this task]
    D -->|New task| F[Drop old turns, keep constraints]
    E --> G[Write 3-5 bullet ledger]
    F --> G
    G --> H[Answer from the ledger]
    H --> I{Phase done?}
    I -->|Yes| J[Emit handoff, user can /clear]
    I -->|No| A

    style B fill:#6366f1,stroke:#4f46e5,color:#fff
    style G fill:#0ea5e9,stroke:#0284c7,color:#fff
    style H fill:#22c55e,stroke:#16a34a,color:#fff
    style J fill:#f59e0b,stroke:#d97706,color:#fff
```

</div>

### The 4 Core Rules

<table>
<tr>
<td width="25%" align="center">
<b>1. Task-Shift Detection</b>
<br/>
<sub>Classifies the new prompt against the last 2–3 turns: SAME TASK, SUBTASK, NEW TASK, or UNCLEAR. On a new task, old turns count as absent.</sub>
</td>
<td width="25%" align="center">
<b>2. Minimal-Context Rule</b>
<br/>
<sub>Reads only messages with a file path, decision, schema, or error named in the prompt. Skips greetings, abandoned attempts, and replaced stack traces.</sub>
</td>
<td width="25%" align="center">
<b>3. Silent Ledger</b>
<br/>
<sub>Writes 3–5 internal bullets before it answers: task, files, decisions, constraints, next step. Constraints and current files are never dropped.</sub>
</td>
<td width="25%" align="center">
<b>4. Phase Handoff</b>
<br/>
<sub>At a feature boundary, emits a short handoff summary so you can run <code>/clear</code> and start a fresh session without losing anything.</sub>
</td>
</tr>
</table>

### Guards

| Guard | When | Behavior |
|---|---|---|
| Warmup | Turns 1–5 of a session | No pruning. Turns 1–4 read the full history. Turn 5 reads the full history and writes the ledger (Rule 3). Pruning starts on turn 6. |
| Safety Override | Any bypass phrase in the message | Pruning is off and the agent reads the full history. Most phrases apply to that turn only; sticky phrases such as `don't prune` or `disable chatpruner` stay off until `resume pruning` or a new session. |
| Non-coding prompt | No file, command, code, or test involved | The agent answers normally and writes no ledger. |

Bypass phrases include:

- `read the whole chat`
- `use full context`
- `compare all attempts`

The agent also turns pruning off when you ask it to compare, rank, audit, or list earlier attempts, summarize the whole conversation, or quote an earlier turn. See [`references/triggers.md`](references/triggers.md) for the full list, near misses, and override lifetime.

---

## Installation

Requirements: `bash`, and `curl` or `wget` for the one-liner. Python 3.9+ is needed only for the optional helper scripts and tests.

### Option 1 — One-liner (recommended)

```bash
curl -fsSL https://raw.githubusercontent.com/Daya180407/ChatPruner/main/install.sh | bash
```

Pick the agent yourself:

```bash
curl -fsSL https://raw.githubusercontent.com/Daya180407/ChatPruner/main/install.sh | bash -s -- --tool=cursor
```

`install.sh` copies `SKILL.md`, `scripts/ledger.py`, and the three `references/*.md` files into your agent's skills folder:

| `--tool=` | Agent | Destination |
|---|---|---|
| `claude` | Claude Code | `~/.claude/skills/chatpruner/` |
| `cursor` | Cursor | `./.cursor/skills/chatpruner/` |
| `windsurf` | Windsurf | `~/.windsurf/skills/chatpruner/` |
| `copilot` | GitHub Copilot | `./.github/skills/chatpruner/` |

Without `--tool`, the script checks in this order: `~/.claude`, `./.cursor` or `~/.cursor`, `~/.windsurf` or `~/.codeium/windsurf`, `./.github`. If it finds none, it stops and asks for `--tool`.

### Option 2 — From a clone

```bash
git clone https://github.com/Daya180407/ChatPruner.git
cd ChatPruner
./install.sh                  # auto-detect
./install.sh --tool=claude    # or pick one
```

### Option 3 — Manual copy

```bash
mkdir -p ~/.claude/skills/chatpruner
cp SKILL.md ~/.claude/skills/chatpruner/
cp -r scripts references ~/.claude/skills/chatpruner/
```

`SKILL.md` works alone. `scripts/` and `references/` add the optional ledger helper and the reference docs.

After install, start a new agent session so it loads the skill. To update, run the installer again.

---

## Usage

Talk to your agent as usual. There is no command to run and no mode to switch on.

On every turn the agent applies the first matching step:

| Step | Condition | Action |
|---|---|---|
| 1 | The message contains a bypass phrase | Safety Override. Ignore Rules 1–4 this turn. |
| 2 | Turn 1–5 | Warmup. |
| 3 | The prompt is a coding request | Run Rule 1, Rule 2, Rule 3, Rule 4 in order. |
| 4 | No code, file, command, or test involved | Answer normally. No ledger. |

### Example — turn 34

Turns 1–33 fixed a JWT refresh bug in `server/middleware/session.ts`.

**User:** `now add rate limiting to POST /upload`

<table>
<tr>
<th align="left">Without ChatPruner</th>
<th align="left">With ChatPruner</th>
</tr>
<tr>
<td>

- The agent re-reads the auth history and reopens `session.ts`.
- It quotes a stack trace from turn 19.
- It asks about the refresh-cookie decision you already made on turn 12.

</td>
<td>

- Class: NEW TASK. Auth turns are treated as absent.
- Ledger: task, files, the Google OAuth constraint, next step.
- It reads only the upload route and the current prompt, then answers.

</td>
</tr>
</table>

More before/after transcripts are in [`references/examples.md`](references/examples.md).

### Example — phase handoff

When tests pass and the user confirms the fix, the agent emits a handoff in this shape:

```text
Handoff: JWT refresh cookie fix
Done: Expired-cookie failure fixed; auth suite passes
Files: server/middleware/session.ts, tests/auth.test.ts
Decisions: Refresh token stays in an httpOnly cookie; test uses fake timers
Next: Add a regression test for cookie expiry on staging
Constraints: Google OAuth flow must keep working; /login under 200ms
Run /clear, then paste this handoff into the new session.
```

Start the new session, run `/clear`, and paste the handoff. The agent uses the handoff as its first ledger.

### Bypass pruning for one turn

Type any bypass phrase in your message:

```text
use full context and compare all attempts
```

The agent then reads the whole chat for that turn, and pruning returns on the next turn. Sticky phrases such as `don't prune` stay off until you say `resume pruning` or start a new session (see [`references/triggers.md`](references/triggers.md)). A bypass phrase beats a trigger phrase in the same message.

---

## Persist the Ledger (optional)

By default the ledger lives in the agent's working memory. To keep it in `.chatpruner/ledger.json`, create `.chatpruner.toml` at your repo root and set `persist_ledger = true`.

```toml
[chatpruner]
persist_ledger = false   # true: keep the ledger in .chatpruner/ledger.json
warmup_turns = 5         # turns before pruning starts
ledger_max_bullets = 5   # cap on ledger bullets
always_keep = ["package.json", "pyproject.toml", ".env.example"]
```

| Key | Default | Effect |
|---|---|---|
| `persist_ledger` | `false` | The agent saves the ledger to `.chatpruner/ledger.json` and loads it in later sessions. |
| `warmup_turns` | `5` | Replaces 5 in the Warmup rule. |
| `ledger_max_bullets` | `5` | Replaces 5 in Rule 3. |
| `always_keep` | `[]` | These paths stay in context even on a new task. |

A missing file or a missing key uses the default. Add `.chatpruner/` to `.gitignore`.

### Ledger CLI

The helper uses the Python standard library only. Run it from your repo root.

| Command | Action |
|---|---|
| `python scripts/ledger.py show` | Print the ledger as JSON |
| `python scripts/ledger.py set KEY VALUE` | Set one key. Valid JSON (number, list, object) is stored as JSON; other text is stored as a string. |
| `python scripts/ledger.py clear` | Delete the ledger file |
| `python scripts/ledger.py path` | Print the ledger path |

```bash
python scripts/ledger.py set ledger '["Task: fix expired-cookie failure", "Next: check the fake-timer setup"]'
python scripts/ledger.py set phase "auth-fix"
python scripts/ledger.py show
```

```json
{
  "ledger": [
    "Task: fix expired-cookie failure",
    "Next: check the fake-timer setup"
  ],
  "phase": "auth-fix"
}
```

The script does not read `.chatpruner.toml` itself. The skill decides when to call it, based on `persist_ledger`. Writes are atomic and locked, and a missing ledger file reads as `{}`. Clearing the ledger retains its lock file to avoid a concurrency race.

The module also exposes `load()`, `save()`, `update(key, value)`, and `clear()` for use in your own scripts.

---

## Repository Layout

```text
ChatPruner/
├── SKILL.md                     # The skill: frontmatter + 4 rules + guards
├── install.sh                   # Installer for Claude, Cursor, Windsurf, Copilot
├── scripts/
│   ├── ledger.py                # Optional: persist the ledger (.chatpruner/ledger.json)
│   └── lint_skill.py            # Check SKILL.md structure and size
├── references/
│   ├── triggers.md              # Trigger phrases, bypass phrases, near misses
│   ├── examples.md              # 3 before/after transcripts
│   └── anti-patterns.md         # What to avoid when writing a SKILL.md
├── tests/
│   ├── test_ledger.py           # Unit tests for scripts/ledger.py
│   ├── test_lint_skill.py       # Unit tests for scripts/lint_skill.py
│   ├── test_skill.py            # Structural checks for SKILL.md
│   └── test_install.py          # Smoke tests for install.sh
├── .github/
│   ├── workflows/ci.yml         # CI: installer check, SKILL.md lint, tests
│   └── dependabot.yml           # Weekly update checks for GitHub Actions
├── BENCHMARKS.md                # How to measure your own session
├── CONTRIBUTING.md              # How to send a change
├── SECURITY.md                  # How to report a vulnerability
├── LICENSE                      # MIT
├── .gitignore                   # Ignores .chatpruner/ and Python caches
├── qrcode.png                   # UPI payment QR for the Support section
└── README.md                    # You are here
```

---

## Check the Skill

```bash
python3 scripts/lint_skill.py SKILL.md
```

The linter checks:

- frontmatter has `name` and a `description` of 40–1024 characters
- `SKILL.md` and its body stay within 500 lines
- required sections exist: Warmup, Rule 1–4, Safety Override
- no emoji, no `TODO`/`TBD`/`FIXME` placeholders, no duplicate or empty sections
- every `references/...` and `scripts/...` path mentioned in `SKILL.md` exists

It exits `0` on success, `1` on lint errors, and `2` when a file is missing or the arguments are wrong.

Run the test suite (ledger, linter, installer):

```bash
python3 -m unittest discover -s tests -v
```

CI runs `bash -n install.sh`, the linter, and the tests on Python 3.9 and 3.12.

---

## Notes

- **No network calls at run time.** The skill, engine and helper scripts work offline. Only `install.sh` downloads files from GitHub, and only when you run it.
- **No API keys, no telemetry.** The ledger is a local JSON file you can read or delete.
- **Behavior depends on your agent.** A skill is an instruction file, not code that runs. If your agent ignores it, try the bypass phrases to compare with and without pruning, and open an issue with the transcript.
- **Handoff text is an example.** Values in `references/examples.md` and in the handoff above come from a sample JWT bug session.
- **No public benchmark yet.** ChatPruner makes no measured claim about savings. See [`BENCHMARKS.md`](BENCHMARKS.md) for how to measure your own session.
- **Security.** Report a vulnerability privately through the [Security tab](https://github.com/Daya180407/ChatPruner/security/advisories/new) or as described in [`SECURITY.md`](SECURITY.md).

---

## Contributing

Issues and pull requests are welcome. Open an issue on the [issues page](https://github.com/Daya180407/ChatPruner/issues), and read [`CONTRIBUTING.md`](CONTRIBUTING.md) first.

1. Run `bash -n install.sh`, `python3 scripts/lint_skill.py SKILL.md`, and `python3 -m unittest discover -s tests -v` before you open a PR.
2. If you change a rule, update `README.md` and `references/` to match.
3. If you add a trigger or bypass phrase, add it to `references/triggers.md`.
4. Say what you tested: agent name, turn count, and the before/after behavior.

---

## Support

If ChatPruner saves you tokens, star the repo or buy me a coffee.

<div align="center">

<a href="https://github.com/Daya180407/ChatPruner/stargazers">
  <img src="https://img.shields.io/badge/Star_this_repo-6366f1?style=for-the-badge&logo=github&labelColor=0f172a" alt="Star this repo"/>
</a>
&nbsp;&nbsp;
<a href="qrcode.png">
  <img src="https://img.shields.io/badge/Buy_me_a_coffee-5F7FFF?style=for-the-badge&logo=buymeacoffee&logoColor=white" alt="Buy me a coffee"/>
</a>

<br/><br/>

<a href="qrcode.png">
  <img src="qrcode.png" alt="UPI QR code for Dayasagar Kumar" width="220"/>
</a>

</div>

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:8b5cf6,50:6366f1,100:0ea5e9&height=120&section=footer&animation=fadeIn" width="100%"/>

<sub>MIT License. See <a href="./LICENSE">LICENSE</a> for details.</sub>

</div>
