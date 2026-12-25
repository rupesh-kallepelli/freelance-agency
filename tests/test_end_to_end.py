"""Runs the fictional bakery through all 12 stages in a temporary copy.

The real scripts and hooks run. The owner's typed decisions are simulated.
No AI model runs, no message is sent and nothing is deployed.
"""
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
        self.assertIn("qualified", self.ok("lead", "score", "LEAD-0001", str(self.sample / "score.json")))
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

        self.put("outreach/communication-log.md", f"business/outreach/{SLUG}/communication-log.md")
        self.advance("stage 5")

        for name in ("profile", "discovery", "brd", "srs"):
            self.put(f"client/{name}.md", f"business/clients/{SLUG}/{name}.md")
        self.advance("stage 6")

        for name in ("architecture-outline", "proposal"):
            self.put(f"proposal/{name}.md", f"business/proposals/{SLUG}/{name}.md")
        self.advance("stage 7")

        # 7 approval: price and acceptance are separate decisions, and a later price change cancels the first
        proposal, accepted = f"business/proposals/{SLUG}/proposal.md", self.put("proposal/acceptance.md", f"business/proposals/{SLUG}/acceptance.md")
        self.approve("quote_price", proposal)
        self.approve("accept_project", accepted)
        original = (self.a.root / proposal).read_text(encoding="utf-8")
        self.a.write(proposal, original.replace("1,200", "900"))
        self.refused("engagement", "advance", SLUG, because="changed after approval")
        self.a.write(proposal, original)
        self.advance("stage 8")

        docs = f"projects/{SLUG}/docs"
        self.put("project/docs/architecture.md", f"{docs}/architecture.md")
        self.approve("design_signoff", self.put("project/docs/design.md", f"{docs}/design.md"))
        self.advance("stage 9")

        for name in ("order.js", "page.js", "index.html", "style.css", "order.test.js", "README.md", "docs/project-plan.md",
                     "docs/traceability.md", "docs/code-review.md"):
            self.put(f"project/{name}", f"projects/{SLUG}/{name}")
        self.refused("engagement", "advance", SLUG, because="not its own git repository")
        subprocess.run(["git", "init", "-q"], cwd=self.a.root / "projects" / SLUG, check=True)
        self.advance("stage 10")

        # 10 QA: run the real test suite of the example application
        node = shutil.which("node")
        if node:
            run = subprocess.run([node, "--test"], cwd=self.a.root / "projects" / SLUG, capture_output=True, text=True, encoding="utf-8")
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
        self.advance("stage 11")

        checklist = self.put("project/docs/deployment-checklist.md", f"{docs}/deployment-checklist.md")
        deploy = {"command": "netlify deploy --prod --dir . --site crumb-bakery-site"}
        self.assertEqual(self.a.guard("Bash", deploy), "deny")
        self.approve("deploy_production", checklist, "crumb-bakery-site")
        self.assertEqual(self.a.guard("Bash", deploy), "ask")
        self.advance("stage 12")

        self.put("project/docs/maintenance-report.md", f"{docs}/maintenance-report.md")
        self.approve("client_delivery", self.put("project/docs/handover.md", f"{docs}/handover.md"))
        self.advance("is complete")

        self.ok("engagement", "reopen", SLUG, "--stage", "9", "--note", "CR-01 fictional change")
        self.assertIn("stage 9", self.ok("status"))
        code, report, _ = self.a.hook("session_status.py", {})
        self.assertEqual(code, 0)
        self.assertIn(SLUG, report)
        self.assertIn("hourly_rate", report)

    def test_parallel_imports_keep_every_lead(self):
        import json
        jobs = []
        for n in range(8):
            lead = [{"business_name": f"Shop {n} (FICTIONAL)", "location": "Sampleton", "website": f"https://shop{n}.example", "opportunity": "x",
                     "facts": [{"statement": "x", "source": "https://x.example", "checked_on": "2026-12-25"}]}]
            path = self.a.write(f"business/leads/research/{n}.json", json.dumps(lead))
            jobs.append(subprocess.Popen([sys.executable, "scripts/agency.py", "lead", "import", path], cwd=self.a.root, stdout=subprocess.DEVNULL))
        self.assertEqual([j.wait() for j in jobs], [0] * 8)
        self.assertEqual(len(set(self.ok("lead", "list").split()) & {f"LEAD-{n:04d}" for n in range(1, 9)}), 8)


if __name__ == "__main__":
    unittest.main()
