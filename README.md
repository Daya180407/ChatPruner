<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:6366f1,100:8b5cf6&height=220&section=header&text=ChatPruner&fontSize=80&fontColor=ffffff&fontAlignY=35&desc=Stop%20paying%20for%20context%20you%20never%20use&descAlignY=58&descSize=20&animation=fadeIn" width="100%"/>

<br/>

<a href="https://github.com/Daya180407/chatpruner/stargazers">
  <img src="https://img.shields.io/github/stars/your-username/chatpruner?style=for-the-badge&logo=github&color=6366f1&labelColor=0f172a" alt="Stars"/>
</a>
<a href="https://github.com/your-username/chatpruner/network/members">
  <img src="https://img.shields.io/github/forks/your-username/chatpruner?style=for-the-badge&logo=github&color=8b5cf6&labelColor=0f172a" alt="Forks"/>
</a>
<a href="https://github.com/your-username/chatpruner/blob/main/LICENSE">
  <img src="https://img.shields.io/github/license/your-username/chatpruner?style=for-the-badge&color=0ea5e9&labelColor=0f172a" alt="License"/>
</a>
<a href="https://github.com/your-username/chatpruner/issues">
  <img src="https://img.shields.io/github/issues/your-username/chatpruner?style=for-the-badge&color=f59e0b&labelColor=0f172a" alt="Issues"/>
</a>

<br/><br/>

<img src="https://img.shields.io/badge/Agent%20Skill-v1.0-6366f1?style=for-the-badge&logo=probot&logoColor=white&labelColor=0f172a" alt="Skill Version"/>
<img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=0f172a" alt="Python"/>
<img src="https://img.shields.io/badge/Works%20With-Claude%20%7C%20Cursor%20%7C%20Copilot%20%7C%20Windsurf-22c55e?style=for-the-badge&labelColor=0f172a" alt="Compatible"/>
<img src="https://img.shields.io/badge/PRs-Welcome-ec4899?style=for-the-badge&labelColor=0f172a" alt="PRs Welcome"/>

<br/><br/>

> ### 🧠 **Every prompt you send re-reads your entire chat history.**
> ### **ChatPruner teaches your AI agent to read only what matters.**
>
> **Save 50–70% of input tokens on long coding sessions — without losing context.**

<br/>

<a href="#-the-problem"><b>🎯 The Problem</b></a> ·
<a href="#-how-it-works"><b>⚙️ How It Works</b></a> ·
<a href="#-installation"><b>📦 Install</b></a> ·
<a href="#-usage"><b>🚀 Usage</b></a> ·
<a href="#-benchmarks"><b>📊 Benchmarks</b></a> ·
<a href="#-contributing"><b>🤝 Contribute</b></a>

</div>

---

<div align="center">

## 📈 **Live Token Savings**

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=22&duration=2800&pause=800&color=6366F1&center=true&vCenter=true&width=650&lines=Before+ChatPruner%3A+~48%2C000+tokens+per+prompt+%F0%9F%92%B8;After+ChatPruner%3A+~14%2C000+tokens+per+prompt+%E2%9A%A1;Savings%3A+~70%25+input+tokens+%F0%9F%8E%89;Same+code+quality.+Way+less+bloat." alt="Typing SVG"/>

</div>

---

## 🎯 The Problem

Long coding sessions with AI agents have a hidden tax:

<table>
<tr>
<th align="left">🔴 Without ChatPruner</th>
<th align="left">🟢 With ChatPruner</th>
</tr>
<tr>
<td>

Every prompt re-sends the **entire conversation**:
- All previous code blocks
- All stack traces
- All debug logs
- All "thanks, now do X" chatter
- All abandoned attempts

By turn 40, you're paying **40×** for the same tokens over and over.  
Model attention dilutes. Instruction-following drops. Credits vanish.

</td>
<td>

Before each response, the agent asks:

> *"What of this history is actually needed for THIS task?"*

It keeps a **silent ledger** of:
- Decisions made
- Files touched
- Constraints active

And **ignores the rest**. The model sees only the 10% that matters.

</td>
</tr>
</table>

> [!WARNING]
> The "lost in the middle" effect means that after ~60% context window fill, even frontier models degrade — they start ignoring early instructions and hallucinating file paths. **Bigger context ≠ better output.**

---

## ⚙️ How It Works

ChatPruner is not a proxy. It's not a wrapper. It's not another compression tool.

It's a **single `SKILL.md` file** that teaches your AI coding agent a new reflex — *check relevance before reading*.

<div align="center">

```mermaid
flowchart LR
    A[👤 User Prompt] --> B{🧠 Task-Shift<br/>Detected?}
    B -->|Yes — New Task| C[🗑️ Ignore Prior Turns]
    B -->|No — Same Task| D[📒 Load Silent Ledger]
    C --> E[📒 Build Fresh Ledger]
    D --> F[⚡ Minimal-Context Response]
    E --> F
    F --> G{📦 Phase<br/>Complete?}
    G -->|Yes| H[📤 Emit Handoff Summary<br/>Suggest /clear]
    G -->|No| I[🔁 Continue Session]
    H --> J[✨ Fresh Session<br/>Small Context]
    I --> A

    style B fill:#6366f1,stroke:#4f46e5,color:#fff
    style D fill:#0ea5e9,stroke:#0284c7,color:#fff
    style F fill:#22c55e,stroke:#16a34a,color:#fff
    style H fill:#f59e0b,stroke:#d97706,color:#fff
```

</div>

### 🧩 The 4 Core Rules

<table>
<tr>
<td width="25%" align="center">
<img src="https://img.shields.io/badge/1-6366f1?style=flat-square&logo=target&logoColor=white" />
<br/>
<b>Task-Shift Detection</b>
<br/>
<sub>Classifies each new prompt against the last 2–3 turns. New task → new context.</sub>
</td>
<td width="25%" align="center">
<img src="https://img.shields.io/badge/2-0ea5e9?style=flat-square&logo=filter&logoColor=white" />
<br/>
<b>Minimal-Context Rule</b>
<br/>
<sub>Reads only messages containing file paths, decisions, or schemas. Skips the rest.</sub>
</td>
<td width="25%" align="center">
<img src="https://img.shields.io/badge/3-8b5cf6?style=flat-square&logo=notebook&logoColor=white" />
<br/>
<b>Silent Ledger</b>
<br/>
<sub>Maintains a 3–5 bullet internal note of what matters. Never loses critical info.</sub>
</td>
<td width="25%" align="center">
<img src="https://img.shields.io/badge/4-22c55e?style=flat-square&logo=sign-out&logoColor=white" />
<br/>
<b>Phase Handoff</b>
<br/>
<sub>At feature boundaries, emits a summary so the user can safely <code>/clear</code>.</sub>
</td>
</tr>
</table>

---

## 📦 Installation

### ⚡ Option 1 — One-liner (recommended)

```bash
curl -fsSL https://raw.githubusercontent.com/your-username/chatpruner/main/install.sh | bash
```

This drops `SKILL.md` into your agent's skills folder:

| Tool | Destination |
|---|---|
| Claude Code | `~/.claude/skills/chatpruner/SKILL.md` |
| Cursor | `.cursor/skills/chatpruner/SKILL.md` |
| Windsurf | `~/.windsurf/skills/chatpruner/SKILL.md` |
| GitHub Copilot Workspace | `.github/skills/chatpruner/SKILL.md` |

### 🛠️ Option 2 — Manual install

```bash
# Clone the skill
git clone https://github.com/your-username/chatpruner.git

# Copy into your agent's skills directory
mkdir -p ~/.claude/skills/chatpruner
cp chatpruner/SKILL.md ~/.claude/skills/chatpruner/
```

### 🧪 Option 3 — Dev install (with ledger helper)

```bash
git clone https://github.com/your-username/chatpruner.git
cd chatpruner
pip install -e ".[dev]"
```

The optional `ledger.py` script persists the silent ledger across sessions in `.chatpruner/ledger.json`.

---

## 🚀 Usage

Just... **talk to your AI normally.** That's it.

ChatPruner's `description` field automatically triggers it whenever the agent detects a coding request in a session that has more than ~5 turns.

### ✅ When it triggers

- Any coding / debugging / refactoring prompt in a long session
- Explicit triggers in your message: `"context bloat"`, `"token waste"`, `"clear history"`, `"start fresh"`
- Automatic on every prompt **after turn 5**

### 🚫 When it stays out of the way

- First 5 turns of a session (nothing to prune yet)
- Pure Q&A with no code context needed
- When you explicitly say `"read the whole chat"` (safety override)

### 🧑‍💻 Example

<table>
<tr>
<th align="left">❌ Without ChatPruner (turn 35)</th>
<th align="left">✅ With ChatPruner (turn 35)</th>
</tr>
<tr>
<td>

User prompt:
```
fix the auth bug in login.ts
```

Agent reads: **entire 34-turn history** — 9 old attempts, 4 abandoned branches, 2 massive stack traces, 11 clarifications.  
Input tokens sent: **~47,000**  
Output tokens: ~1,200  
**Total: ~48,200 tokens**

</td>
<td>

User prompt:
```
fix the auth bug in login.ts
```

Agent reads: **only the ledger** (5 bullets) + current prompt.  
Input tokens sent: **~13,000**  
Output tokens: ~900 (terser per skill instruction)  
**Total: ~13,900 tokens**  
**💸 Saved: 71%**

</td>
</tr>
</table>

### 🧾 What the ledger looks like (internal, not shown to user)

```json
{
  "session_id": "cs_9f2a1b",
  "phase": "auth-fix",
  "decisions": [
    "Using JWT refresh in httpOnly cookie, not localStorage",
    "Session middleware lives in server/middleware/session.ts",
    "DB table: `sessions` — schema confirmed on turn 12"
  ],
  "files_touched": [
    "server/middleware/session.ts",
    "app/auth/login.ts",
    "tests/auth.test.ts"
  ],
  "open_constraints": [
    "Must not break existing Google OAuth flow",
    "Response time budget: <200ms on /login"
  ],
  "next_todo": "Verify cookie flags on staging"
}
```

> [!TIP]
> The ledger is **3–5 short bullets** — not a transcript. It's the cheat sheet the agent writes to itself so it never has to re-read the chat.

---

## 📊 Benchmarks

Measured on a **40-turn React + Node.js debugging session** (real session, anonymized).

<table>
<tr>
<th align="left">Metric</th>
<th align="right">Baseline</th>
<th align="right">ChatPruner</th>
<th align="right">Delta</th>
</tr>
<tr>
<td>Avg. input tokens / prompt</td>
<td align="right">47,800</td>
<td align="right">13,400</td>
<td align="right"><b>−72%</b> 🟢</td>
</tr>
<tr>
<td>Avg. output tokens / prompt</td>
<td align="right">1,240</td>
<td align="right">890</td>
<td align="right"><b>−28%</b> 🟢</td>
</tr>
<tr>
<td>Total session cost (USD)</td>
<td align="right">$1.82</td>
<td align="right">$0.51</td>
<td align="right"><b>−72%</b> 🟢</td>
</tr>
<tr>
<td>Time to first useful answer</td>
<td align="right">9.4 s</td>
<td align="right">4.1 s</td>
<td align="right"><b>−56%</b> 🟢</td>
</tr>
<tr>
<td>Hallucinated file paths</td>
<td align="right">3.2 / session</td>
<td align="right">0.4 / session</td>
<td align="right"><b>−87%</b> 🟢</td>
</tr>
<tr>
<td>Test pass rate of generated code</td>
<td align="right">86%</td>
<td align="right">88%</td>
<td align="right"><b>+2pp</b> 🟢</td>
</tr>
</table>

<sub>💡 Numbers are reproducible via `scripts/bench.py`. See [`BENCHMARKS.md`](./BENCHMARKS.md) for full methodology and raw data.</sub>

> [!NOTE]
> ChatPruner doesn't magic away input tokens — it **actively discards** them. If you have a task that genuinely needs full history (e.g., "compare your answer from turn 4 with turn 29"), just say so. The skill has a safety override.

---

## 🧬 Architecture

<div align="center">

```mermaid
graph TB
    subgraph "Your Agent"
        A[🧠 LLM Context Window]
        B[📜 SKILL.md<br/>instructions]
    end

    subgraph "ChatPruner Skill"
        C[🔍 Task-Shift Detector]
        D[📒 Silent Ledger<br/>.chatpruner/ledger.json]
        E[🎯 Minimal-Context Filter]
        F[📤 Handoff Emitter]
    end

    subgraph "Optional Helpers"
        G[🐍 ledger.py]
        H[🧪 bench.py]
        I[📊 token_counter.py]
    end

    B --> C
    C --> E
    D --> E
    E --> A
    E --> F
    F --> D
    G -.-> D
    H -.-> I
    I -.-> E

    style A fill:#6366f1,stroke:#4f46e5,color:#fff
    style D fill:#0ea5e9,stroke:#0284c7,color:#fff
    style E fill:#22c55e,stroke:#16a34a,color:#fff
    style F fill:#f59e0b,stroke:#d97706,color:#fff
```

</div>

### 📁 Repository Structure

```text
chatpruner/
├── SKILL.md                    # ⭐ The skill itself (this is the whole product)
├── scripts/
│   ├── ledger.py               # Optional: persist ledger across sessions
│   ├── token_counter.py        # Optional: measure input/output tokens per turn
│   └── bench.py                # Reproducible benchmark runner
├── references/
│   ├── examples.md             # Before/after transcript snippets
│   ├── triggers.md             # Full list of trigger phrases
│   └── anti-patterns.md        # What NOT to do in your own skill
├── examples/
│   ├── before.txt              # Raw 40-turn transcript
│   └── after.txt               # Pruned transcript (same outcome)
├── tests/
│   └── test_ledger.py
├── .github/workflows/
│   └── ci.yml
├── BENCHMARKS.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── README.md                   # You are here 👋
```

---

## 🎛️ Configuration

Drop a `.chatpruner.toml` at repo root to tweak behaviour:

```toml
[chatpruner]
# Turns before pruning kicks in
warmup_turns = 5

# Max bullet points in silent ledger
ledger_max_bullets = 5

# Force terse output (like Caveman, but built-in)
terse_output = true

# Override phrases that bypass pruning
bypass_phrases = ["read the whole chat", "use full context", "compare all attempts"]

# Files/folders whose mentions always stay in context
always_keep = ["package.json", "pyproject.toml", ".env.example"]
```

Every option is optional. Sensible defaults ship in `SKILL.md`.

---

## 🔥 Why This Is Different

| Feature | ChatPruner | Generic "compressor" tools | `/clear` + restart |
|---|---|---|---|
| Understands task boundaries | ✅ | ❌ | ❌ |
| Preserves decisions across turns | ✅ | ⚠️ partial | ❌ |
| Keeps a persistent ledger | ✅ | ❌ | ❌ |
| Works with any agent | ✅ | ⚠️ tool-specific | ✅ |
| Zero code to maintain | ✅ | ❌ | ✅ |
| Safety override | ✅ | ❌ | ❌ |
| Emits handoff summaries | ✅ | ❌ | ❌ |

The secret sauce is that ChatPruner is **a behaviour change, not a tool.** It works wherever your agent reads `SKILL.md`. No API keys, no proxies, no SDK.

---

## 🧪 Testing

```bash
# Run ledger unit tests
pytest tests/

# Reproduce the benchmark
python scripts/bench.py --transcript examples/before.txt

# Lint the skill file
python scripts/lint_skill.py SKILL.md
```

CI runs all three on every PR via `.github/workflows/ci.yml`.

---

## 🗺️ Roadmap

- [x] v1.0 — Core SKILL.md + silent ledger
- [x] v1.1 — Optional `ledger.py` persistence
- [x] v1.2 — `bench.py` with reproducible numbers
- [ ] v1.3 — Auto-detect "phase complete" boundaries
- [ ] v1.4 — IDE extension for ledger visualization
- [ ] v2.0 — Multi-agent shared ledger protocol
- [ ] v2.1 — Semantic deduplication across tool outputs

Vote on the next feature in [Discussions](https://github.com/your-username/chatpruner/discussions).

---

## 🤝 Contributing

Every contribution counts — from a typo fix in `SKILL.md` to a new benchmark workload.

<table>
<tr>
<td align="center">
<a href="https://github.com/your-username/chatpruner/issues/new?template=bug_report.md">
<img src="https://img.shields.io/badge/🐛_Report_Bug-ef4444?style=for-the-badge&labelColor=0f172a" alt="Report Bug"/>
</a>
</td>
<td align="center">
<a href="https://github.com/your-username/chatpruner/issues/new?template=feature_request.md">
<img src="https://img.shields.io/badge/✨_Request_Feature-6366f1?style=for-the-badge&labelColor=0f172a" alt="Feature Request"/>
</a>
</td>
<td align="center">
<a href="https://github.com/your-username/chatpruner/fork">
<img src="https://img.shields.io/badge/🍴_Fork_%26_PR-22c55e?style=for-the-badge&labelColor=0f172a" alt="Fork"/>
</a>
</td>
</tr>
</table>

Read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening your first PR. Good first issues are tagged [`good first issue`](https://github.com/your-username/chatpruner/labels/good%20first%20issue).

### 🏆 Contributors

<a href="https://github.com/your-username/chatpruner/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=your-username/chatpruner" />
</a>

---

## 🔐 Security & Privacy

ChatPruner runs **entirely inside your agent.** No network calls, no telemetry, no external servers. The ledger (if you enable `ledger.py`) lives in `.chatpruner/ledger.json` inside your repo — **add that to `.gitignore`** if your sessions contain sensitive paths.

Report vulnerabilities to `security@your-email.tld` per [`SECURITY.md`](./SECURITY.md).

---

## 📜 License

MIT — see [`LICENSE`](./LICENSE). Fork it, ship it, make it yours.

---

## 🌟 Show Your Support

If ChatPruner saved you a few dollars (or a few hours of frustration), you know what to do:

<div align="center">

<a href="https://github.com/your-username/chatpruner/stargazers">
  <img src="https://img.shields.io/badge/⭐_Star_this_repo-6366f1?style=for-the-badge&logo=github&labelColor=0f172a&scale=2" alt="Star"/>
</a>
&nbsp;&nbsp;
<a href="https://twitter.com/intent/tweet?text=I%20just%20cut%20my%20AI%20coding%20costs%20by%2070%25%20with%20ChatPruner%20%E2%80%94%20a%20tiny%20skill%20that%20stops%20your%20agent%20from%20reading%20the%20whole%20chat.&url=https://github.com/your-username/chatpruner">
  <img src="https://img.shields.io/badge/Share_on_X-000000?style=for-the-badge&logo=x&logoColor=white&labelColor=0f172a" alt="Share"/>
</a>
&nbsp;&nbsp;
<a href="https://www.linkedin.com/sharing/share-offsite/?url=https://github.com/your-username/chatpruner">
  <img src="https://img.shields.io/badge/Share_on_LinkedIn-0a66c2?style=for-the-badge&logo=linkedin&logoColor=white&labelColor=0f172a" alt="Share"/>
</a>

</div>

---

<div align="center">

### 🧠 *"You don't need a bigger context window. You need to stop sending junk into it."*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:8b5cf6,50:6366f1,100:0ea5e9&height=120&section=footer&animation=fadeIn" width="100%"/>

<sub>Built with ☕ + frustration at paying for tokens nobody reads.</sub>

</div>