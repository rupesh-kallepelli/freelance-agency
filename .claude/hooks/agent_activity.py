"""SubagentStart and SubagentStop hook: records which agent worked and when. It never blocks."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agency_core as core  # noqa: E402

try:
    data = core.hook_input()
    core.append_jsonl(core.ACTIVITY, {"at": core.stamp(), "event": data.get("hook_event_name"), "agent": data.get("agent_type"), "agent_id": data.get("agent_id")})
except Exception as error:
    print(f"Agent activity was not recorded: {type(error).__name__}", file=sys.stderr)
