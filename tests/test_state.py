import subprocess
import sys
import unittest

from helpers import Agency


class State(unittest.TestCase):
    def setUp(self):
        self.one, self.two = Agency(), Agency()
        self.addCleanup(self.one.close)
        self.addCleanup(self.two.close)
        self.store = self.one.root.parent / "store"

    def state(self, agency, action, ok=True):
        run = subprocess.run([sys.executable, str(agency.root / "scripts" / "state.py"), action, "--store", str(self.store)], capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, ok, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_records_survive_between_fresh_copies(self):
        self.assertIn("first run", self.state(self.one, "pull"))
        self.one.write("business/clients/x/profile.md", "Café")
        self.one.write("projects/x/node_modules/a.js", "x")
        self.one.write("projects/x/.env", "x")
        self.state(self.one, "push")
        self.assertIn("Restored", self.state(self.two, "pull"))
        self.assertEqual((self.two.root / "business/clients/x/profile.md").read_text(encoding="utf-8"), "Café")
        self.assertFalse((self.two.root / "projects/x/node_modules").exists())
        self.assertFalse((self.two.root / "projects/x/.env").exists())
        self.state(self.two, "push")
        self.assertIn("another run saved", self.state(self.one, "push", ok=False))

    def test_refuses_bad_states(self):
        self.assertIn("pull first", self.state(self.one, "push", ok=False))
        self.state(self.one, "pull")
        self.state(self.one, "push")
        next(self.store.glob("*.gz")).write_bytes(b"half")
        self.assertIn("incomplete", self.state(self.two, "pull", ok=False))

    def test_old_snapshots_are_trimmed(self):
        self.state(self.one, "pull")
        for _ in range(16):
            self.state(self.one, "push")
        self.assertEqual(len(list(self.store.glob("*.gz"))), 14)


if __name__ == "__main__":
    unittest.main()
