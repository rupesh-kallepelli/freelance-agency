"""Checks that the agency's files are complete and agree with each other.

    python scripts/validate.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude" / "hooks"))
import agency_core  # noqa: E402
import guard  # noqa: E402

AGENTS = """agency-manager business-researcher lead-qualifier outreach-specialist business-analyst proposal-specialist
ui-ux-designer solution-architect frontend-developer backend-developer qa-engineer devops-engineer client-success""".split()
SKILLS = """discover-clients research-business qualify-leads prepare-outreach client-discovery write-brd-srs prepare-proposal
design-application plan-architecture develop-application review-code test-application prepare-deployment maintain-application
client-handover""".split()
SECTIONS = ["Purpose", "When to use", "Required inputs", "Steps", "Expected outputs", "Quality checks", "Escalate when"]
FOLDERS = """business/leads business/clients business/outreach business/proposals business/approvals projects templates reports logs""".split()
TEMPLATES = """lead-record.json client-profile.md outreach-draft.md discovery-questionnaire.md brd.md srs.md architecture.md proposal.md
project-plan.md test-report.md deployment-checklist.md handover.md maintenance-report.md""".split()

errors: list[str] = []


def check(ok, message: str) -> None:
    if not ok:
        errors.append(message)


def front_matter(path: Path) -> tuple[dict, str]:
    match = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text(encoding="utf-8"), re.S)
    if not match:
        errors.append(f"{path.relative_to(ROOT)}: no front matter")
        return {}, ""
    fields = dict(line.split(": ", 1) for line in match[1].splitlines() if ": " in line)
    for key, value in fields.items():
        check(value.startswith(("[", '"')) or ": " not in value, f"{path.relative_to(ROOT)}: {key} needs quotes around ': '")
    return fields, match[2]


def items(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def main() -> int:
    agent_files = {p.stem: p for p in (ROOT / ".claude/agents").glob("*.md")}
    skill_files = {p.parent.name: p for p in (ROOT / ".claude/skills").glob("*/SKILL.md")}
    check(set(agent_files) == set(AGENTS), f"agents differ from the plan: {set(agent_files) ^ set(AGENTS)}")
    check(set(skill_files) == set(SKILLS), f"skills differ from the plan: {set(skill_files) ^ set(SKILLS)}")

    used_skills = set()
    for name, path in agent_files.items():
        fields, body = front_matter(path)
        check(fields.get("name") == name, f"agent {name}: name does not match its file")
        check(len(fields.get("description", "")) > 40, f"agent {name}: description too short")
        check(len(body) > 300, f"agent {name}: instructions too short")
        tools, skills = items(fields.get("tools", "")), items(fields.get("skills", ""))
        used_skills |= set(skills)
        check(set(skills) <= set(SKILLS), f"agent {name}: unknown skill")
        if name != "agency-manager":
            check(tools, f"agent {name}: needs a tool list, or it inherits every connector")
            check("Agent" not in tools and not any(t.startswith("mcp__") for t in tools), f"agent {name}: may not delegate or use connectors")
            check(name in guard.WRITE_SCOPE, f"agent {name}: no write scope in guard.py")
    check(not {"Bash", "PowerShell"} & set(items(front_matter(agent_files["business-researcher"])[0]["tools"])), "the researcher must not have a shell")
    check(used_skills == set(SKILLS), f"skills no agent uses: {set(SKILLS) - used_skills}")

    for name, path in skill_files.items():
        fields, body = front_matter(path)
        check(fields.get("name") == name, f"skill {name}: name does not match its folder")
        headings = re.findall(r"^## (.+)$", body, re.M)
        check(headings == SECTIONS, f"skill {name}: sections are {headings}")

    stages = json.loads((ROOT / "config/workflow.json").read_text(encoding="utf-8"))["stages"]
    check([s["stage"] for s in stages] == list(range(1, 13)), "workflow must have stages 1 to 12")
    guide = (ROOT / "docs/workflow.md").read_text(encoding="utf-8")
    for s in stages:
        check(all(s.get(k) is not None for k in ("title", "owner", "inputs", "outputs", "approvals")), f"stage {s['stage']}: incomplete")
        check({s["owner"], *s["support"]} <= set(AGENTS), f"stage {s['stage']}: unknown agent")
        check(set(s["skills"]) <= set(SKILLS), f"stage {s['stage']}: unknown skill")
        row = next((line for line in guide.splitlines() if line.startswith(f"| {s['stage']} |")), "")
        check(s["title"] in row and s["owner"] in row, f"docs/workflow.md disagrees with stage {s['stage']}")
        for a in s["approvals"]:
            check(a["type"] in agency_core.APPROVAL_TYPES and a["type"] in row, f"stage {s['stage']}: approval {a['type']} is unknown or undocumented")

    for folder in FOLDERS:
        check((ROOT / folder).is_dir(), f"missing folder {folder}")
    for name in TEMPLATES:
        check((ROOT / "templates" / name).is_file(), f"missing template {name}")

    settings = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))
    check(settings.get("agent") == "agency-manager", "settings.json does not start the agency-manager")
    pre = settings["hooks"]["PreToolUse"][0]
    check(pre["hooks"][0].get("onFailure") == "block", "the guard must block when it fails")
    for tool in ("Bash", "PowerShell", "Edit", "Write", "mcp__mail__send"):
        check(re.search(pre["matcher"], tool), f"the guard does not cover {tool}")
    for event in settings["hooks"].values():
        for hook in event[0]["hooks"]:
            check((ROOT / hook["args"][0].replace("${CLAUDE_PROJECT_DIR}/", "")).is_file(), f"missing hook {hook['args'][0]}")

    # Every repository path, template and approval type named in the instructions must exist.
    docs = [ROOT / "CLAUDE.md", ROOT / "README.md", *agent_files.values(), *skill_files.values(), *(ROOT / "docs").glob("*.md")]
    for path in docs:
        text = path.read_text(encoding="utf-8")
        for ref in re.findall(r"`((?:templates|config|scripts|docs|tests|examples)/[\w./-]+\.\w+)`", text):
            if ref.startswith("docs/") and path.parent.parent.name == "skills" or ref == "config/agency.json":
                continue  # in a skill, docs/ means the client project's own docs folder
            if ref in {"docs/architecture.md", "docs/design.md", "docs/project-plan.md", "docs/traceability.md", "docs/test-evidence.txt"}:
                continue
            check((ROOT / ref).exists(), f"{path.relative_to(ROOT)} mentions missing {ref}")
        for kind in re.findall(r"--type (\w+)", text):
            check(kind in agency_core.APPROVAL_TYPES, f"{path.relative_to(ROOT)} uses unknown approval type {kind}")

    for path in (ROOT / "examples").rglob("*.md"):
        check("FICTIONAL" in path.read_text(encoding="utf-8").upper(), f"{path.relative_to(ROOT)} is not marked fictional")

    for e in errors:
        print("PROBLEM:", e)
    print(f"{len(agent_files)} agents, {len(skill_files)} skills, {len(stages)} stages, {len(list((ROOT / 'templates').iterdir()))} templates: "
          + ("all checks passed" if not errors else f"{len(errors)} problem(s)"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
