import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from memory_store import MemoryStore


class MemoryStoreTests(unittest.TestCase):
    def test_record_survives_a_new_command_process(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "memory.sqlite3"
            source = "user explicitly asked to remember"
            script = Path(__file__).with_name("memory_store.py")

            saved = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--db",
                    str(database),
                    "remember",
                    "--user",
                    "demo-user",
                    "--key",
                    "work_hours",
                    "--value",
                    "daytime preferred",
                    "--source",
                    source,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            recalled = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--db",
                    str(database),
                    "recall",
                    "--user",
                    "demo-user",
                    "--key",
                    "work_hours",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertIn("Saved memory: work_hours", saved.stdout)
            self.assertIn("daytime preferred", recalled.stdout)
            self.assertIn(source, recalled.stdout)

    def test_records_are_scoped_by_user(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(Path(directory) / "memory.sqlite3")
            store.remember("user-a", "work_hours", "daytime", "user request")
            self.assertIsNone(store.recall("user-b", "work_hours"))

    def test_remember_updates_and_forget_removes_a_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(Path(directory) / "memory.sqlite3")
            store.remember("demo-user", "work_hours", "daytime", "first request")
            store.remember("demo-user", "work_hours", "evening", "correction")

            item = store.recall("demo-user", "work_hours")
            self.assertIsNotNone(item)
            assert item is not None
            self.assertEqual(item.value, "evening")
            self.assertEqual(item.source, "correction")
            self.assertTrue(store.forget("demo-user", "work_hours"))
            self.assertIsNone(store.recall("demo-user", "work_hours"))


if __name__ == "__main__":
    unittest.main()
