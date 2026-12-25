"""Record keeping for the agency. Standard library only; runs on Windows, macOS and Linux.

    python scripts/agency.py status
    python scripts/agency.py lead import business/leads/research/<file>.json
    python scripts/agency.py lead score LEAD-0001 business/leads/scores/<file>.json
    python scripts/agency.py lead list
    python scripts/agency.py dnc add person@example.com --reason "asked us to stop"
    python scripts/agency.py engagement start LEAD-0001 --slug client-name
    python scripts/agency.py engagement check|advance client-name
    python scripts/agency.py engagement hold|resume client-name --note "..."
    python scripts/agency.py engagement reopen client-name --stage 9 --note "change request CR-01"
    python scripts/agency.py approval request --type send_message --target a@example.com --ref client-name \\
        --artifact business/outreach/client-name/outreach-01.md --summary "First email"
    python scripts/agency.py approval list
    python scripts/agency.py project init client-name
    python scripts/agency.py contact log client-name --event sent --channel email --file <path> --note "..."
    python scripts/agency.py register add --kind deadline --ref client-name --text "..." --due 2027-03-01
    python scripts/agency.py register close REG-0001 --note "..."
    python scripts/agency.py estimate business/proposals/client-name/estimate.json
    python scripts/agency.py finance add --ref client-name --kind revenue --amount 480 --currency INR --source "..."

This script never sends, deploys, buys or approves anything.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude" / "hooks"))
import agency_core as core  # noqa: E402

LAST_STAGE = 11
REGISTER = core.ROOT / "business" / "register.json"
FINANCE = core.ROOT / "business" / "commercial" / "finance.json"
LEADS = core.ROOT / "business" / "leads" / "leads.json"
PLACEHOLDER = re.compile(r"\{\{[^}\n]+\}\}")


class Problem(Exception):
    """A clear, expected error for the user."""


def stages() -> list[dict]:
    return core.read_json(core.ROOT / "config" / "workflow.json", {})["stages"]


# ---------- leads ----------

def domain(url: str) -> str:
    host = urlsplit(url if "//" in url else "//" + url).hostname or ""
    return host.lower().removeprefix("www.")


def name_key(name: str) -> str:
    words = re.findall(r"\w+", name.lower())
    return " ".join(w for w in words if w not in {"ltd", "limited", "llc", "inc", "pvt", "private", "gmbh", "co"})


def lead_errors(lead: dict) -> list[str]:
    errors = [f"missing {k}" for k in ("business_name", "country", "location", "industry", "description", "problem", "proposed_solution", "researched_on") if not lead.get(k)]
    if not lead.get("website") and not lead.get("no_website_evidence"):
        errors.append("needs a website, or no_website_evidence saying how its absence was checked")
    if lead.get("lead_type") not in {"posted_project", "business_need"}:
        errors.append("lead_type must be posted_project or business_need; jobs and staffing roles are not leads")
    if lead.get("confidence") not in {"low", "medium", "high"}:
        errors.append("confidence must be low, medium or high")
    facts = lead.get("facts") or []
    if not facts:
        errors.append("needs at least one verified fact")
    for i, fact in enumerate(facts, 1):
        if not fact.get("statement") or not str(fact.get("source", "")).startswith(("http://", "https://")) or not fact.get("checked_on"):
            errors.append(f"fact {i} needs statement, source (a web address) and checked_on")
    for i, contact in enumerate(lead.get("contacts") or [], 1):
        if not contact.get("value") or not str(contact.get("source", "")).startswith(("http://", "https://")):
            errors.append(f"contact {i} needs value and the public page it came from")
    return errors


def save_leads(leads: list[dict], lead: dict, event: str) -> None:
    """Write the database, and keep every change in an append-only history."""
    core.write_json(LEADS, leads)
    core.append_jsonl(LEADS.with_name("history.jsonl"), {"at": core.stamp(), "event": event, "lead": lead})


def lead_import(args) -> None:
    source = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
    source = source if isinstance(source, list) else [source]
    added = 0
    with core.lock():
        leads = core.read_json(LEADS, [])
        for lead in source:
            label = lead.get("business_name") or "(no name)"
            errors = lead_errors(lead)
            if errors:
                print(f"REJECTED {label}: {'; '.join(errors)}")
                continue
            site, key = domain(lead.get("website") or ""), (name_key(label), str(lead["location"]).lower())
            twin = next((x for x in leads if (site and domain(x.get("website") or "") == site)
                         or (name_key(x["business_name"]), str(x["location"]).lower()) == key), None)
            if twin:
                print(f"DUPLICATE {label}: already {twin['id']}")
                continue
            ident = f"LEAD-{max([int(x['id'][5:]) for x in leads], default=0) + 1:04d}"
            leads.append({**lead, "id": ident, "status": "NEW", "score": None, "created_at": core.stamp()})
            save_leads(leads, leads[-1], "imported")
            added += 1
            print(f"ADDED {ident} {label}")
    print(f"{added} added, {len(source) - added} skipped")


def find_lead(leads: list[dict], ident: str) -> dict:
    lead = next((x for x in leads if x["id"] == ident.upper()), None)
    if not lead:
        raise Problem(f"{ident} does not exist")
    return lead


def lead_score(args) -> None:
    rubric = core.read_json(core.ROOT / "config" / "scoring.json", {})
    scores = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
    total = 0.0
    for criterion, weight in rubric["weights"].items():
        entry = scores.get(criterion)
        if not entry or not isinstance(entry.get("score"), int) or not 0 <= entry["score"] <= 5:
            raise Problem(f"{criterion} needs an integer score from 0 to 5")
        if entry["score"] > 1 and not str(entry.get("evidence", "")).strip():
            raise Problem(f"{criterion} scores {entry['score']} without evidence; use 0 or 1 when nothing is known")
        total += entry["score"] / 5 * weight
    total = round(total)
    status = "QUALIFIED" if total >= rubric["qualified_at"] else "NURTURE" if total >= rubric["nurture_at"] else "REJECTED"
    with core.lock():
        leads = core.read_json(LEADS, [])
        lead = find_lead(leads, args.id)
        if status == "QUALIFIED" and not lead.get("contacts"):
            status = "NURTURE"
            print("No public contact channel is recorded, so this lead is held at NURTURE")
        lead.update(score=total, score_detail={k: scores[k] for k in rubric["weights"]}, status=status, scored_at=core.stamp())
        save_leads(leads, lead, "scored")
    print(f"{lead['id']} {lead['business_name']}: {total}/100, {status}")


def lead_list(args) -> None:
    leads = core.read_json(LEADS, [])
    for lead in sorted(leads, key=lambda x: -(x["score"] or 0)):
        if not args.status or lead["status"] == args.status.upper():
            print(f"{lead['id']}  {lead['score'] if lead['score'] is not None else '--':>3}  {lead['status']:<10} {lead['business_name']}")
    if not leads:
        print("No leads yet")


def dnc_add(args) -> None:
    with core.lock():
        entries = core.read_json(core.DNC, [])
        if not any(e["contact"].lower() == args.contact.lower() for e in entries):
            entries.append({"contact": args.contact.lower(), "reason": args.reason, "added_at": core.stamp()})
            core.write_json(core.DNC, entries)
    print(f"{args.contact} will not be contacted")


# ---------- engagements ----------

def engagement_path(slug: str) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise Problem("A slug uses lowercase letters, digits and single hyphens")
    return core.ROOT / "business" / "clients" / slug / "engagement.json"


def load_engagement(slug: str) -> dict:
    data = core.read_json(engagement_path(slug), None)
    if not data:
        raise Problem(f"No engagement named {slug}")
    return data


def log_event(engagement: dict, text: str) -> None:
    engagement["history"].append({"at": core.stamp(), "stage": engagement["stage"], "event": text})


def engagement_start(args) -> None:
    with core.lock():
        leads = core.read_json(LEADS, [])
        lead = find_lead(leads, args.lead)
        if lead["status"] != "QUALIFIED":
            raise Problem(f"{lead['id']} is {lead['status']}; only a qualified lead becomes an engagement")
        path = engagement_path(args.slug)
        if path.exists():
            raise Problem(f"{args.slug} already exists")
        data = {"slug": args.slug, "lead": lead["id"], "client": lead["business_name"], "stage": 3, "status": "IN_PROGRESS", "history": []}
        log_event(data, "started")
        core.write_json(path, data)
        lead["status"] = "ENGAGED"
        save_leads(leads, lead, "engaged")
    print(f"{args.slug} opened at stage 3 (Prepare outreach), owner lead-sales-agent")


def move_project(slug: str, source: str, target: str) -> None:
    old, new = (core.ROOT / "projects" / place / slug for place in (source, target))
    if old.exists():
        if new.exists():
            raise Problem(f"projects/{target}/{slug} already exists")
        new.parent.mkdir(parents=True, exist_ok=True)
        old.rename(new)


def client_status(e: dict) -> str:
    if e.get("outcome"):
        return e["outcome"].upper()
    if e["status"] == "COMPLETED":
        return "MAINTENANCE"
    return "PROSPECT" if e["stage"] <= 4 else "IN_DISCUSSION" if e["stage"] <= 6 else "ACTIVE" if e["stage"] <= 10 else "HANDOVER"


def project_status(e: dict) -> str:
    if e["stage"] < 7:
        return "NOT_STARTED"
    return e["status"] if e["status"] != "IN_PROGRESS" else {7: "PLANNING", 8: "DEVELOPMENT", 9: "TESTING", 10: "RELEASE_PREPARATION", 11: "HANDOVER"}[e["stage"]]


def project_init(args) -> None:
    load_engagement(args.slug)
    target = core.ROOT / "projects" / "active" / args.slug
    if (target / ".git").exists():
        raise Problem(f"projects/active/{args.slug} is already a repository")
    shutil.copytree(core.ROOT / "templates" / "project-starter", target, dirs_exist_ok=True)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=target, check=True)
    print(f"projects/active/{args.slug} is ready")


def trace_problems(slug: str) -> list[str]:
    """Every requirement in the SRS needs an implementation and a test in the traceability table."""
    srs = core.ROOT / "business" / "clients" / slug / "srs.md"
    table = core.ROOT / "projects" / "active" / slug / "docs" / "traceability.md"
    if not srs.exists() or not table.exists():
        return ["srs.md and traceability.md are both needed"]
    rows = [r for r in table.read_text(encoding="utf-8").splitlines() if r.lstrip().startswith("|")]
    wanted = dict.fromkeys(re.findall(r"\b(?:FR|NFR)-\d+\b", srs.read_text(encoding="utf-8")))
    problems = [] if wanted else ["srs.md has no FR- or NFR- requirement ids"]
    for ident in wanted:
        cells = next(([c.strip() for c in r.strip().strip("|").split("|")] for r in rows if re.search(rf"\b{ident}\b", r)), None)
        if not cells or len(cells) < 4 or not cells[2] or not re.search(r"\bTC-\d+", cells[3]):
            problems.append(f"{ident} is not traced to an implementation and a TC- test")
    return problems


def gate_problems(engagement: dict) -> list[str]:
    slug, stage = engagement["slug"], next(s for s in stages() if s["stage"] == engagement["stage"])
    problems = []
    for item in stage["outputs"]:
        relative = item.format(slug=slug)
        path = core.ROOT / relative
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            problems.append(f"missing output: {relative}")
        elif PLACEHOLDER.search(path.read_text(encoding="utf-8")):
            problems.append(f"unfilled template fields in {relative}")
    for need in stage["approvals"]:
        artifact = need["artifact"].format(slug=slug)
        # A used approval still proves the owner agreed, as long as the content is unchanged.
        match = [r for r in core.ledger_state().values() if r["type"] == need["type"] and r.get("ref") == slug
                 and r.get("artifact") == artifact and r["status"] in {"approved", "used"}]
        if not match:
            problems.append(f"needs owner approval: {need['type']} for {artifact}")
        elif not any((core.ROOT / artifact).is_file() and core.file_hash(artifact) == r["sha256"] for r in match):
            problems.append(f"{artifact} changed after approval; request a new one")
    if stage["key"] in {"development", "quality-assurance"}:
        problems += trace_problems(slug) if stage["key"] == "quality-assurance" else []
        repo = core.ROOT / "projects" / "active" / slug
        if not (repo / ".git").exists():
            problems.append(f"projects/active/{slug} is not its own git repository")
    return problems


def engagement_check(args) -> None:
    data = load_engagement(args.slug)
    if data["status"] == "COMPLETED":
        print(f"{args.slug} is complete")
        return
    stage = next(s for s in stages() if s["stage"] == data["stage"])
    print(f"{args.slug}: stage {stage['stage']} {stage['title']}, {data['status']}, owner {stage['owner']}")
    problems = gate_problems(data)
    for p in problems:
        print(f"- {p}")
    print("Ready to advance" if not problems else f"{len(problems)} item(s) left")


def engagement_advance(args) -> None:
    with core.lock():
        data = load_engagement(args.slug)
        if data["status"] != "IN_PROGRESS":
            raise Problem(f"{args.slug} is {data['status']}")
        problems = gate_problems(data)
        if problems:
            raise Problem("Cannot advance:\n- " + "\n- ".join(problems))
        log_event(data, "completed stage")
        if data["stage"] == LAST_STAGE:
            data["status"] = "COMPLETED"
        else:
            data["stage"] += 1
        if data["status"] == "COMPLETED":
            move_project(args.slug, "active", "completed")
        core.write_json(engagement_path(args.slug), data)
    print(f"{args.slug} is complete" if data["status"] == "COMPLETED" else f"{args.slug} moved to stage {data['stage']}")


def engagement_change(args) -> None:
    with core.lock():
        data = load_engagement(args.slug)
        if args.action == "close":
            data["outcome"], place = args.outcome, "completed" if data["status"] == "COMPLETED" else "active"
            move_project(args.slug, place, "archived")
        if args.action == "reopen":
            for place in ("completed", "archived"):
                move_project(args.slug, place, "active")
            data.pop("outcome", None)
            if not 3 <= args.stage <= data["stage"]:
                raise Problem("Reopen an earlier stage, or the current one, from 3 upward")
            data["stage"] = args.stage
        data["status"] = {"hold": "BLOCKED", "close": "COMPLETED"}.get(args.action, "IN_PROGRESS")
        log_event(data, f"{args.action}: {args.note}")
        core.write_json(engagement_path(args.slug), data)
    print(f"{args.slug}: stage {data['stage']}, {data['status']}")


# ---------- approvals ----------

def approval_request(args) -> None:
    """Creates a request with status READY_FOR_REVIEW and keeps a copy of the exact file version."""
    artifact = digest = None
    if args.artifact:
        artifact = core.inside_root(args.artifact).relative_to(core.ROOT).as_posix()
        digest = core.file_hash(artifact)
        if PLACEHOLDER.search((core.ROOT / artifact).read_text(encoding="utf-8")):
            raise Problem(f"{artifact} still has unfilled template fields")
    if args.type in core.ACTION_TYPES and not (args.target and artifact):
        raise Problem(f"{args.type} needs --target and --artifact")
    with core.lock():
        numbers = [int(p.stem[4:]) for p in core.APPROVALS.glob("APR-*.json")]
        ident = f"APR-{max(numbers, default=0) + 1:04d}"
        core.write_json(core.APPROVALS / f"{ident}.json", {
            "id": ident, "type": args.type, "ref": args.ref, "target": args.target, "artifact": artifact,
            "sha256": digest, "summary": args.summary, "status": "READY_FOR_REVIEW", "requested_at": core.stamp()})
        if artifact:
            copy = core.APPROVALS / "snapshots" / f"{ident}-{Path(artifact).name}"
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes((core.ROOT / artifact).read_bytes())
    print(f"{ident} created: {core.APPROVAL_TYPES[args.type]}")
    print(f"Show the owner {artifact or 'the details'} and ask them to type: APPROVE {ident}")


def approval_record(args) -> None:
    """For cloud sessions without hooks. It moves work between stages but never unlocks sending or deploying."""
    if not re.fullmatch(r"cmsg_\w+", args.message_id):
        raise Problem("--message-id must be the id of the owner's own message")
    ident = args.id.upper()
    with core.lock():
        request = core.read_json(core.APPROVALS / f"{ident}.json", None)
        if not request:
            raise Problem(f"{ident} does not exist")
        previous = core.ledger_state().get(ident, {}).get("status")
        if previous and not (args.decision == "revoked" and previous == "approved"):
            raise Problem(f"{ident} was already {previous}")
        if args.decision == "approved" and request.get("artifact") and core.file_hash(request["artifact"]) != request["sha256"]:
            raise Problem(f"{request['artifact']} changed after {ident} was requested; make a new request")
        core.append_jsonl(core.LEDGER, {"event": args.decision, "at": core.stamp(), "source": "project-chat", "message_id": args.message_id,
                                        **{k: request.get(k) for k in ("id", "type", "ref", "target", "artifact", "sha256", "summary")}})
    core.audit("owner_" + args.decision, id=ident, type=request["type"], message_id=args.message_id)
    print(f"{ident} {args.decision}, from message {args.message_id}")


def approval_list(args) -> None:
    pending = core.pending_requests()
    for r in pending:
        print(f"READY_FOR_REVIEW {r['id']} {r['type']} | {r.get('target') or r.get('ref') or '-'} | {r.get('artifact') or '-'} | {r['summary']}")
    if not args.pending:
        for r in core.ledger_state().values():
            live, why = core.is_live(r)
            print(f"{r['status'].upper():<9} {r['id']} {r['type']} | {r.get('target') or r.get('ref') or '-'}"
                  + ("" if live or r["status"] != "approved" else f" | no longer valid: {why}"))
    if args.pending and not pending:
        print("Nothing is waiting for approval")


# ---------- contact history, register, money ----------

def contact_log(args) -> None:
    """Append an event, then rebuild the readable log from all events."""
    load_engagement(args.slug)
    folder = core.ROOT / "business" / "outreach" / args.slug
    with core.lock():
        core.append_jsonl(folder / "events.jsonl", {"at": core.stamp(), "date": args.date, "event": args.event, "channel": args.channel,
                                                    "person": args.person, "file": args.file, "intent": args.intent, "note": args.note})
        events = [json.loads(line) for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        rows = ["| " + " | ".join(str(e[k] or "-").replace("|", "/").replace("\n", " ") for k in ("date", "event", "channel", "person", "intent", "file", "note")) + " |"
                for e in events]
        (folder / "communication-log.md").write_text(
            f"# Communication log: {args.slug}\n\nBuilt by scripts/agency.py from events.jsonl.\n\n"
            "| Date | Event | Channel | Person | Intent | File | Note |\n| :- | :- | :- | :- | :- | :- | :- |\n" + "\n".join(rows) + "\n",
            encoding="utf-8", newline="\n")
    print(f"{args.slug}: {args.event} recorded for {args.date}")


def numbered(path: Path, prefix: str, entry: dict) -> str:
    with core.lock():
        entries = core.read_json(path, [])
        ident = f"{prefix}-{len(entries) + 1:04d}"  # entries are never removed
        entries.append({"id": ident, "created_at": core.stamp(), **entry})
        core.write_json(path, entries)
    return ident


def register_add(args) -> None:
    ident = numbered(REGISTER, "REG", {"kind": args.kind, "ref": args.ref, "text": args.text, "due": args.due, "severity": args.severity,
                                       "status": "OPEN", "history": []})
    print(f"{ident} {args.kind} added")


def register_close(args) -> None:
    with core.lock():
        entries = core.read_json(REGISTER, [])
        entry = next((r for r in entries if r["id"] == args.id.upper()), None)
        if not entry or entry["status"] == "CLOSED":
            raise Problem(f"{args.id} is not open")
        entry["status"] = "CLOSED"
        entry["history"].append({"at": core.stamp(), "event": "closed", "note": args.note})
        core.write_json(REGISTER, entries)
    print(f"{entry['id']} closed")


def register_list(args) -> None:
    for r in core.read_json(REGISTER, []):
        if (args.all or r["status"] == "OPEN") and args.ref in (None, r["ref"]):
            print(f"{r['id']} {r['status']} {r['kind']} | {r['ref'] or '-'} | due {r['due'] or '-'} | {r['text']}")


def finance_add(args) -> None:
    if args.amount <= 0:
        raise Problem("Amount must be above zero")
    ident = numbered(FINANCE, "FIN", {"kind": args.kind, "ref": args.ref, "amount": round(args.amount, 2), "currency": args.currency.upper(),
                                      "basis": "ESTIMATE" if args.kind.startswith("estimated") or args.kind == "proposed" else "ACTUAL",
                                      "date": args.date, "source": args.source})
    print(f"{ident} {args.kind} {args.amount:.2f} {args.currency.upper()} recorded")


def estimate(args) -> None:
    """Turn estimate.json into estimate-internal.md with checked arithmetic. Never invents a rate."""
    path = core.inside_root(args.file)
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    card = (core.read_json(core.ROOT / "config" / "agency.json", {}).get("rate_cards") or {}).get(data.get("market"))
    if not card:
        raise Problem("market must name a rate card in config/agency.json")
    if not card.get("hourly_rate") or not card.get("currency"):
        raise Problem(f"The owner has not set the {data['market']} rate and currency in config/agency.json")
    if not data.get("items"):
        raise Problem("The estimate has no items")
    lines, hours = [], 0.0
    for i in data["items"]:
        if not 0 <= i["low"] <= i["likely"] <= i["high"]:
            raise Problem(f"{i['name']}: hours must rise from low to likely to high")
        expected = (i["low"] + 4 * i["likely"] + i["high"]) / 6
        hours += expected
        lines.append(f"| {i['id']} | {i['name']} | {i['low']} | {i['likely']} | {i['high']} | {expected:.1f} |")
    percent = data["risk_allowance_percent"]
    billed = hours * (1 + percent / 100)
    labour = billed * card["hourly_rate"]
    costs = data.get("other_costs", [])
    for c in costs:
        if c.get("basis") not in {"verified", "estimated"} or (c["basis"] == "verified" and not str(c.get("source", "")).startswith("http")):
            raise Problem(f"{c['name']}: basis must be estimated, or verified with a price page as source")
    money = f"{card['currency']} "
    out = [f"# Internal estimate: {path.parent.name}", "", "INTERNAL. Never send this to the client. Built by scripts/agency.py from estimate.json.", "",
           "| Id | Item | Low h | Likely h | High h | Expected h |", "| :- | :- | -: | -: | -: | -: |", *lines, "",
           f"Expected hours: {hours:.1f}", f"Risk allowance: {percent}%. {data['risk_reason']}", f"Hours with allowance: {billed:.1f}",
           f"Rate: {money}{card['hourly_rate']} per hour ({data['market']} rate card)", f"Development price: {money}{labour:,.2f}", "",
           "| Other cost | Amount | Period | Basis | Source |", "| :- | -: | :- | :- | :- |",
           *([f"| {c['name']} | {money}{c['amount']:,.2f} | {c['period']} | {c['basis'].upper()} | {c.get('source') or '-'} |" for c in costs] or ["| None | | | | |"]), ""]
    if card.get("minimum_project_price") and labour < card["minimum_project_price"]:
        out.append(f"WARNING: below the minimum project price of {money}{card['minimum_project_price']:,.2f}.")
    (path.parent / "estimate-internal.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(x for x in out if x.startswith(("Expected", "Risk", "Hours", "Rate", "Development", "WARNING"))))


def status(args) -> None:
    leads = core.read_json(LEADS, [])
    counts: dict = {}
    for lead in leads:
        counts[lead["status"]] = counts.get(lead["status"], 0) + 1
    print("Leads: " + (", ".join(f"{n} {s}" for s, n in sorted(counts.items())) or "none"))
    titles = {s["stage"]: s for s in stages()}
    for path in sorted((core.ROOT / "business" / "clients").glob("*/engagement.json")):
        e = core.read_json(path, {})
        s = titles[e["stage"]]
        print(f"Engagement {e['slug']}: stage {e['stage']} {s['title']}, {e['status']}, agent {s['owner']}, "
              f"client {client_status(e)}, project {project_status(e)}")
    print(f"Approvals waiting: {len(core.pending_requests())}")
    late = [r for r in core.read_json(REGISTER, []) if r["status"] == "OPEN" and r["due"] and r["due"] <= core.now().date().isoformat()]
    for r in late:
        print(f"DUE {r['due']} {r['id']} {r['kind']} {r['ref'] or '-'}: {r['text']}")


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top = p.add_subparsers(required=True, metavar="command")
    top.add_parser("status").set_defaults(run=status)

    lead = top.add_parser("lead").add_subparsers(required=True)
    x = lead.add_parser("import"); x.add_argument("file"); x.set_defaults(run=lead_import)
    x = lead.add_parser("score"); x.add_argument("id"); x.add_argument("file"); x.set_defaults(run=lead_score)
    x = lead.add_parser("list"); x.add_argument("--status"); x.set_defaults(run=lead_list)

    dnc = top.add_parser("dnc").add_subparsers(required=True)
    x = dnc.add_parser("add"); x.add_argument("contact"); x.add_argument("--reason", required=True); x.set_defaults(run=dnc_add)

    eng = top.add_parser("engagement").add_subparsers(required=True)
    x = eng.add_parser("start"); x.add_argument("lead"); x.add_argument("--slug", required=True); x.set_defaults(run=engagement_start)
    x = eng.add_parser("check"); x.add_argument("slug"); x.set_defaults(run=engagement_check)
    x = eng.add_parser("advance"); x.add_argument("slug"); x.set_defaults(run=engagement_advance)
    for action in ("hold", "resume", "reopen", "close"):
        x = eng.add_parser(action); x.add_argument("slug"); x.add_argument("--note", required=True)
        if action == "reopen":
            x.add_argument("--stage", type=int, required=True)
        if action == "close":
            x.add_argument("--outcome", required=True, choices=["lost", "ended", "archived"])
        x.set_defaults(run=engagement_change, action=action)

    prj = top.add_parser("project").add_subparsers(required=True)
    x = prj.add_parser("init"); x.add_argument("slug"); x.set_defaults(run=project_init)

    today = date.today().isoformat()
    day = lambda text: date.fromisoformat(text).isoformat()
    con = top.add_parser("contact").add_subparsers(required=True)
    x = con.add_parser("log"); x.add_argument("slug")
    x.add_argument("--event", required=True, choices=["drafted", "sent", "reply", "meeting", "proposal_submitted", "client_accepted", "client_declined"])
    x.add_argument("--note", required=True); x.add_argument("--date", type=day, default=today)
    x.add_argument("--intent", choices=["interested", "question", "objection", "price", "not_now", "decline", "opt_out", "other"])
    for name in ("--channel", "--person", "--file"):
        x.add_argument(name)
    x.set_defaults(run=contact_log)

    reg = top.add_parser("register").add_subparsers(required=True)
    x = reg.add_parser("add"); x.add_argument("--kind", required=True, choices=["task", "deadline", "milestone", "risk", "issue", "defect", "rework", "change_request", "maintenance"])
    x.add_argument("--text", required=True); x.add_argument("--ref"); x.add_argument("--due", type=day)
    x.add_argument("--severity", choices=["critical", "high", "normal", "low"]); x.set_defaults(run=register_add)
    x = reg.add_parser("close"); x.add_argument("id"); x.add_argument("--note", required=True); x.set_defaults(run=register_close)
    x = reg.add_parser("list"); x.add_argument("--ref"); x.add_argument("--all", action="store_true"); x.set_defaults(run=register_list)

    fin = top.add_parser("finance").add_subparsers(required=True)
    x = fin.add_parser("add"); x.add_argument("--kind", required=True, choices=["proposed", "approved", "revenue", "cost", "third_party", "recurring_revenue", "estimated_cost"])
    x.add_argument("--amount", type=float, required=True); x.add_argument("--currency", required=True); x.add_argument("--ref", required=True)
    x.add_argument("--source", required=True); x.add_argument("--date", type=day, default=today); x.set_defaults(run=finance_add)
    x = top.add_parser("estimate"); x.add_argument("file"); x.set_defaults(run=estimate)

    apr = top.add_parser("approval").add_subparsers(required=True)
    x = apr.add_parser("request")
    x.add_argument("--type", required=True, choices=sorted(core.APPROVAL_TYPES))
    x.add_argument("--summary", required=True)
    for name in ("--target", "--artifact", "--ref"):
        x.add_argument(name)
    x.set_defaults(run=approval_request)
    x = apr.add_parser("record", help="cloud runs only; see docs/daily-run.md")
    x.add_argument("id"); x.add_argument("--decision", required=True, choices=["approved", "rejected", "revoked"])
    x.add_argument("--message-id", required=True); x.set_defaults(run=approval_record)
    x = apr.add_parser("list"); x.add_argument("--pending", action="store_true"); x.set_defaults(run=approval_list)
    return p


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args()
    try:
        args.run(args)
        return 0
    except (Problem, ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
