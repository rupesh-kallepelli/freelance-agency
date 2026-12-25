"""PreToolUse guard: turns the owner approval policy into deny/ask decisions.

deny  the call is never allowed, or it needs a recorded owner approval that does not exist
ask   Claude Code shows the owner its own permission prompt for this exact call
(no output)  the normal permission rules apply

PostToolUse runs the same file to mark single-use approvals as used.
Any crash exits 2, which blocks the call.
"""
from __future__ import annotations

import re
import sys
from fnmatch import fnmatch
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agency_core as core  # noqa: E402

I = re.IGNORECASE
EMAIL = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", I)
START = r"(?:^|[;&|(\n`{\"']|\b(?:sudo|npx|pnpm|yarn|bunx|dlx|exec|cmd|/c|call|then|do)\s)\s*(?:--?\w+\s+)*"

DENY = [
    (r"ledger\.jsonl|owner_decision", "the approval ledger is written only by the owner's own typed decision"),
    (r"\b(?:approve|reject|revoke)\s+APR-\d", "only the owner can approve a request, by typing it in the chat"),
    (r"(?:^|[\s\"'=/\\])\.env(?!\.(?:example|sample|template))(?:\.\w+)?(?=$|[\s\"';|&)])|id_(?:rsa|ed25519)\b|\.pem\b|[/\\]credentials[/\\]",
     "this touches a credential file; the owner handles credentials directly"),
    (r"agency\.py[\"']?\s+approval\s+record", "the hooks are running, so the owner's typed decision is recorded for you"),
    (r"--dangerously-skip-permissions|bypassPermissions|--bare\b|disableAllHooks", "this would switch off the safety controls"),
    (r"\brm\s+(?:-\w+\s+)*[\"']?(?:/|~|\$HOME|[A-Z]:[\\/]?)[\"'/*\s]*(?:$|[;&|])", "this deletes a whole drive or home folder"),
]

# Needs a recorded approval AND the native prompt.
RECORDED = [
    ("deploy_production",
     START + r"(?:vercel\b[^\n;&|]*--prod|(?:netlify|firebase|wrangler|flyctl|fly|serverless|sls|cdk|eb|railway)\s[^\n;&|]*\b(?:deploy|publish|up)\b"
     r"|kubectl\s[^\n;&|]*\b(?:apply|create|delete|replace|patch|scale|set|rollout)\b|helm\s+(?:install|upgrade|uninstall|rollback)"
     r"|terraform\s[^\n;&|]*\b(?:apply|destroy)\b|pulumi\s+(?:up|destroy)|gcloud\s[^\n;&|]*\bdeploy\b"
     r"|az\s+webapp\s+(?:up|deploy\w*)|ansible-playbook|eas\s+(?:submit|update)|fastlane|git\s+push\s+heroku)"),
    ("deploy_production", r"\b(?:npm|pnpm|yarn|bun|make|just)\s+(?:run\s+)?[\w:-]*(?:deploy|release)[\w:-]*"),
    ("send_message", START + r"(?:sendmail|mailx|mutt|msmtp|swaks)\b|Send-MailMessage|\bsmtplib\b|smtps?://|"
     r"api\.(?:sendgrid|mailgun|postmarkapp|resend|twilio)\.com|hooks\.slack\.com|graph\.facebook\.com"),
]

ASK = [
    ("irreversible", START + r"git\s+(?:-C\s+\S+\s+)?(?:push|clean|filter-branch|reset\s+--hard|branch\s+-D|update-ref|reflog\s+expire)\b", "changes a remote or discards history"),
    ("irreversible", START + r"(?:npm|pnpm|yarn|bun|cargo|gem|twine|poetry)\s+(?:publish|upload|push|unpublish)\b|" + START + r"docker\s+(?:push|login)\b", "publishes a package or image"),
    ("irreversible", START + r"gh\s+(?!auth\s+status|\w+\s+(?:view|list|status|diff|checks)\b)\w+", "changes something on GitHub"),
    ("production_access", START + r"(?:vercel|netlify|firebase|wrangler|flyctl|fly|railway|heroku|supabase|kubectl|helm|terraform\s+(?:import|state)|pulumi)\b(?!\s+(?:--version|--help|dev\b))", "uses a hosting account"),
    ("paid_api", START + r"(?:aws|gcloud|az|doctl|oci|linode-cli)\s+(?!--version|--help|help\b)", "uses a cloud account and can cost money"),
    ("production_access", START + r"(?:ssh|scp|sftp|ftp|rsync\s[^\n;&|]*:)\s*\S*", "connects to another machine"),
    ("production_access", START + r"(?:psql|mysql|mongosh|redis-cli|sqlcmd)\b(?=[^\n;&|]*(?:://|\s-h|\s--host|\s-S))(?![^\n;&|]*(?:localhost|127\.0\.0\.1))", "connects to a remote database"),
    ("paid_api", r"api\.(?:openai|anthropic|stripe|cohere)\.com|generativelanguage\.googleapis\.com", "calls a paid API"),
    ("irreversible", START + r"claude\s+(?!--version|doctor)", "starts another Claude session"),
]

HTTP_WRITE = re.compile(
    r"\bcurl\b[^\n;&|]*\s(?:-d|-F|-T|--data[\w-]*|--form[\w-]*|--json|--upload-file|-X\s*[\"']?(?:POST|PUT|PATCH|DELETE)|--request[\s=]+[\"']?(?:POST|PUT|PATCH|DELETE))"
    r"|\bwget\b[^\n;&|]*--(?:post|method|body)"
    r"|\b(?:Invoke-RestMethod|Invoke-WebRequest|irm|iwr)\b[^\n;|]*-Method\s+[\"']?(?!Get|Head)\w+"
    r"|\brequests\.(?:post|put|patch|delete)\(", I)
LOCAL_URL = re.compile(r"https?://(?:localhost|127\.0\.0\.1|\[::1\])(?=[:/\s\"']|$)", I)
ANY_URL = re.compile(r"https?://[^\s\"')]+", I)

DELETE = re.compile(START + r"(?:rm|rmdir|rd|del|erase|unlink|shred|Remove-Item|ri|Clear-Content)\s+([^\n;&|]*)|\bfind\b[^\n;&|]*\s-delete\b", I)
BUILD_DIR = re.compile(r"^(?:[\w.-]+[/\\])*(?:node_modules|dist|build|coverage|\.next|\.pytest_cache|__pycache__|\.venv|target|out)[/\\]?$", I)
SAFETY_FILES = re.compile(r"\.claude[/\\](?:hooks|settings)|\.claude[/\\]?(?=\s|$)|business[/\\]approvals", I)
WRITES = re.compile(r">|\b(?:rm|mv|cp|tee|sed\s+-i|del|move|copy|ren|Remove-Item|Set-Content|Add-Content|Out-File|Move-Item|Copy-Item|Rename-Item|New-Item)\b|\bopen\(|write_text|git\s+(?:checkout|restore|stash)", I)

MCP_READ = re.compile(r"^(?:get|list|search|read|find|query|fetch|describe|lookup|view|resolve|screenshot|snapshot|navigate|tabs_context\w*|wait)(?:_|-|$|[A-Z])|_(?:screenshot|snapshot|navigate|navigate_back|console_messages|network_requests|wait_for)$")
MCP_SEND = re.compile(r"send|reply|forward|post_?message|create_?message|schedule_?message|publish|tweet|notify|comment|invite|respond", I)
MCP_DEPLOY = re.compile(r"deploy|promote|rollback", I)

# Role boundaries for Edit/Write. Agents not listed may write anywhere the rules allow.
OTHER_HELPERS = ["projects/active/*"]  # helpers that are not agency agents, such as those an engineer starts
WRITE_SCOPE = {
    "market-researcher": ["business/leads/research/*"],
    "lead-sales-agent": ["business/leads/*", "business/outreach/*", "reports/sales/*"],
    "client-business-analyst": ["business/clients/*", "projects/active/*/docs/*"],
    "proposal-commercial-manager": ["business/proposals/*", "business/commercial/*"],
    "solution-architect": ["projects/active/*/docs/*", "projects/active/*/design/*", "business/proposals/*"],
    "software-engineering-agent": ["projects/active/*"],
    "quality-devops-client-success": ["projects/active/*/docs/*", "projects/active/*test*", "projects/active/*spec*", "projects/active/*e2e*",
                                      "projects/active/*/deploy/*", "projects/active/*/.github/*", "projects/active/*dockerfile*",
                                      "projects/active/*compose*", "business/clients/*", "reports/*"],
}


class Decision(Exception):
    def __init__(self, action: str, category: str, reason: str):
        super().__init__(reason)
        self.action, self.category, self.reason = action, category, reason


def deny(category: str, reason: str):
    raise Decision("deny", category, reason)


def ask(category: str, reason: str):
    raise Decision("ask", category, reason)


def how_to_request(kind: str) -> str:
    return (f"Create a request with: python scripts/agency.py approval request --type {kind} --target <recipient or "
            "host> --artifact <file> --summary <text>. Then show the owner the file and ask them to type APPROVE and its id.")


def strings(value, key: str = ""):
    if isinstance(value, str):
        yield key, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(v, str(k))
    elif isinstance(value, list):
        for v in value:
            yield from strings(v, key)


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def draft_parts(relative: str) -> tuple[str, str]:
    text = core.inside_root(relative).read_text(encoding="utf-8")
    body = re.search(r"<!-- message:start -->(.*?)<!-- message:end -->", text, re.S)
    subject = re.search(r"^Subject:\s*(.+)$", text, re.M)
    return squash(body.group(1)) if body else "", squash(subject.group(1)) if subject else ""


def matching_send(tool_input: dict) -> dict:
    """Find the approval whose recipient, subject and body equal this call, or deny it."""
    values = list(strings(tool_input))
    text_values = {squash(v) for _, v in values}
    recipients = {m.lower() for k, v in values
                  if not re.search(r"body|text|message|content|html|subject|from|sender", k, I) for m in EMAIL.findall(v)}
    blocked = {str(e.get("contact", "")).lower() for e in core.read_json(core.DNC, [])}
    for person in recipients:
        if person in blocked or person.split("@")[-1] in blocked:
            deny("send_message", f"{person} is on the do-not-contact list.")
    for record in core.live_approvals("send_message"):
        target = record["target"].lower()
        if recipients != {target} and not (not recipients and target in {t.lower() for t in text_values}):
            continue
        body, subject = draft_parts(record["artifact"]) if record.get("artifact") else ("", "")
        subjects = [squash(v) for k, v in values if k.lower() in {"subject", "title"}]
        if body and body in text_values and all(s == subject for s in subjects):
            return record
    deny("send_message", "No live owner approval matches this exact recipient, subject and message. " + how_to_request("send_message"))


def matching_deploy(text: str) -> dict:
    for record in core.live_approvals("deploy_production"):
        if record["target"].lower() in text.lower():
            return record
    deny("deploy_production", "No live owner approval names this deployment target. The target must appear in the "
         "command, for example the project or host name. " + how_to_request("deploy_production"))


def check_shell(command: str, agent: str) -> None:
    for pattern, reason in DENY:
        if re.search(pattern, command, I):
            deny("safety", f"Blocked: {reason}.")
    if SAFETY_FILES.search(command) and WRITES.search(command):
        deny("safety", "Blocked: safety files cannot be changed from the shell. Use Edit so the owner sees the change.")
    if agent and agent != core.MANAGER and re.search(r"agency\.py[\"']?\s+engagement\s+(?:start|advance|reopen|hold|resume)", command, I):
        deny("role", "Only the agency-manager moves an engagement between stages. Report your result to it.")
    for kind, pattern in RECORDED:
        if re.search(pattern, command, I):
            if kind == "send_message":
                deny(kind, "Messages are not sent from the shell, because their content cannot be checked against an "
                     "approval. Use a configured email tool, or give the owner the approved draft to send.")
            record = matching_deploy(command)
            ask(kind, f"{record['id']} approves deploying {record['target']}. Confirm this exact command.")
    for kind, pattern, reason in ASK:
        if re.search(pattern, command, I):
            ask(kind, f"This {reason}. Owner approval needed: {core.APPROVAL_TYPES[kind]}.")
    if HTTP_WRITE.search(command):
        urls = ANY_URL.findall(command)
        if not urls or any(not LOCAL_URL.match(u) for u in urls):
            ask("send_message", "This sends data to an outside server. Owner approval needed.")
    for match in DELETE.finditer(command):
        targets = [t.strip("\"'") for t in (match.group(1) or "").split() if not re.match(r"^[-/][\w-]{1,12}$", t)]
        if not targets or not all(BUILD_DIR.match(t) and ".." not in t for t in targets):
            ask("delete_data", "This deletes files. Owner approval needed.")


def check_edit(raw: str, agent: str) -> None:
    path = Path(raw)
    path = (path if path.is_absolute() else core.ROOT / path).resolve()
    try:
        rel = path.relative_to(core.ROOT).as_posix()
    except ValueError:
        return  # outside the agency folder: Claude Code's own prompt applies
    low = rel.lower()
    if low.startswith("business/approvals/") or low.startswith("logs/approvals/"):
        deny("safety", "Approval and audit records are written only by the agency scripts and hooks.")
    if low == "business/leads/leads.json" or low == "business/register.json" or low == "business/commercial/finance.json" \
            or low.endswith(("/engagement.json", "/events.jsonl", "/communication-log.md", "history.jsonl")):
        deny("safety", "This record is maintained by scripts/agency.py. Use its commands.")
    if low.startswith((".claude/", "config/")) or low in {"claude.md", ".mcp.json"}:
        if agent and agent != core.MANAGER:
            deny("role", "Only the owner and the agency-manager change the agency's own configuration.")
        ask("safety", f"This changes how the agency itself works ({rel}).")
    scope = WRITE_SCOPE.get(agent, OTHER_HELPERS) if agent and agent != core.MANAGER else None
    if scope and not any(fnmatch(low, pattern) for pattern in scope):
        deny("role", f"{agent} does not own {rel}. It may write to: {', '.join(scope)}. Ask the agency-manager to assign this.")
    if low.startswith("business/") and path.is_file():
        # Business documents are not in git, so keep the version that is about to be replaced.
        copy = core.ROOT / "business" / ".history" / f"{rel[9:]}.{core.now():%Y%m%dT%H%M%S%f}"
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(path.read_bytes())


def check_mcp(tool: str, tool_input: dict, agent: str) -> None:
    name = tool.split("__")[-1]
    if agent and agent != core.MANAGER and not MCP_READ.search(name):
        deny("role", "Only the agency-manager uses connected tools that can change something. Report what is needed to it.")
    if MCP_SEND.search(name) and not MCP_READ.search(name):
        record = matching_send(tool_input)
        ask("send_message", f"{record['id']} approves this message to {record['target']}. Confirm sending it now.")
    if MCP_DEPLOY.search(name) and not MCP_READ.search(name):
        record = matching_deploy(" ".join(v for _, v in strings(tool_input)))
        ask("deploy_production", f"{record['id']} approves deploying {record['target']}. Confirm it now.")
    if not MCP_READ.search(name):
        ask("external_tool", f"{tool} can act outside this folder. Owner approval needed for this call.")


def check(data: dict) -> None:
    tool, tool_input, agent = data["tool_name"], data.get("tool_input") or {}, data.get("agent_type") or ""
    if tool in {"Bash", "PowerShell", "Monitor"}:
        check_shell(tool_input.get("command") or "", agent)
    elif tool in {"Edit", "Write", "NotebookEdit"}:
        check_edit(tool_input.get("file_path") or tool_input.get("notebook_path") or "", agent)
    elif tool.startswith("mcp__"):
        check_mcp(tool, tool_input, agent)
    elif tool == "Artifact":
        ask("share_confidential", "This publishes a page outside this folder. Owner approval needed.")
    elif tool == "WebFetch":
        url = tool_input.get("url") or ""
        if len(urlsplit(url).query) > 200:
            ask("share_confidential", "This web address carries a long query, which could leak data. Check it first.")
    elif any(re.search(r"\b(?:approve|revoke|reject)\s+APR-\d", v, I) for _, v in strings(tool_input)):
        deny("safety", "Agents cannot write or schedule an owner decision.")


def mark_used(data: dict) -> None:
    """After a successful send or deployment, use up its approval."""
    tool, tool_input = data["tool_name"], data.get("tool_input") or {}
    record = None
    try:
        if tool.startswith("mcp__"):
            name = tool.split("__")[-1]
            if MCP_READ.search(name):
                return
            if MCP_SEND.search(name):
                record = matching_send(tool_input)
            elif MCP_DEPLOY.search(name):
                record = matching_deploy(" ".join(v for _, v in strings(tool_input)))
        else:
            command = tool_input.get("command") or ""
            if any(k == "deploy_production" and re.search(p, command, I) for k, p in RECORDED):
                record = matching_deploy(command)
    except Decision:
        return
    if record:
        with core.lock():
            core.append_jsonl(core.LEDGER, {"event": "used", "id": record["id"], "at": core.stamp()})
        core.audit("approval_used", id=record["id"], tool=tool)


def main() -> None:
    data = core.hook_input()
    if data.get("hook_event_name") == "PostToolUse":
        mark_used(data)
        return
    try:
        check(data)
    except Decision as d:
        action, reason = d.action, d.reason
        if action == "ask" and data.get("permission_mode") == "bypassPermissions":
            action, reason = "deny", reason + " Permission prompts are off in this session, so it is blocked."
        shown = (data.get("tool_input") or {}).get("command") or (data.get("tool_input") or {}).get("file_path") or ""
        core.audit(action, tool=data["tool_name"], agent=data.get("agent_type") or "", category=d.category, detail=shown)
        core.emit({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": action,
                                          "permissionDecisionReason": f"[{d.category}] {reason}"}})


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # fail closed
        try:
            core.append_jsonl(core.ERRORS, {"at": core.stamp(), "where": "guard.py", "error": f"{type(error).__name__}: {error}"})
        except OSError:
            pass
        sys.stderr.write(f"Agency guard failed, so the call is blocked: {type(error).__name__}: {error}")
        sys.exit(2)
