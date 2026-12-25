"""Keeps the agency's private records between scheduled cloud runs.

    python scripts/state.py pull --store <private folder>
    python scripts/state.py push --store <private folder>

A cloud session starts from a fresh copy of the public repository, which holds no client data.
Pull restores the newest snapshot, and push saves a new one. Push refuses if another run saved
a snapshot after this one pulled. The newest 14 snapshots are kept.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEP = ["business", "projects", "reports", "logs", "config/agency.json"]
SKIP = {"node_modules", ".venv", "__pycache__", "dist", "coverage", ".next", ".env"}
MARK = ROOT / "logs" / ".state-base"
SNAPSHOTS = 14


def newest(store: Path) -> str:
    return max((p.name for p in store.glob("state-*.tar.gz")), default="")


def wanted(info: tarfile.TarInfo):
    parts = Path(info.name).parts
    if set(parts) & SKIP or parts[-1].endswith((".lock", ".tmp")) or parts[-1] in {MARK.name, ".gitkeep"}:
        return None
    return info


def pull(store: Path) -> None:
    if MARK.exists():
        raise SystemExit("ERROR: this copy already holds pulled records. Push them first, or start from a fresh copy.")
    name = newest(store)
    if name:
        data = (store / name).read_bytes()
        check = store / f"{name}.sha256"
        if not check.exists() or check.read_text(encoding="ascii").strip() != hashlib.sha256(data).hexdigest():
            raise SystemExit(f"ERROR: {name} is incomplete. Wait a minute and pull again. Do not start with empty records.")
        with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as handle:
            handle.write(data)
        with tarfile.open(handle.name) as archive:
            archive.extractall(ROOT, filter="data")
        Path(handle.name).unlink()
    MARK.write_text(name, encoding="ascii")
    print(f"Restored {name}" if name else "No records yet: this is the first run")


def push(store: Path) -> None:
    if not MARK.exists():
        raise SystemExit("ERROR: pull first, so that newer records are not overwritten.")
    store.mkdir(parents=True, exist_ok=True)
    base = MARK.read_text(encoding="ascii")
    if newest(store) != base:
        raise SystemExit(f"ERROR: another run saved {newest(store)} after this one pulled {base or 'nothing'}. Nothing was overwritten.")
    name = f"state-{datetime.now(timezone.utc):%Y%m%dT%H%M%S%f}.tar.gz"
    with tempfile.TemporaryDirectory() as folder:
        local = Path(folder) / name
        with tarfile.open(local, "w:gz") as archive:
            for item in KEEP:
                if (ROOT / item).exists():
                    archive.add(ROOT / item, arcname=item, filter=wanted)
        data = local.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    (store / f"{name}.sha256").write_text(digest, encoding="ascii")
    (store / name).write_bytes(data)
    for attempt in range(6):  # shared storage can lag behind a write
        if hashlib.sha256((store / name).read_bytes()).hexdigest() == digest:
            break
        time.sleep(2)
    else:
        raise SystemExit(f"ERROR: {name} could not be read back correctly")
    MARK.write_text(name, encoding="ascii")
    for old in sorted(store.glob("state-*.tar.gz"))[:-SNAPSHOTS]:
        old.unlink()
        (store / f"{old.name}.sha256").unlink(missing_ok=True)
    print(f"Saved {name} ({len(data)} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["pull", "push"])
    parser.add_argument("--store", required=True, type=Path)
    args = parser.parse_args()
    (pull if args.action == "pull" else push)(args.store)


if __name__ == "__main__":
    main()
