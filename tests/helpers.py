import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]


class Agency:
    """A throwaway copy of the agency, so tests never touch real records."""

    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agency test ", ignore_cleanup_errors=True)  # the space is deliberate
        self.root = Path(self.temp.name) / "agency"
        self.root.mkdir()
        for name in (".claude", "config", "scripts", "templates", "examples", "docs"):
            shutil.copytree(SOURCE / name, self.root / name, ignore=shutil.ignore_patterns("__pycache__", "settings.local.json"))
        for name in ("leads/research", "leads/scores", "clients", "outreach", "proposals", "approvals", "commercial"):
            (self.root / "business" / name).mkdir(parents=True)
        for name in ("projects/active", "projects/completed", "projects/archived", "logs", "reports"):
            (self.root / name).mkdir(parents=True)

    def close(self):
        self.temp.cleanup()

    def script(self, *args):
        return subprocess.run([sys.executable, str(self.root / "scripts" / "agency.py"), *args], cwd=self.root,
                              capture_output=True, text=True, encoding="utf-8")

    def hook(self, name, payload):
        # ASCII code page on purpose: hooks must not depend on a UTF-8 console.
        env = {**os.environ, "PYTHONIOENCODING": "ascii"}
        data = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        run = subprocess.run([sys.executable, str(self.root / ".claude" / "hooks" / name)], input=data, cwd=self.root,
                             env=env, capture_output=True)
        out = run.stdout.decode("ascii").strip()
        return run.returncode, (json.loads(out) if out.startswith("{") else out), run.stderr.decode("ascii", "replace")

    def guard(self, tool, tool_input, agent="", mode="acceptEdits", event="PreToolUse"):
        code, out, _ = self.hook("guard.py", {"hook_event_name": event, "tool_name": tool, "tool_input": tool_input,
                                              "agent_type": agent, "permission_mode": mode})
        if code == 2:
            return "blocked"
        return out["hookSpecificOutput"]["permissionDecision"] if out else "normal"

    def owner_types(self, text):
        return self.hook("owner_decision.py", {"hook_event_name": "UserPromptSubmit", "prompt": text})[1]

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return relative
