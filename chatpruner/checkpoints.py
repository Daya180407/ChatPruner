"""Opt-in local checkpoint store. No automatic transcript persistence."""
from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sqlite3

from .engine import ContextError
from .tokens import serialized


class CheckpointConflict(ContextError):
    """A concurrent writer changed the checkpoint revision."""


@dataclass(frozen=True)
class Checkpoint:
    session_id: str
    revision: int
    request: dict


class CheckpointStore:
    """One saved complete request per session, with compare-and-swap revisions.

    Callers explicitly save their original, unpruned request. Files are plaintext;
    choose a trusted private directory and avoid storing secrets.
    """
    MAX_BYTES = 16 * 1024 * 1024

    def __init__(self, path):
        self.path = Path(path)
        try:
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            try:
                fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                os.close(fd)
            except FileExistsError:
                if not self.path.is_file() or self.path.is_symlink():
                    raise ContextError("checkpoint path must be a regular file")
            with closing(self._connect()) as conn, conn:
                conn.execute("""CREATE TABLE IF NOT EXISTS checkpoints (
                    session_id TEXT PRIMARY KEY,
                    revision INTEGER NOT NULL CHECK(revision > 0),
                    request TEXT
                )""")
        except (OSError, sqlite3.Error) as exc:
            raise ContextError("could not initialize checkpoint store") from exc

    def _connect(self):
        return sqlite3.connect(str(self.path), timeout=10)

    @staticmethod
    def _validate_id(session_id):
        if not isinstance(session_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", session_id):
            raise ContextError("invalid checkpoint session ID")

    @staticmethod
    def _validate_revision(expected_revision):
        if type(expected_revision) is not int or expected_revision < 0:
            raise ContextError("expected_revision must be a nonnegative integer")

    def load(self, session_id):
        self._validate_id(session_id)
        try:
            with closing(self._connect()) as conn:
                row = conn.execute("SELECT revision, request FROM checkpoints WHERE session_id=?", (session_id,)).fetchone()
            if row is None or row[1] is None:
                return None
            body = json.loads(row[1])
            if not isinstance(body, dict):
                raise ContextError("checkpoint has invalid request data")
            return Checkpoint(session_id, row[0], body)
        except (sqlite3.Error, ValueError, TypeError) as exc:
            raise ContextError("could not read checkpoint") from exc

    def save(self, session_id, request, *, expected_revision):
        self._validate_id(session_id)
        self._validate_revision(expected_revision)
        if not isinstance(request, dict):
            raise ContextError("checkpoint request must be an object")
        try:
            payload = serialized(request)
            if len(payload.encode("utf-8")) > self.MAX_BYTES:
                raise ContextError("checkpoint exceeds size limit")
        except (TypeError, ValueError, UnicodeError) as exc:
            raise ContextError("invalid checkpoint request or size") from exc
        try:
            with closing(self._connect()) as conn, conn:
                conn.execute("BEGIN IMMEDIATE")
                row = conn.execute("SELECT revision, request FROM checkpoints WHERE session_id=?", (session_id,)).fetchone()
                current = row[0] if row else 0
                if row is not None and row[1] is None:
                    raise CheckpointConflict("session ID has been retired; use a new ID")
                if current != expected_revision:
                    raise CheckpointConflict("checkpoint revision changed")
                revision = current + 1
                conn.execute("INSERT INTO checkpoints VALUES (?, ?, ?) ON CONFLICT(session_id) DO UPDATE SET revision=excluded.revision, request=excluded.request", (session_id, revision, payload))
            return Checkpoint(session_id, revision, json.loads(payload))
        except sqlite3.Error as exc:
            raise ContextError("could not save checkpoint") from exc

    def delete(self, session_id, *, expected_revision):
        self._validate_id(session_id)
        self._validate_revision(expected_revision)
        try:
            with closing(self._connect()) as conn, conn:
                conn.execute("BEGIN IMMEDIATE")
                row = conn.execute("SELECT revision, request FROM checkpoints WHERE session_id=?", (session_id,)).fetchone()
                current = row[0] if row else 0
                if current != expected_revision:
                    raise CheckpointConflict("checkpoint revision changed")
                if row is None or row[1] is None:
                    return False
                # Retire the ID so stale writers cannot overwrite a recreated session.
                conn.execute("UPDATE checkpoints SET revision=revision+1, request=NULL WHERE session_id=?", (session_id,))
                return True
        except sqlite3.Error as exc:
            raise ContextError("could not delete checkpoint") from exc
