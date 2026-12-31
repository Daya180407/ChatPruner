"""Deterministic, non-destructive selection of text chat context."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
import re
from typing import Any, Mapping, Tuple

from .tokens import Counter, JsonByteCounter, serialized


class ContextError(ValueError):
    """Invalid or unsupported context; do not send a partial request."""


class BudgetError(ContextError):
    """Mandatory context cannot fit under the selected counter."""


@dataclass(frozen=True)
class Policy:
    input_budget: int
    recent_turns: int = 2
    preserve_user_messages: bool = True
    pinned_indices: Tuple[int, ...] = ()
    bypass: bool = False

    def __post_init__(self):
        if type(self.input_budget) is not int or self.input_budget <= 0:
            raise ContextError("input_budget must be a positive integer")
        if type(self.recent_turns) is not int or self.recent_turns < 1:
            raise ContextError("recent_turns must be at least one")
        if type(self.preserve_user_messages) is not bool or type(self.bypass) is not bool:
            raise ContextError("policy flags must be boolean")
        if not isinstance(self.pinned_indices, (list, tuple)) or any(type(x) is not int or x < 0 for x in self.pinned_indices):
            raise ContextError("pinned_indices must contain nonnegative integer indices")
        object.__setattr__(self, "pinned_indices", tuple(self.pinned_indices))


@dataclass(frozen=True)
class Stats:
    before: int
    after: int
    budget: int
    removed_messages: int
    counter: str

    def as_dict(self):
        return {"before_units": self.before, "after_units": self.after,
                "input_budget": self.budget, "removed_messages": self.removed_messages,
                "counter": self.counter,
                "reduction_percent": round(100 * (self.before - self.after) / self.before, 2) if self.before else 0.0}


@dataclass(frozen=True)
class Result:
    request: dict
    kept_indices: Tuple[int, ...]
    removed_indices: Tuple[int, ...]
    stats: Stats


def _validate_and_group(messages):
    """Group by user turn. Every assistant/tool transaction is kept as a unit."""
    if not isinstance(messages, list) or not messages:
        raise ContextError("messages must be a nonempty list")
    prefix, turns, pending, seen = [], [], set(), set()
    for i, msg in enumerate(messages):
        if not isinstance(msg, dict):
            raise ContextError(f"message {i} must be an object")
        role = msg.get("role")
        if role not in ("system", "developer", "user", "assistant", "tool"):
            raise ContextError(f"unsupported role at message {i}")
        if msg.get("function_call") is not None:
            raise ContextError(f"legacy function_call at message {i} is unsupported")
        calls = msg.get("tool_calls")
        if calls is not None and (role != "assistant" or not isinstance(calls, list) or not calls):
            raise ContextError(f"invalid tool_calls at message {i}")
        content = msg.get("content")
        if not isinstance(content, str) and not (role == "assistant" and content is None and calls):
            raise ContextError(f"message {i} must contain plain text (or assistant tool calls)")
        if pending and role != "tool":
            raise ContextError(f"unanswered tool calls before message {i}")
        if role == "tool":
            ident = msg.get("tool_call_id")
            if not isinstance(ident, str) or ident not in pending:
                raise ContextError(f"orphan or duplicate tool result at message {i}")
            pending.remove(ident)
        if calls:
            for call in calls:
                if not isinstance(call, dict) or call.get("type") != "function":
                    raise ContextError(f"unsupported tool call at message {i}")
                ident, fn = call.get("id"), call.get("function")
                if (not isinstance(ident, str) or not ident or ident in seen or
                        not isinstance(fn, dict) or not isinstance(fn.get("name"), str) or
                        not fn["name"] or not isinstance(fn.get("arguments"), str)):
                    raise ContextError(f"invalid or repeated tool call at message {i}")
                seen.add(ident)
                pending.add(ident)
        if role == "user":
            turns.append([i])
        elif turns:
            turns[-1].append(i)
        elif role in ("system", "developer"):
            prefix.append(i)
        else:
            raise ContextError("assistant/tool message before the first user message is unsupported")
    if pending:
        raise ContextError("request ends with unanswered tool calls")
    if not turns:
        raise ContextError("at least one user message is required")
    return prefix, turns


def _terms(text):
    return set(re.findall(r"[\w./-]+", text.casefold()))


class ContextOptimizer:
    def __init__(self, counter: Counter | None = None):
        self.counter = counter if counter is not None else JsonByteCounter()

    def _count(self, request: Mapping) -> int:
        try:
            result = self.counter.count(request)
        except (ValueError, TypeError, UnicodeError, OverflowError) as exc:
            raise ContextError("request could not be counted") from exc
        if type(result) is not int or result < 0:
            raise ContextError("counter must return a nonnegative integer")
        return result

    def optimize(self, request: dict[str, Any], policy: Policy) -> Result:
        if not isinstance(request, dict):
            raise ContextError("request must be a JSON object")
        try:
            serialized(request)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ContextError("request must be JSON serializable") from exc
        messages = request.get("messages")
        prefix, turns = _validate_and_group(messages)
        if any(i >= len(messages) for i in policy.pinned_indices):
            raise ContextError("pinned index is outside the request")
        original = deepcopy(request)
        before = self._count(original)
        all_indices = tuple(range(len(messages)))

        def build(indices):
            # Use only the private copy; never alter the caller's transcript.
            return {**original, "messages": [original["messages"][i] for i in sorted(indices)]}

        def finish(indices, payload, after):
            kept = tuple(sorted(indices))
            removed = tuple(i for i in all_indices if i not in indices)
            return Result(payload, kept, removed, Stats(before, after, policy.input_budget, len(removed), self.counter.name))

        if before <= policy.input_budget:
            return finish(set(all_indices), original, before)
        if policy.bypass:
            raise BudgetError("bypass requested but the full request exceeds the input budget")

        required = set(prefix)
        pinned = set(policy.pinned_indices)
        candidates = []
        query = _terms(messages[turns[-1][0]]["content"])
        cutoff = max(0, len(turns) - policy.recent_turns)
        for pos, group in enumerate(turns):
            # A protected system/developer insertion protects its whole turn.
            if (pos >= cutoff or pinned.intersection(group) or
                    any(messages[i]["role"] in ("system", "developer") for i in group)):
                required.update(group)
                continue
            if policy.preserve_user_messages:
                required.add(group[0])
            optional = set(group) - required
            if optional:
                terms = set()
                for i in group:
                    terms.update(_terms(messages[i].get("content") or ""))
                score = len(query.intersection(terms))
                candidates.append((score, pos, optional))

        after = self._count(build(required))
        if after > policy.input_budget:
            raise BudgetError(f"mandatory context requires {after} budget units; limit is {policy.input_budget}. Increase the budget or explicitly review protection settings.")

        # Prefer lexical relevance, then recency. Recount each complete candidate
        # request so custom counters can account for non-additive framing.
        for _, _, group in sorted(candidates, key=lambda item: (item[0], item[1]), reverse=True):
            trial = required | group
            trial_count = self._count(build(trial))
            if trial_count <= policy.input_budget:
                required = trial
                after = trial_count
        return finish(required, build(required), after)
