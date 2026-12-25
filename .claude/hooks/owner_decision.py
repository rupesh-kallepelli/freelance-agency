"""UserPromptSubmit hook: records APPROVE / REJECT / REVOKE typed by the owner.

The whole message must be the decision, for example:
    APPROVE APR-0001
    REJECT APR-0002: too expensive
Text inside a longer message, a file or a tool result is never treated as approval.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agency_core as core  # noqa: E402

DECISION = re.compile(r"\s*(APPROVE|REJECT|REVOKE)\s+(APR-\d{4,}(?:[\s,]+APR-\d{4,})*)\s*(?:[:\-]\s*(.*))?\s*", re.I | re.S)
# In a claude.ai project the owner's message arrives inside an envelope whose text is escaped.
ENVELOPE = re.compile(r"\s*<wake reason=\"mention\"[^>]*>(.*)</wake>.*", re.S)
OWNER_MESSAGE = re.compile(r"<message ([^>]*\btrigger=\"true\"[^>]*)>([^<]*)</message>")
EVENT = {"APPROVE": "approved", "REJECT": "rejected", "REVOKE": "revoked"}


def typed_text(prompt: str) -> str:
    envelope = ENVELOPE.fullmatch(prompt)
    if not envelope:
        return prompt
    found = OWNER_MESSAGE.findall(envelope.group(1))
    if len(found) == 1 and 'from="human"' in found[0][0] and 'trust="principal"' in found[0][0]:
        return found[0][1]
    return ""


def main() -> None:
    data = core.hook_input()
    match = DECISION.fullmatch(typed_text(data.get("prompt") or ""))
    if not match or data.get("agent_id"):
        return
    verb, note = match.group(1).upper(), (match.group(3) or "").strip()
    ids = list(dict.fromkeys(i.upper() for i in re.findall(r"APR-\d+", match.group(2), re.I)))
    lines, events = [], []
    with core.lock():
        state = core.ledger_state()
        for ident in ids:
            request = core.read_json(core.APPROVALS / f"{ident}.json", None)
            if not request:
                raise ValueError(f"{ident} does not exist")
            previous = state.get(ident, {}).get("status")
            if verb == "REVOKE" and previous != "approved":
                raise ValueError(f"{ident} is not currently approved")
            if verb != "REVOKE" and previous:
                raise ValueError(f"{ident} was already {previous}")
            if verb == "APPROVE" and request.get("artifact") and core.file_hash(request["artifact"]) != request["sha256"]:
                raise ValueError(f"{request['artifact']} changed after {ident} was requested; ask for a new request")
            events.append({"event": EVENT[verb], "at": core.stamp(), "note": note, **{
                k: request.get(k) for k in ("id", "type", "ref", "target", "artifact", "sha256", "summary")}})
            lines.append(f"{ident} {EVENT[verb]}: {request['type']} | target: {request.get('target') or '-'} | "
                         f"file: {request.get('artifact') or '-'} | {request['summary']}")
        for event in events:
            core.append_jsonl(core.LEDGER, event)
    for event in events:
        core.audit("owner_" + event["event"], id=event["id"], type=event["type"])
    text = "\n".join(lines)
    core.emit({"systemMessage": text, "hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit", "additionalContext": "Owner decision recorded in the ledger.\n" + text}})


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        core.emit({"decision": "block", "reason": f"Decision NOT recorded: {error}"})
