"""The gate of images.yml (.github/scripts/wait_for_ci.py; AG-02, AG-08, TM-03, ADR-0080): it waits for the push runs of
the named workflows on the same commit and passes only when the latest attempt of every one concluded `success`.
Run: python3 -I -m unittest discover -s scripts/tests"""
import pathlib
import sys
import unittest
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import wait_for_ci as w  # noqa: E402


def run(id_, status="completed", conclusion="success"):
    return {"id": id_, "status": status, "conclusion": conclusion, "html_url": f"https://example.test/runs/{id_}"}


class Clock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, seconds):
        self.t += seconds


def gate(answers, workflows=("ci.yml",), timeout=600, interval=30, appear_within=120):
    """answers: {workflow: [runs at poll 1, runs at poll 2, ...]} (the last one repeats); an exception is raised."""
    calls = {wf: 0 for wf in workflows}

    def fetch(workflow):
        seq = answers[workflow]
        item = seq[min(calls[workflow], len(seq) - 1)]
        calls[workflow] += 1
        if isinstance(item, Exception):
            raise item
        return item

    clock, log = Clock(), []
    ok, message = w.wait(fetch, list(workflows), timeout=timeout, interval=interval, appear_within=appear_within,
                         sleep=clock.sleep, now=clock.now, log=log.append)
    return ok, message, clock.t, calls


class LatestRun(unittest.TestCase):
    def test_states(self):
        self.assertEqual(w.state([])[0], "missing")
        self.assertEqual(w.state([run(1, "in_progress", None)])[0], "pending")
        self.assertEqual(w.state([run(1, "queued", None)])[0], "pending")
        self.assertEqual(w.state([run(1)])[0], "success")
        for conclusion in ["failure", "cancelled", "skipped", "timed_out", "neutral", "action_required", None]:
            with self.subTest(conclusion=conclusion):
                self.assertEqual(w.state([run(1, conclusion=conclusion)])[0], "failed")

    def test_the_newest_run_of_the_commit_decides(self):
        self.assertEqual(w.state([run(5, conclusion="failure"), run(9)])[0], "success")
        self.assertEqual(w.state([run(9, conclusion="failure"), run(5)])[0], "failed")


class Waiting(unittest.TestCase):
    def test_green_runs_pass_at_once(self):
        ok, _, elapsed, _ = gate({"ci.yml": [[run(1)]], "codeql.yml": [[run(2)]]}, workflows=("ci.yml", "codeql.yml"))
        self.assertTrue(ok)
        self.assertEqual(elapsed, 0)

    def test_it_waits_for_a_run_in_progress(self):
        ok, _, elapsed, _ = gate({"ci.yml": [[run(1, "in_progress", None)], [run(1, "in_progress", None)], [run(1)]]})
        self.assertTrue(ok)
        self.assertEqual(elapsed, 60)

    def test_one_red_workflow_fails_without_waiting_for_the_others(self):
        ok, message, elapsed, _ = gate({"ci.yml": [[run(1, "in_progress", None)]],
                                        "semgrep.yml": [[run(2, conclusion="failure")]]},
                                       workflows=("ci.yml", "semgrep.yml"))
        self.assertFalse(ok)
        self.assertIn("semgrep.yml", message)
        self.assertIn("failure", message)
        self.assertIn("https://example.test/runs/2", message)
        self.assertEqual(elapsed, 0)

    def test_a_run_that_never_appears_fails_after_the_grace_period(self):
        ok, message, elapsed, _ = gate({"ci.yml": [[]]}, appear_within=120)
        self.assertFalse(ok)
        self.assertIn("no push run", message)
        self.assertLessEqual(elapsed, 150)

    def test_a_late_run_counts(self):
        ok, _, _, _ = gate({"ci.yml": [[], [], [run(1)]]})
        self.assertTrue(ok)

    def test_a_run_that_never_ends_fails_at_the_timeout(self):
        ok, message, elapsed, _ = gate({"ci.yml": [[run(1, "in_progress", None)]]}, timeout=300)
        self.assertFalse(ok)
        self.assertIn("timed out", message)
        self.assertGreaterEqual(elapsed, 300)
        self.assertLess(elapsed, 360)

    def test_an_api_error_is_retried_and_never_passes(self):
        error = urllib.error.URLError("boom")
        ok, _, _, _ = gate({"ci.yml": [error, [run(1)]]})
        self.assertTrue(ok)
        ok, message, _, _ = gate({"ci.yml": [error]}, timeout=120)
        self.assertFalse(ok)

    def test_a_finished_workflow_is_not_asked_again(self):
        _, _, _, calls = gate({"ci.yml": [[run(1)]], "e2e.yml": [[run(2, "queued", None)], [run(2)]]},
                              workflows=("ci.yml", "e2e.yml"))
        self.assertEqual(calls, {"ci.yml": 1, "e2e.yml": 2})


class TheQuery(unittest.TestCase):
    def test_push_runs_of_main_for_the_commit(self):
        url = w.runs_url("https://api.github.com", "o/r", "ci.yml", "a" * 40)
        self.assertEqual(url, "https://api.github.com/repos/o/r/actions/workflows/ci.yml/runs"
                              f"?head_sha={'a' * 40}&event=push&branch=main&per_page=100")

    def test_arguments(self):
        args = w.parse(["--sha", "b" * 40, "ci.yml", "codeql.yml"])
        self.assertEqual(args.workflows, ["ci.yml", "codeql.yml"])
        with self.assertRaises(SystemExit):
            w.parse(["--sha", "not-a-sha", "ci.yml"])
        with self.assertRaises(SystemExit):
            w.parse(["--sha", "b" * 40, "../ci.yml"])


if __name__ == "__main__":
    unittest.main()
