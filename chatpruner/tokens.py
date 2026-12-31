"""Count a serialized request for context budgeting, not provider billing."""
from __future__ import annotations

import json
from typing import Mapping, Protocol


class Counter(Protocol):
    name: str

    def count(self, request: Mapping) -> int:
        """Return a nonnegative budget unit count."""


def serialized(request: Mapping) -> str:
    return json.dumps(request, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


class JsonByteCounter:
    """Conservative heuristic for common text tokenizers; not a hard provider bound."""
    name = "utf8-json-bytes-estimate"

    def count(self, request: Mapping) -> int:
        return len(serialized(request).encode("utf-8")) + 16 * len(request.get("messages", []))


class TiktokenCounter:
    """Optional BPE count of request JSON plus framing allowance; still an estimate."""

    def __init__(self, model: str):
        try:
            import tiktoken
        except ImportError as exc:
            raise ValueError("Install the optional tiktoken dependency first") from exc
        try:
            self._encoding = tiktoken.encoding_for_model(model)
        except KeyError as exc:
            raise ValueError("Unknown tokenizer model; supply a custom counter instead") from exc
        self.name = "tiktoken-json-estimate:" + model

    def count(self, request: Mapping) -> int:
        return len(self._encoding.encode_ordinary(serialized(request))) + 16 * len(request.get("messages", []))
