# Context Engine (2.0 alpha)

## Why two modes?

Skill Mode remains the lightweight, instruction-only workflow for external coding agents. It cannot remove context already supplied by an agent or provider. Engine Mode is a separate, local Python library and CLI that **actually constructs a smaller request before transmission**. It requires a client or hook with access to the full outgoing request body. It does not intercept traffic or modify any agent's private state.

```mermaid
flowchart TD
    A[Original transcript + request options] --> B[Chat Completions request adapter]
    B --> C[Validate text messages and tool-call sequences]
    C --> D[Calculate input budget: context window minus output reserve]
    D --> E[Protect instructions, pinned turns and recent turns]
    E --> F[Rank other turns by lexical relevance and recency]
    F --> G[Select complete groups under budget]
    G --> H[Recount optimized request]
    H --> I[Return request + content-free stats + message indices]
    I --> J[Caller sends the request with its own API client]
    A -. explicit opt-in .-> K[SQLite checkpoint store]
    K -. recover original transcript .-> A
```

## Modules and extension points

| Component | Responsibility |
|---|---|
| `chatpruner.engine` | Policy, validation, atomic turn selection, immutable result metadata |
| `chatpruner.tokens` | Counter protocol; offline JSON byte heuristic; optional tiktoken estimate |
| `chatpruner.adapters` | Chat Completions-compatible request boundary; completion reserve |
| `chatpruner.checkpoints` | Optional SQLite session-scoped original-request checkpoints with optimistic revisions |
| `chatpruner.__main__` | Offline JSON pipeline |
| Existing `SKILL.md` and `install.sh` | Independent no-API-key Skill Mode |

A future provider adapter should map its message and tool semantics before selection, account for its message framing and non-message fields, and fail closed on unsupported inputs. The existing adapter handles plain string content in a Chat Completions-shaped request only; it is not a substitute for a Responses API, Anthropic Messages, or vendor-specific coding-agent adapter.

## Getting started

From a checkout of this branch, with Python 3.9 or newer:

```bash
python -m chatpruner --help
python -m chatpruner optimize --context-window 16000 --output-reserve 2000 --recent-turns 2 --stats < request.json > optimized.json
```

The CLI writes only the optimized JSON body to stdout and content-free statistics to stderr when requested. A nonzero exit means you must not send the output. For installations via Python packaging, run `python -m pip install .` and use `chatpruner optimize ...`. For optional BPE estimates, install `python -m pip install '.[tokenizer]'` and pass `--tokenizer-model MODEL`.

### Python integration

```python
from chatpruner import BudgetError, ContextOptimizer
from chatpruner.adapters import ChatCompletionsAdapter

# Use the same full request you would otherwise send to your client.
request = {
    "model": "your-model",
    "messages": [
        {"role": "system", "content": "Keep API compatibility."},
        {"role": "user", "content": "Fix authentication."},
        {"role": "assistant", "content": "Old investigation: " * 2000},
        {"role": "user", "content": "Now add a regression test."},
    ],
    "max_completion_tokens": 1024,
}
adapter = ChatCompletionsAdapter(ContextOptimizer())
result = adapter.prepare(
    request,
    context_window=16000,  # use the actual model limit
    output_reserve=1024,
    target_input_budget=8000,  # optional cost-control cap below model capacity
    recent_turns=1,
    pinned_indices=(0,),  # zero-based indices into original messages
)
# Send only result.request through your own compatible client:
# response = client.chat.completions.create(**result.request)
print(result.stats.as_dict())
# The original request is unchanged. Keep it for recovery.
```

## Selection guarantees and limitations

- All system/developer messages, the most recent user turn(s), and explicitly pinned complete turns are protected. All old user messages are retained by default, preserving user constraints. Old assistant explanations and tool results can still contain important facts; pin those turns when needed.
- Old assistant/tool portions of a user-led turn are kept or dropped together. Parallel tool results and assistant calls cannot be separated. Unknown roles, malformed tool sequences, legacy function calls, and non-plain-text content are rejected.
- Explicit `--allow-drop-old-user-turns` / `preserve_user_messages=False` allows old full turns to be excluded. Use only after reviewing important constraints and pinning them. No instruction is inferred to be safe to delete.
- `--bypass` preserves the entire request; if it exceeds the budget, the engine raises an error instead of silently pruning.
- Set `--target-input-budget` or `target_input_budget=` to prune before reaching the model context limit. Other request fields, including tool schemas and model parameters, are included in counting and preserved unchanged. The adapter reserves at least the larger of the requested output reserve and any supplied maximum completion limit. It does not set a completion limit itself; set that correctly on the provider request.
- The default byte-based counter is a deliberately conservative heuristic for common text tokenizers, not an exact provider token count or universal upper bound. Optional tiktoken counts serialized JSON and adds framing allowance; this is also an estimate. Inject a trusted model-aware counter via the Counter protocol for a deployment requiring stronger budget guarantees.
- Budget counts are for the exact *selected serialized payload under the selected counter*, not provider usage/billing. Measure the provider response's prompt-token usage, including cached tokens, to measure actual savings. A budget error is expected when required content alone exceeds the limit.
- Selection is deterministic, lexical, and greedy: it cannot guarantee semantic relevance or optimal packing. Full request recounting per candidate favors correctness over speed on extremely long histories. No automatic summarization or fabricated facts. An external integration may supply reviewed summaries as messages and pin them.
- Keep the original request; recovery is re-optimization with different pins/budget or a bypass. Never rewrite the original transcript with the pruned payload.
- No API keys, telemetry, remote calls, automatic database writes or interception in the engine itself.

## Optional local checkpoint store

```python
from chatpruner.checkpoints import CheckpointStore, CheckpointConflict

store = CheckpointStore(".chatpruner/checkpoints.sqlite3")
# Create once with a unique session ID.
checkpoint = store.save("session-123", request, expected_revision=0)
original = store.load("session-123")
# Save a subsequent original request only with the last observed revision.
checkpoint = store.save("session-123", request,
                        expected_revision=original.revision)
# Retire the session when finished; use a new ID for another session.
store.delete("session-123", expected_revision=checkpoint.revision)
```

SQLite transactions prevent lost updates: stale writers receive `CheckpointConflict`. Session IDs are independent and never reused after deletion. Storage is opt-in, plaintext and local; use a private directory, exclude it from source control, and avoid writing credentials or sensitive transcripts. Deletion removes the logical record content but is not secure erasure of SQLite pages/backups. This API does not automatically record provider usage or archive every revision.

## Verification

```bash
python -m unittest discover -s tests -v
python scripts/lint_skill.py SKILL.md
bash -n install.sh
```

Tests exercise payload shrinkage, budget failures, instruction retention, tool-group integrity, bypass, request immutability, custom counters, CLI operation and concurrent session checkpoint updates. They do not validate provider billing or real agent integration. See BENCHMARKS.md for how to run a provider-level comparison.
