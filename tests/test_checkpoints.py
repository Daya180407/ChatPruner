from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from chatpruner.checkpoints import CheckpointConflict, CheckpointStore
from chatpruner import ContextError


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state" / "checkpoints.sqlite3"
        self.store = CheckpointStore(self.path)
        self.body = {"messages": [{"role": "user", "content": "hello"}]}

    def test_roundtrip_and_session_isolation(self):
        first = self.store.save("session-a", self.body, expected_revision=0)
        self.assertEqual(first.revision, 1)
        self.assertEqual(self.store.load("session-a").request, self.body)
        self.assertIsNone(self.store.load("session-b"))
        second = self.store.save("session-a", {"messages": []}, expected_revision=1)
        self.assertEqual(second.revision, 2)
        self.assertEqual(CheckpointStore(self.path).load("session-a").revision, 2)

    def test_concurrent_revision_conflict(self):
        self.store.save("session-a", self.body, expected_revision=0)
        def write(i):
            try:
                self.store.save("session-a", {"number": i}, expected_revision=1)
                return True
            except CheckpointConflict:
                return False
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(write, range(4)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(self.store.load("session-a").revision, 2)

    def test_delete_requires_revision(self):
        self.store.save("session-a", self.body, expected_revision=0)
        with self.assertRaises(CheckpointConflict):
            self.store.delete("session-a", expected_revision=0)
        self.assertTrue(self.store.delete("session-a", expected_revision=1))
        self.assertIsNone(self.store.load("session-a"))
        with self.assertRaises(CheckpointConflict):
            self.store.save("session-a", self.body, expected_revision=0)

    def test_invalid_ids_and_revision(self):
        for bad in ("../../outside", "", "a/b", 1):
            with self.assertRaises(ContextError):
                self.store.load(bad)
        with self.assertRaises(ContextError):
            self.store.save("session-a", self.body, expected_revision=True)
