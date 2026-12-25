"""Shared helpers for the agency hooks and scripts/agency.py. Standard library only."""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APPROVALS = ROOT / "business" / "approvals"
LEDGER = APPROVALS / "ledger.jsonl"
DNC = ROOT / "business" / "leads" / "do-not-contact.json"
AUDIT = ROOT / "logs" / "approvals" / "audit.jsonl"
ERRORS = ROOT / "logs" / "errors" / "errors.jsonl"
ACTIVITY = ROOT / "logs" / "agent-activity" / "activity.jsonl"
MANAGER = "agency-manager"

APPROVAL_TYPES = {
    "send_message": "Send an email, message or proposal, or contact a prospect or client",
    "client_commitment": "Make a promise or commitment to a client",
    "quote_price": "Quote or change a price",
    "accept_project": "Accept a project or sign a contract",
    "payment_terms": "Agree to payment terms",
    "share_confidential": "Share confidential client information",
    "purchase": "Buy a service or subscription",
    "paid_api": "Make paid API calls or incur cloud costs",
    "production_access": "Access or modify a production system",
    "deploy_production": "Deploy to production",
    "delete_data": "Delete client data or a repository",
    "irreversible": "Make another irreversible change",
    "design_signoff": "Finalize a major design decision",
    "client_delivery": "Hand a finished deliverable to the client",
}

# Approvals that authorise one action. They are used up when it succeeds and they expire.
ACTION_TYPES = {"send_message", "deploy_production"}
ACTION_TTL = timedelta(days=7)


def now() -> datetime:
    return datetime.now(timezone.utc)


def stamp() -> str:
    return now().isoformat(timespec="seconds")


def read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def append_jsonl(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(value, ensure_ascii=False) + "\n")


@contextlib.contextmanager
def lock(name: str = "agency", timeout: float = 10.0):
    """Cross-platform lock, because background agents may write at the same time."""
    path = ROOT / "logs" / f".{name}.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout
    while True:
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except (FileExistsError, PermissionError):
            with contextlib.suppress(OSError):
                if time.time() - path.stat().st_mtime > 60:
                    path.unlink()
                    continue
            if time.monotonic() > deadline:
                raise TimeoutError(f"Another process holds {path}")
            time.sleep(0.05)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            path.unlink()


def inside_root(relative: str) -> Path:
    path = (ROOT / relative).resolve()
    if path != ROOT and ROOT not in path.parents:
        raise ValueError(f"{relative} is outside the agency folder")
    return path


def file_hash(relative: str) -> str:
    # Line endings are normalised so a Windows checkout does not invalidate an approval.
    data = inside_root(relative).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def ledger_state() -> dict:
    """Replay the append-only ledger. The latest event for an approval wins."""
    state: dict = {}
    if LEDGER.exists():
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            if event["event"] == "used":
                if event["id"] in state:
                    state[event["id"]]["status"] = "used"
            else:
                state[event["id"]] = {**event, "status": event["event"]}
    return state


def is_live(record: dict) -> tuple[bool, str]:
    """Is this owner decision still a valid approval of the same content?"""
    if record["status"] != "approved":
        return False, f"{record['id']} is {record['status']}"
    if record["type"] in ACTION_TYPES and now() - datetime.fromisoformat(record["at"]) > ACTION_TTL:
        return False, f"{record['id']} has expired"
    if record.get("artifact"):
        try:
            if file_hash(record["artifact"]) != record["sha256"]:
                return False, f"{record['artifact']} changed after {record['id']} was approved"
        except (OSError, ValueError):
            return False, f"{record['artifact']} is missing"
    return True, "ok"


def live_approvals(kind: str) -> list[dict]:
    """Approvals strong enough to unlock an action: only those a hook recorded from the owner's own typing."""
    return [r for r in ledger_state().values()
            if r["type"] == kind and r.get("source") != "project-chat" and is_live(r)[0]]


def pending_requests() -> list[dict]:
    decided = ledger_state()
    requests = (read_json(p, {}) for p in sorted(APPROVALS.glob("APR-*.json")))
    return [r for r in requests if r.get("id") and r["id"] not in decided]


SECRET = re.compile(r"(?i)((?:password|passwd|secret|token|api[_-]?key|authorization)\S{0,3}[=:\s]+)\S+")


def audit(event: str, **fields) -> None:
    clean = {k: SECRET.sub(r"\1[redacted]", v)[:400] if isinstance(v, str) else v for k, v in fields.items()}
    append_jsonl(AUDIT, {"at": stamp(), "event": event, **clean})


def hook_input() -> dict:
    # Windows consoles default to a legacy code page, so decode explicitly.
    return json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))


def emit(value: dict) -> None:
    sys.stdout.write(json.dumps(value))  # ASCII-only output is safe on every code page
