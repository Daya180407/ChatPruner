#!/usr/bin/env python3
"""Persist the ChatPruner silent ledger in .chatpruner/ledger.json.

Standard library only. Used by the chatpruner skill when .chatpruner.toml
sets persist_ledger = true.

Library:
    load()              -> dict
    save(data)          -> Path
    update(key, value)  -> dict
    clear()             -> bool

CLI:
    python scripts/ledger.py show
    python scripts/ledger.py set KEY VALUE
    python scripts/ledger.py clear
    python scripts/ledger.py path
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any

LEDGER_DIR = Path(".chatpruner")
LEDGER_PATH = LEDGER_DIR / "ledger.json"

__all__ = ["LedgerError", "LEDGER_PATH", "load", "save", "update", "clear"]


class LedgerError(Exception):
    """Raised when the ledger file cannot be read or written."""


def _resolve(path: "str | os.PathLike[str] | None") -> Path:
    return Path(path) if path is not None else LEDGER_PATH


def load(path=None) -> dict[str, Any]:
    """Return the ledger as a dict. A missing file returns {}."""
    target = _resolve(path)
    try:
        raw = target.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError) as exc:
        raise LedgerError(f"cannot read {target}: {exc}") from exc
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LedgerError(f"{target} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise LedgerError(f"{target} must hold a JSON object")
    return data


def _save(data: dict[str, Any], path=None) -> Path:
    """Write data to the ledger file atomically. Return the file path."""
    if not isinstance(data, dict):
        raise LedgerError("ledger data must be a dict")
    target = _resolve(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix=".ledger.", suffix=".tmp")
    except OSError as exc:
        raise LedgerError(f"cannot write {target}: {exc}") from exc
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
            fh.write("\n")
        os.replace(tmp, target)
    except (OSError, TypeError, ValueError, UnicodeError) as exc:
        raise LedgerError(f"cannot write {target}: {exc}") from exc
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
    return target


@contextmanager
def _locked(path):
    target = _resolve(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.with_name(target.name + ".lock").open("a+b") as lock:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                if not lock.read(1):
                    lock.write(b"0")
                    lock.flush()
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            yield
    except OSError as exc:
        raise LedgerError(f"cannot lock {target}: {exc}") from exc


def save(data, path=None):
    with _locked(path):
        return _save(data, path)


def update(key: str, value: Any, path=None) -> dict[str, Any]:
    """Set one key in the ledger, save, and return the full ledger."""
    if not isinstance(key, str) or not key.strip():
        raise LedgerError("key must be a non-empty string")
    with _locked(path):
        data = load(path)
        data[key] = value
        _save(data, path)
        return data


def _clear(path=None) -> bool:
    """Delete the ledger file. Return True if a file was deleted."""
    target = _resolve(path)
    try:
        target.unlink()
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise LedgerError(f"cannot delete {target}: {exc}") from exc
    # Retain the lock inode; deleting it could split concurrent writers.
    return True


def clear(path=None) -> bool:
    if not _resolve(path).parent.exists():
        return False
    with _locked(path):
        return _clear(path)


def _decode(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 2 if not argv else 0
    cmd, rest = argv[0], argv[1:]
    if cmd in ("show", "clear", "path") and rest:
        print(f"usage: ledger.py {cmd}", file=sys.stderr)
        return 2
    try:
        if cmd == "show":
            print(json.dumps(load(), indent=2, sort_keys=True, ensure_ascii=False))
        elif cmd == "set":
            if len(rest) != 2:
                print("usage: ledger.py set KEY VALUE", file=sys.stderr)
                return 2
            update(rest[0], _decode(rest[1]))
            print(f"{rest[0]} saved in {_resolve(None)}")
        elif cmd == "clear":
            removed = clear()
            print("ledger cleared" if removed else "no ledger to clear")
        elif cmd == "path":
            print(_resolve(None))
        else:
            print(f"unknown command: {cmd}", file=sys.stderr)
            return 2
    except LedgerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
