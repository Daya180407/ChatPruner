"""Request-boundary adapters; no HTTP, credentials, or model calls."""
from __future__ import annotations

from .engine import ContextError, ContextOptimizer, Policy, Result


class ChatCompletionsAdapter:
    """Prepare the body passed to a Chat Completions-compatible client."""

    def __init__(self, optimizer=None):
        self.optimizer = optimizer if optimizer is not None else ContextOptimizer()

    def prepare(self, request, *, context_window: int, output_reserve: int, target_input_budget=None, **policy_options) -> Result:
        if not isinstance(request, dict):
            raise ContextError("request must be a JSON object")
        if type(context_window) is not int or context_window <= 0:
            raise ContextError("context_window must be a positive integer")
        if type(output_reserve) is not int or output_reserve < 0:
            raise ContextError("output_reserve must be a nonnegative integer")
        reserve = output_reserve
        for key in ("max_tokens", "max_completion_tokens"):
            if request.get(key) is not None:
                value = request[key]
                if type(value) is not int or value <= 0:
                    raise ContextError(f"{key} must be a positive integer")
                reserve = max(reserve, value)
        if reserve >= context_window:
            raise ContextError("output reserve must be smaller than context window")
        budget = context_window - reserve
        if target_input_budget is not None:
            if type(target_input_budget) is not int or target_input_budget <= 0:
                raise ContextError("target_input_budget must be a positive integer")
            budget = min(budget, target_input_budget)
        policy = Policy(budget, **policy_options)
        return self.optimizer.optimize(request, policy)
