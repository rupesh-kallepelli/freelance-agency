"""Runs the fictional bakery through all 11 stages in a temporary copy.

The real scripts and hooks run. The owner's typed decisions are simulated.
No AI model runs, no message is sent and nothing is deployed.
"""
import json
import shutil
import subprocess
import sys
import unittest

from helpers import Agency

SLUG = "crumb-bakery"
MAIL = "hello@crumb-bakery.example"


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.a = Agency()
        self.addCleanup(self.a.close)
        self.sample = self.a.root / "examples" / "fictional-bakery"

    def ok(self, *args):
        run = self.a.script(*args)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        return run.stdout

    def refused(self, *args, because):
        run = self.a.script(*args)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn(because, run.stderr)

    def advance(self, to):
        out = self.ok("engagement", "advance", SLUG)
        self.assertIn(to, out)
        print("  ", out.strip())

    def put(self, source, target):
        path = self.a.root / target
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(self.sample / source, path)
        return target

    def approve(self, kind, artifact, target="client"):
        self.refused("engagement", "advance", SLUG, because=f"needs owner approval: {kind}")
        ident = self.ok("approval", "request", "--type", kind, "--ref", SLUG, "--target", target, "--artifact", artifact,
                        "--summary", "Fictional test").split()[0]
        self.assertIn(ident, self.ok("approval", "list", "--pending"))
        self.assertIn("approved", self.a.owner_types(f"APPROVE {ident}")["systemMessage"])
        return ident

    def test_lead_to_handover(self):
        print("\n   Fictional run: Example Crumb Bakery")
        out = self.ok("lead", "import", str(self.sample / "research.json"))
        for part in ("ADDED LEAD-0001", "DUPLICATE", "REJECTED Unsourced Shop", "1 added, 2 skipped"):
            self.assertIn(part, out)
        self.refused("engagement", "start", "LEAD-0001", "--slug", SLUG, because="only a qualified lead")
        self.assertIn("QUALIFIED", self.ok("lead", "score", "LEAD-0001", str(self.sample / "score.json")))
        print("  ", self.ok("engagement", "start", "LEAD-0001", "--slug", SLUG).strip())

        # 3 outreach: the exact draft can be offered for sending only after approval
        self.refused("engagement", "advance", SLUG, because="missing output")
        draft = self.put("outreach/outreach-01.md", f"business/outreach/{SLUG}/outreach-01.md")
        text = (self.a.root / draft).read_text(encoding="utf-8")
        email = {"to": MAIL, "subject": "Pre-orders for your second shop",
                 "body": text.split("<!-- message:start -->")[1].split("<!-- message:end -->")[0].strip()}
        self.assertEqual(self.a.guard("mcp__mail__send_email", email), "deny")
        self.approve("send_message", draft, MAIL)
        self.assertEqual(self.a.guard("mcp__mail__send_email", email), "ask")
        self.a.guard("mcp__mail__send_email", email, event="PostToolUse")
        self.assertEqual(self.a.guard("mcp__mail__send_email", email), "deny")
        self.advance("stage 4")

        self.ok("contact", "log", SLUG, "--event", "sent", "--channel", "email", "--file", draft, "--note", "First message")
        self.ok("contact", "log", SLUG, "--event", "reply", "--channel", "email", "--person", "Pat Placeholder", "--intent", "interested",
                "--note", "Mornings are chaos. What would it involve?")
        self.ok("contact", "log", SLUG, "--event", "meeting", "--note", "Discovery call")
        self.advance("stage 5")

        for name in ("profile", "discovery", "brd", "srs"):
            self.put(f"client/{name}.md", f"business/clients/{SLUG}/{name}.md")
        self.advance("stage 6")

        for name in ("architecture-outline", "proposal"):
            self.put(f"proposal/{name}.md", f"business/proposals/{SLUG}/{name}.md")
        self.put("proposal/estimate.json", f"business/proposals/{SLUG}/estimate.json")
        config = json.loads((self.a.root / "config/agency.example.json").read_text(encoding="utf-8"))
        self.a.write("config/agency.json", json.dumps(config))
        self.refused("estimate", f"business/proposals/{SLUG}/estimate.json", because="has not set the international rate")
        config["rate_cards"]["international"] = {"currency": "USD", "hourly_rate": 50, "minimum_project_price": 500}
        self.a.write("config/agency.json", json.dumps(config))
        self.assertIn("USD 1,200.00", self.ok("estimate", f"business/proposals/{SLUG}/estimate.json"))
        self.ok("finance", "add", "--ref", SLUG, "--kind", "proposed", "--amount", "1200", "--currency", "usd", "--source", "Fictional proposal v1")

        # 6 commercial approval: price and acceptance are separate decisions, and a later price change cancels the first
        proposal, accepted = f"business/proposals/{SLUG}/proposal.md", self.put("proposal/acceptance.md", f"business/proposals/{SLUG}/acceptance.md")
        self.approve("quote_price", proposal)
        self.approve("accept_project", accepted)
        original = (self.a.root / proposal).read_text(encoding="utf-8")
        self.a.write(proposal, original.replace("1,200", "900"))
        self.refused("engagement", "advance", SLUG, because="changed after approval")
        self.a.write(proposal, original)
        self.ok("contact", "log", SLUG, "--event", "proposal_submitted", "--note", "Fictional")
        self.ok("finance", "add", "--ref", SLUG, "--kind", "approved", "--amount", "1200", "--currency", "USD", "--source", "Fictional acceptance")
        self.advance("stage 7")

        docs = f"projects/active/{SLUG}/docs"
        self.put("project/docs/architecture.md", f"{docs}/architecture.md")
        self.put("project/docs/project-plan.md", f"{docs}/project-plan.md")
        self.approve("design_signoff", self.put("project/docs/design.md", f"{docs}/design.md"))
        self.advance("stage 8")

        for name in ("order.js", "page.js", "index.html", "style.css", "order.test.js", "README.md", 
                     "docs/traceability.md", "docs/code-review.md"):
            self.put(f"project/{name}", f"projects/active/{SLUG}/{name}")
        self.refused("engagement", "advance", SLUG, because="not its own git repository")
        self.ok("project", "init", SLUG)
        self.assertTrue((self.a.root / f"projects/active/{SLUG}/.env.example").is_file())
        self.ok("register", "add", "--kind", "milestone", "--ref", SLUG, "--text", "Working page")
        self.ok("register", "close", "REG-0001", "--note", "Shown to the fictional client")
        self.advance("stage 9")

        # 9 QA: run the real test suite of the example application
        node = shutil.which("node")
        if node:
            run = subprocess.run([node, "--test"], cwd=self.a.root / "projects" / "active" / SLUG, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(run.returncode, 0, run.stdout)
            self.a.write(f"{docs}/test-evidence.txt", run.stdout)
        else:
            print("   Node.js is not installed: the application's own tests were NOT run")
            self.put("project/docs/test-evidence.txt", f"{docs}/test-evidence.txt")
        for name in ("test-plan", "test-report"):
            self.put(f"project/docs/{name}.md", f"{docs}/{name}.md")
        table = (self.a.root / docs / "traceability.md").read_text(encoding="utf-8")
        self.a.write(f"{docs}/traceability.md", table.replace("TC-07", "none"))
        self.refused("engagement", "advance", SLUG, because="FR-04 is not traced")
        self.a.write(f"{docs}/traceability.md", table)
        self.ok("register", "add", "--kind", "defect", "--ref", SLUG, "--severity", "low", "--text", "BUG-04 overflow at 200% text")
        self.advance("stage 10")

        checklist = self.put("project/docs/deployment-checklist.md", f"{docs}/deployment-checklist.md")
        deploy = {"command": "netlify deploy --prod --dir . --site crumb-bakery-site"}
        self.assertEqual(self.a.guard("Bash", deploy), "deny")
        self.approve("deploy_production", checklist, "crumb-bakery-site")
        self.assertEqual(self.a.guard("Bash", deploy), "ask")
        self.advance("stage 11")

        self.put("project/docs/maintenance-report.md", f"{docs}/maintenance-report.md")
        self.approve("client_delivery", self.put("project/docs/handover.md", f"{docs}/handover.md"))
        self.advance("is complete")
        self.assertTrue((self.a.root / f"projects/completed/{SLUG}/order.js").is_file())

        for kind in ("daily", "weekly", "sales", "delivery"):
            run = subprocess.run([sys.executable, "scripts/report.py", kind], cwd=self.a.root, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(run.returncode, 0, run.stderr)
        for line in ("Businesses researched | 1", "Messages sent | 1", "Responses received | 1", "Discovery meetings | 1", "Projects won | 1", "Won per proposal submitted | 100%",
                     "Milestones completed | 1", "Defects open now | 1", "Approved project value (USD) | 1,200.00 USD", "Actual profit (USD) | Unavailable"):
            self.assertIn(line, (self.a.root / "reports/weekly").glob("*.md").__next__().read_text(encoding="utf-8"))
        self.assertEqual(len(list((self.a.root / "business/approvals/snapshots").iterdir())), 6)

        self.ok("engagement", "reopen", SLUG, "--stage", "8", "--note", "CR-01 fictional change")
        self.assertIn("stage 8 Development, IN_PROGRESS", self.ok("status"))
        self.assertTrue((self.a.root / f"projects/active/{SLUG}/order.js").is_file())
        self.ok("engagement", "close", SLUG, "--outcome", "ended", "--note", "Fictional end")
        self.assertTrue((self.a.root / f"projects/archived/{SLUG}/order.js").is_file())
        code, report, _ = self.a.hook("session_status.py", {})
        self.assertEqual(code, 0)
        self.assertIn(SLUG, report)
        self.assertIn("rate_cards.india.hourly_rate", report)

    def test_a_job_is_not_a_lead(self):
        job = json.loads((self.sample / "research.json").read_text(encoding="utf-8"))[:1]
        job[0]["lead_type"] = "job"
        out = self.ok("lead", "import", self.a.write("business/leads/research/job.json", json.dumps(job)))
        self.assertIn("jobs and staffing roles are not leads", out)

    def test_parallel_imports_keep_every_lead(self):
        jobs = []
        for n in range(8):
            lead = [{"lead_type": "posted_project", "business_name": f"Shop {n} (FICTIONAL)", "country": "Sampleland", "location": "Sampleton", "industry": "x", "description": "x", "problem": "x",
                     "confidence": "low", "researched_on": "2026-12-25", "website": f"https://shop{n}.example", "proposed_solution": "x",
                     "facts": [{"statement": "x", "source": "https://x.example", "checked_on": "2026-12-25"}]}]
            path = self.a.write(f"business/leads/research/{n}.json", json.dumps(lead))
            jobs.append(subprocess.Popen([sys.executable, "scripts/agency.py", "lead", "import", path], cwd=self.a.root, stdout=subprocess.DEVNULL))
        self.assertEqual([j.wait() for j in jobs], [0] * 8)
        self.assertEqual(len(set(self.ok("lead", "list").split()) & {f"LEAD-{n:04d}" for n in range(1, 9)}), 8)


if __name__ == "__main__":
    unittest.main()
