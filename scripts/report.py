"""Builds reports from the records. Counts only what is recorded, and says when nothing is.

    python scripts/report.py daily|weekly|sales|delivery

Daily and weekly cover the last 1 or 7 days. Sales and delivery cover all time.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agency  # noqa: E402

core = agency.core
NONE = "Unavailable: nothing recorded"


def table(title: str, rows: list[tuple]) -> list[str]:
    return [f"## {title}", "", "| Measure | Value |", "| :- | :- |", *(f"| {a} | {b} |" for a, b in rows), ""]


def main() -> int:
    kind = sys.argv[1] if len(sys.argv) == 2 else ""
    if kind not in {"daily", "weekly", "sales", "delivery"}:
        print(__doc__)
        return 1
    now = core.now()
    days = {"daily": 1, "weekly": 7}.get(kind)
    since = now - timedelta(days=days) if days else datetime.min.replace(tzinfo=now.tzinfo)

    def recent(at: str | None) -> bool:
        return bool(at) and datetime.fromisoformat(at) >= since

    leads = core.read_json(agency.LEADS, [])
    clients = [core.read_json(p, {}) for p in sorted((core.ROOT / "business/clients").glob("*/engagement.json"))]
    contacts = [json.loads(x) for p in (core.ROOT / "business/outreach").glob("*/events.jsonl") for x in p.read_text(encoding="utf-8").splitlines()]
    contacts = [c for c in contacts if recent(c["at"])]
    decisions = [d for d in core.ledger_state().values() if recent(d["at"])]
    requests = [r for r in (core.read_json(p, {}) for p in core.APPROVALS.glob("APR-*.json")) if recent(r["requested_at"])]
    register = core.read_json(agency.REGISTER, [])
    money = [m for m in core.read_json(agency.FINANCE, []) if recent(m["created_at"])]

    def event(name: str) -> int:
        return sum(c["event"] == name for c in contacts)

    approved = [d for d in decisions if d["status"] in {"approved", "used"}]
    submitted, won = event("proposal_submitted"), sum(d["type"] == "accept_project" for d in approved)
    sales = [
        ("Businesses researched", sum(recent(x["created_at"]) for x in leads)),
        ("Leads scored at the qualifying level", sum(recent(x.get("scored_at")) and x["status"] in {"QUALIFIED", "ENGAGED"} for x in leads)),
        ("Message drafts put up for approval", sum(r["type"] == "send_message" for r in requests)),
        ("Messages approved", sum(d["type"] == "send_message" for d in approved)),
        ("Messages sent", event("sent")), ("Responses received", event("reply")), ("Discovery meetings", event("meeting")),
        ("Proposals submitted", submitted), ("Projects won", won),
        ("Won per proposal submitted", f"{won / submitted:.0%}" if submitted else "Unavailable: no proposals submitted"),
    ]

    def items(kinds: str | set, closed: bool | None = None) -> int:
        kinds = {kinds} if isinstance(kinds, str) else kinds
        if closed:
            return sum(r["kind"] in kinds and r["status"] == "CLOSED" and recent(r["history"][-1]["at"]) for r in register)
        return sum(r["kind"] in kinds and (r["status"] == "OPEN" if closed is False else recent(r["created_at"])) for r in register)

    finished = []
    for c in clients:
        start = next((h["at"] for h in c["history"] if h["stage"] == 7 or (h["stage"] == 6 and h["event"] == "completed stage")), None)
        end = next((h["at"] for h in reversed(c["history"]) if h["stage"] == agency.LAST_STAGE and h["event"] == "completed stage"), None)
        if start and recent(end):
            finished.append((datetime.fromisoformat(end) - datetime.fromisoformat(start)).days)
    delivery = [
        ("Projects active now", sum(c["status"] != "COMPLETED" and c["stage"] >= 7 for c in clients)),
        ("Milestones completed", items("milestone", True)),
        ("Average delivery time", f"{sum(finished) / len(finished):.0f} days" if finished else "Unavailable: no project finished"),
        ("Defects found", items("defect")), ("Defects open now", items("defect", False)), ("Rework items", items("rework")),
        ("Handovers approved", sum(d["type"] == "client_delivery" for d in approved)),
        ("Maintenance items open now", items("maintenance", False)),
    ]

    totals: dict = defaultdict(lambda: defaultdict(float))
    for m in money:
        totals[m["currency"]][m["kind"]] += m["amount"]
    finance = []
    for currency, t in sorted(totals.items()):
        def show(*kinds):
            return f"{sum(t[k] for k in kinds):,.2f} {currency}" if any(k in t for k in kinds) else NONE
        finance += [(f"Proposed value, estimate ({currency})", show("proposed")), (f"Approved project value ({currency})", show("approved")),
                    (f"Revenue received, actual ({currency})", show("revenue")), (f"Project costs, actual ({currency})", show("cost")),
                    (f"Third-party costs, actual ({currency})", show("third_party")), (f"Recurring maintenance revenue ({currency})", show("recurring_revenue")),
                    (f"Estimated profit ({currency})", f"{t['approved'] - t['estimated_cost']:,.2f} {currency}" if "approved" in t and "estimated_cost" in t
                     else "Unavailable: needs approved value and estimated cost"),
                    (f"Actual profit ({currency})", f"{t['revenue'] + t['recurring_revenue'] - t['cost'] - t['third_party']:,.2f} {currency}"
                     if ("revenue" in t or "recurring_revenue" in t) and "cost" in t else "Unavailable: needs revenue and costs")]
    if not finance:
        finance = [("All amounts", NONE)]

    waiting = core.pending_requests()
    due = [r for r in register if r["status"] == "OPEN" and (r["due"] or r["kind"] in {"risk", "issue"})]
    out = [f"# {kind.capitalize()} report", "", f"Made {core.stamp()}. " + (f"Covers the last {days} day(s) unless a line says now." if days else "Covers all time."), ""]
    if days:
        out += ["## Needs the owner", "", *([f"- {r['id']} {r['type']}: {r['summary']}" for r in waiting] or ["Nothing is waiting."]), "",
                "## Clients", "", *([f"- {c['slug']}: stage {c['stage']}, {c['status']}, client {agency.client_status(c)}, project {agency.project_status(c)}" for c in clients] or ["None yet."]), "",
                "## Deadlines, risks and issues", "", *([f"- {r['id']} {r['kind']}, due {r['due'] or 'not set'}: {r['text']}" for r in sorted(due, key=lambda r: r["due"] or "9")] or ["None recorded."]), ""]
    if kind != "delivery":
        out += table("Sales", sales)
    if kind != "sales":
        out += table("Delivery", delivery)
    out += table("Money", finance)
    name = now.strftime("%G-W%V") if kind == "weekly" else now.date().isoformat()
    path = core.ROOT / "reports" / kind / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(out))
    print(f"Saved {path.relative_to(core.ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
