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

This script never sends, deploys, buys or approves anything.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude" / "hooks"))
import agency_core as core  # noqa: E402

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
    errors = [f"missing {k}" for k in ("business_name", "location", "opportunity") if not lead.get(k)]
    if not lead.get("website") and not lead.get("no_website_evidence"):
        errors.append("needs a website, or no_website_evidence saying how its absence was checked")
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
            leads.append({**lead, "id": ident, "status": "new", "score": None, "created_at": core.stamp()})
            added += 1
            print(f"ADDED {ident} {label}")
        core.write_json(LEADS, leads)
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
    status = "qualified" if total >= rubric["qualified_at"] else "nurture" if total >= rubric["nurture_at"] else "rejected"
    with core.lock():
        leads = core.read_json(LEADS, [])
        lead = find_lead(leads, args.id)
        if status == "qualified" and not lead.get("contacts"):
            status = "nurture"
            print("No public contact channel is recorded, so this lead is held at nurture")
        lead.update(score=total, score_detail={k: scores[k] for k in rubric["weights"]}, status=status, scored_at=core.stamp())
        core.write_json(LEADS, leads)
    print(f"{lead['id']} {lead['business_name']}: {total}/100, {status}")


def lead_list(args) -> None:
    leads = core.read_json(LEADS, [])
    for lead in sorted(leads, key=lambda x: -(x["score"] or 0)):
        if not args.status or lead["status"] == args.status:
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
        if lead["status"] != "qualified":
            raise Problem(f"{lead['id']} is {lead['status']}; only a qualified lead becomes an engagement")
        path = engagement_path(args.slug)
        if path.exists():
            raise Problem(f"{args.slug} already exists")
        data = {"slug": args.slug, "lead": lead["id"], "client": lead["business_name"], "stage": 3, "status": "active", "history": []}
        log_event(data, "started")
        core.write_json(path, data)
        lead["status"] = "engaged"
        core.write_json(LEADS, leads)
    print(f"{args.slug} opened at stage 3 (Prepare outreach), owner outreach-specialist")


def trace_problems(slug: str) -> list[str]:
    """Every requirement in the SRS needs an implementation and a test in the traceability table."""
    srs = core.ROOT / "business" / "clients" / slug / "srs.md"
    table = core.ROOT / "projects" / slug / "docs" / "traceability.md"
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
        repo = core.ROOT / "projects" / slug
        if not (repo / ".git").exists():
            problems.append(f"projects/{slug} is not its own git repository")
    return problems


def engagement_check(args) -> None:
    data = load_engagement(args.slug)
    if data["status"] == "complete":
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
        if data["status"] != "active":
            raise Problem(f"{args.slug} is {data['status']}")
        problems = gate_problems(data)
        if problems:
            raise Problem("Cannot advance:\n- " + "\n- ".join(problems))
        log_event(data, "completed stage")
        if data["stage"] == 12:
            data["status"] = "complete"
        else:
            data["stage"] += 1
        core.write_json(engagement_path(args.slug), data)
    print(f"{args.slug} is complete" if data["status"] == "complete" else f"{args.slug} moved to stage {data['stage']}")


def engagement_change(args) -> None:
    with core.lock():
        data = load_engagement(args.slug)
        if args.action == "reopen":
            if not 3 <= args.stage <= data["stage"]:
                raise Problem("Reopen an earlier stage, or the current one, from 3 upward")
            data["stage"] = args.stage
        data["status"] = "on hold" if args.action == "hold" else "active"
        log_event(data, f"{args.action}: {args.note}")
        core.write_json(engagement_path(args.slug), data)
    print(f"{args.slug}: stage {data['stage']}, {data['status']}")


# ---------- approvals ----------

def approval_request(args) -> None:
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
            "sha256": digest, "summary": args.summary, "requested_at": core.stamp()})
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
        print(f"PENDING   {r['id']} {r['type']} | {r.get('target') or r.get('ref') or '-'} | {r.get('artifact') or '-'} | {r['summary']}")
    if not args.pending:
        for r in core.ledger_state().values():
            live, why = core.is_live(r)
            print(f"{r['status'].upper():<9} {r['id']} {r['type']} | {r.get('target') or r.get('ref') or '-'}"
                  + ("" if live or r["status"] != "approved" else f" | no longer valid: {why}"))
    if args.pending and not pending:
        print("Nothing is waiting for approval")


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
        print(f"Engagement {e['slug']}: stage {e['stage']} {s['title']}, {e['status']}, owner {s['owner']}")
    print(f"Approvals waiting: {len(core.pending_requests())}")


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
    for action in ("hold", "resume", "reopen"):
        x = eng.add_parser(action); x.add_argument("slug"); x.add_argument("--note", required=True)
        if action == "reopen":
            x.add_argument("--stage", type=int, required=True)
        x.set_defaults(run=engagement_change, action=action)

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
