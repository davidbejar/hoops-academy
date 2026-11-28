"""The decision of .github/scripts/guarded_paths.py (AG-04, ADR-0080): a pull request that changes a guardrail or an
instruction file passes only on the run of the owner's own `labeled` event for the approval label.
Run: python3 -I -m unittest discover -s scripts/tests"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".github/scripts/guarded_paths.py"
sys.path.insert(0, str(SCRIPT.parent))
import guarded_paths as gp  # noqa: E402

OWNER = "the-owner"


def decide(paths, action="synchronize", label="", sender="someone", changed=None):
    return gp.decide(paths, action=action, label=label, sender=sender, approver=OWNER,
                     changed_files=len(paths) if changed is None else changed)


class WhatIsGuarded(unittest.TestCase):
    def test_the_guardrail_and_instruction_files(self):
        for path in [".claude/settings.json", ".claude/skills/clean-code/SKILL.md", ".claude/hooks/tenancy-gate.sh",
                     "scripts/hooks/isolation-check.sh", ".github/workflows/ci.yml", ".github/CODEOWNERS",
                     ".github/scripts/guarded_paths.py", ".gitleaks.toml", ".pre-commit-config.yaml", "CLAUDE.md",
                     ".mcp.json", "apps/web/CLAUDE.md", "apps/web/.claude/skills/x/SKILL.md"]:
            with self.subTest(path=path):
                self.assertTrue(gp.is_guarded(path))

    def test_ordinary_files_are_not(self):
        for path in ["services/core-service/pom.xml", "docs/wp/WP153-ci-gates-and-image-signing.md", "README.md",
                     "scripts/bump_pins.py", "scripts/tests/test_ci_gates.py", "docs/CLAUDE.md.txt", "x.claude/y",
                     ".githubx/y", "scripts/hooksy/z", "my.gitleaks.toml", ""]:
            with self.subTest(path=path):
                self.assertFalse(gp.is_guarded(path))

    def test_a_rename_out_of_a_guarded_path_counts_by_its_old_name(self):
        lines = [json.dumps({"filename": "docs/old-gate.sh", "previous_filename": "scripts/hooks/isolation-check.sh"}),
                 json.dumps({"filename": "README.md"})]
        names, paths = gp.paths_from_lines(lines)
        self.assertEqual(names, ["docs/old-gate.sh", "README.md"])
        self.assertEqual(gp.guarded(paths), ["scripts/hooks/isolation-check.sh"])


class TheDecision(unittest.TestCase):
    def test_no_guarded_change_passes_on_any_event(self):
        for action in ["opened", "synchronize", "reopened", "labeled", "unlabeled"]:
            with self.subTest(action=action):
                ok, _ = decide(["services/core-service/pom.xml"], action=action)
                self.assertTrue(ok)

    def test_a_guarded_change_fails_without_the_label(self):
        ok, lines = decide(["CLAUDE.md", "README.md"], action="opened")
        self.assertFalse(ok)
        self.assertIn("CLAUDE.md", "\n".join(lines))
        self.assertIn(gp.LABEL, "\n".join(lines))

    def test_the_owners_labeled_event_approves(self):
        ok, lines = decide([".github/workflows/ci.yml"], action="labeled", label=gp.LABEL, sender=OWNER)
        self.assertTrue(ok)
        self.assertIn(OWNER, "\n".join(lines))

    def test_logins_compare_without_case(self):
        ok, _ = decide([".github/workflows/ci.yml"], action="labeled", label=gp.LABEL, sender=OWNER.upper())
        self.assertTrue(ok)

    def test_someone_else_setting_the_label_does_not_approve(self):
        ok, lines = decide([".github/workflows/ci.yml"], action="labeled", label=gp.LABEL, sender="an-agent")
        self.assertFalse(ok)
        self.assertIn("an-agent", "\n".join(lines))

    def test_another_label_does_not_approve(self):
        ok, _ = decide([".gitleaks.toml"], action="labeled", label="dependencies", sender=OWNER)
        self.assertFalse(ok)

    def test_a_later_push_or_label_change_needs_the_label_again(self):
        # the label approves the head it was set on: every later run (push, other label) is red until it is set again
        for action in ["synchronize", "unlabeled", "reopened", "opened", "edited"]:
            with self.subTest(action=action):
                ok, lines = decide([".claude/skills/x/SKILL.md"], action=action, label=gp.LABEL, sender=OWNER)
                self.assertFalse(ok)
                self.assertIn("remove and add", "\n".join(lines))

    def test_no_approver_approves_nobody(self):
        ok, _ = gp.decide([".gitleaks.toml"], action="labeled", label=gp.LABEL, sender="", approver="",
                          changed_files=1)
        self.assertFalse(ok)

    def test_a_truncated_file_list_fails_closed(self):
        ok, lines = decide(["README.md"], changed=3001)
        self.assertFalse(ok)
        self.assertIn("3001", "\n".join(lines))

    def test_a_file_name_cannot_break_out_of_the_summary(self):
        _, lines = decide([".claude/x`\n# injected"], action="opened")
        self.assertNotIn("\n# injected", "\n".join(lines))


class TheScript(unittest.TestCase):
    def run_script(self, records, **env):
        with tempfile.TemporaryDirectory() as tmp:
            files = pathlib.Path(tmp, "files.jsonl")
            files.write_text("".join(json.dumps(r) + "\n" for r in records))
            summary = pathlib.Path(tmp, "summary.md")
            base = {"PATH": os.environ.get("PATH", ""), "APPROVER": OWNER, "ACTION": "synchronize", "LABEL": "",
                    "SENDER": "someone", "CHANGED_FILES": str(len(records)), "GITHUB_STEP_SUMMARY": str(summary)}
            done = subprocess.run([sys.executable, "-I", str(SCRIPT), str(files)], env={**base, **env},
                                  capture_output=True, text=True, check=False)
            return done, summary.read_text() if summary.exists() else ""

    def test_exit_status_and_summary(self):
        done, summary = self.run_script([{"filename": "README.md"}])
        self.assertEqual(done.returncode, 0, done.stderr)
        done, summary = self.run_script([{"filename": ".pre-commit-config.yaml"}])
        self.assertEqual(done.returncode, 1)
        self.assertIn(".pre-commit-config.yaml", summary)
        done, _ = self.run_script([{"filename": ".pre-commit-config.yaml"}], ACTION="labeled", LABEL=gp.LABEL,
                                  SENDER=OWNER)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_missing_count_fails_closed(self):
        done, _ = self.run_script([{"filename": "README.md"}], CHANGED_FILES="")
        self.assertEqual(done.returncode, 1)


if __name__ == "__main__":
    unittest.main()
