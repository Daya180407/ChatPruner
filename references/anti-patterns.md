# Anti-Patterns in SKILL.md Files

Read this when you write or review a SKILL.md. Each row names a failure, why it fails, and the replacement.

| Anti-pattern | Looks like | Why it fails | Write instead |
|---|---|---|---|
| Generic advice | "Be concise and helpful. Think step by step." | Changes no observable action. | State the trigger and the exact action: "On turn 6, skip turns before the task start." |
| Trigger hidden in the body | Description says "Improves context handling"; "activate on long chats" sits in section 4 | The agent loads the skill from the description only. It never sees section 4. | Put every activation condition in `description`. |
| Over-broad description | "Use for every coding task" | Loads on every turn and adds noise. | Limit to long sessions, turn counts, and named phrases. |
| Description and body disagree | Description says "always prune"; body says "prune only when asked" | The agent picks one at random. | Choose one rule and state it in both places. |
| Tool-level instruction | "Delete old messages from the context window." | The agent cannot edit its own context. It fails or behaves at random. | Describe observable behavior: "Do not quote or copy from skipped turns." |
| Unordered rules | Four rules with no order | Two rules can match one prompt; the agent cannot tell which wins. | Add an Activation Order table with first-match-wins rows. |
| No precedence for exceptions | Bypass section exists, but no line says bypass beats trigger | Both fire on "use full context and prune". | Write "A bypass phrase beats a trigger phrase in the same message." |
| MUST walls | "ALWAYS... NEVER... CRITICAL..." on every line | The agent stops treating each one as important. | Use a plain imperative for each step and one short reason for each limit. |
| Prose for a decision | A 200-word paragraph that classifies a task shift | Slow to apply and easy to misread. | A table: Class, Test, Action. |
| Unspecified output shape | "Emit a short handoff summary" | The model invents a new format every time. | Give the exact template in a fenced block. |
| Orphaned files | `scripts/ledger.py` ships, no instruction says when to run it | The agent never uses it, or runs it on every turn. | Add a "Read when" table with the exact condition and command. |
| Reference dump | "Read references/triggers.md" on every turn | Rebuilds the context bloat the skill removes. | Read a reference only when a listed condition is true. |
| Body over 500 lines | Full examples and full trigger list inside SKILL.md | The skill costs more context than it saves. | Move lists and transcripts to `references/`. |
| New dependencies | Calls an API, package, or service the project does not use | Fails offline and adds setup the user did not ask for. | Use standard library scripts only, or no script. |
| Placeholder left in | "TODO: add examples" | The agent treats the placeholder as an instruction. | Fill it or delete it. |
| Unverifiable claims | "Saves 70% of tokens" | The agent cannot act on it, and the number goes stale. | State the action, not the claim. |
| Emoji and hype | Emoji, exclamation marks, motivational lines | No behavior change; adds tokens and noise. | Plain imperatives. |
| Secrets and local paths | A key, token, or `C:\Users\name` | Leaks data and breaks on other machines. | Placeholders like `<phase name>`, repo-relative paths. |
| Untested triggers | Zero should-trigger or should-not-trigger examples | The skill fires at the wrong time or never. | Test with both sets; add the misses to `references/triggers.md`. |
| Lossy pruning without a guard | Pruning rule with no "never drop" clause | Constraints and schemas vanish. | Name what is never dropped: constraints and files of the current task. |

## Review checklist

- [ ] `description` names the trigger keywords and the exact moment to activate.
- [ ] Body is under 500 lines and each rule is numbered and ordered.
- [ ] Every section changes an observable action.
- [ ] Exceptions name which rule wins.
- [ ] Output formats use exact templates.
- [ ] Bundled files are referenced with a "read when" condition.
- [ ] The file has no placeholders, emoji, secrets, or unknown dependencies.
- [ ] `python scripts/lint_skill.py SKILL.md` passes.
