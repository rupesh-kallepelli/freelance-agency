"""SessionStart hook: gives the manager the current state of the agency."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agency_core as core  # noqa: E402

try:
    pending = core.pending_requests()
    print(f"Agency state at {core.stamp()}. Approvals waiting for the owner: {len(pending)}.")
    for r in pending[:20]:
        print(f"- {r['id']} {r['type']} | {r.get('target') or r.get('ref') or '-'} | {r['summary']}".encode("ascii", "replace").decode())
    for path in sorted((core.ROOT / "business" / "clients").glob("*/engagement.json")):
        e = core.read_json(path, {})
        print(f"- Engagement {e['slug']}: stage {e['stage']}, {e['status']}")
    settings = core.ROOT / "config" / "agency.json"
    if not settings.exists():
        core.write_json(settings, core.read_json(settings.with_name("agency.example.json"), {}))
    config = core.read_json(settings, {})
    missing = [k for k in ("agency_name", "sender_identity", "deposit_percent") if not config.get(k)]
    missing += [f"rate_cards.{market}.{k}" for market, card in config.get("rate_cards", {}).items() for k, v in card.items() if v is None]
    if missing:
        print("Not configured yet in config/agency.json: " + ", ".join(missing))
except Exception as error:
    print(f"Agency status unavailable: {type(error).__name__}: {error}")
