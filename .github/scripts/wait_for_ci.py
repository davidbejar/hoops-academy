#!/usr/bin/env python3
"""The gate job of images.yml (AG-02, AG-08, TM-03, ADR-0080). Stdlib only.

Waits until the push runs on main of every named workflow for the commit --sha have finished, and passes only when the
newest run of each concluded `success` (a re-run attempt replaces the conclusion of its run). A red, cancelled or skipped
run fails at once; a workflow with no run after --appear-within seconds fails; so does the --timeout. API errors are
retried until the timeout and never pass.

Usage: wait_for_ci.py --sha <40 hex> [--timeout s] [--interval s] [--appear-within s] ci.yml codeql.yml ...
Environment: GITHUB_TOKEN (actions: read), GITHUB_REPOSITORY, GITHUB_API_URL (default https://api.github.com).
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request


def runs_url(api, repo, workflow, sha):
    return f"{api}/repos/{repo}/actions/workflows/{workflow}/runs?head_sha={sha}&event=push&branch=main&per_page=100"


def state(runs):
    """("missing" | "pending" | "success" | "failed", the newest run or None)."""
    if not runs:
        return "missing", None
    newest = max(runs, key=lambda r: r["id"])
    if newest.get("status") != "completed":
        return "pending", newest
    return ("success" if newest.get("conclusion") == "success" else "failed"), newest


def wait(fetch, workflows, *, timeout, interval, appear_within, sleep, now, log):
    """(passed, message). fetch(workflow) -> the runs; it may raise urllib errors, which are retried."""
    start, open_ = now(), list(workflows)
    while True:
        elapsed = now() - start
        for workflow in list(open_):
            try:
                verdict, run = state(fetch(workflow))
            except (OSError, ValueError, KeyError) as error:
                log(f"{workflow}: API error ({error}), retrying")
                continue
            if verdict == "success":
                log(f"{workflow}: success {run.get('html_url', '')}")
                open_.remove(workflow)
            elif verdict == "failed":
                return False, f"{workflow}: the run concluded {run.get('conclusion')} {run.get('html_url', '')}"
            elif verdict == "missing" and elapsed >= appear_within:
                return False, f"{workflow}: no push run on main for this commit after {int(elapsed)} s"
            else:
                log(f"{workflow}: {verdict} {run.get('html_url', '') if run else ''}".rstrip())
        if not open_:
            return True, "all green: " + ", ".join(workflows)
        if elapsed >= timeout:
            return False, f"timed out after {int(elapsed)} s waiting for {', '.join(open_)}"
        sleep(interval)


def github_fetch(api, repo, token, sha):
    def fetch(workflow):
        request = urllib.request.Request(runs_url(api, repo, workflow, sha), headers={
            "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"})
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 (fixed https API URL)
            return json.load(response)["workflow_runs"]
    return fetch


def parse(argv):
    parser = argparse.ArgumentParser(description="wait for green CI runs of a commit")
    parser.add_argument("--sha", required=True)
    parser.add_argument("--timeout", type=int, default=5400)
    parser.add_argument("--interval", type=int, default=30)
    parser.add_argument("--appear-within", type=int, default=600)
    parser.add_argument("workflows", nargs="+")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("--sha must be a full commit SHA")
    for workflow in args.workflows:
        if not re.fullmatch(r"[\w.-]+\.ya?ml", workflow):
            parser.error(f"not a workflow file name: {workflow}")
    return args


def main(argv):
    args = parse(argv)
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    if not api.startswith("https://"):
        print(f"refusing a non-https API URL: {api}", file=sys.stderr)
        return 2
    fetch = github_fetch(api, os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"], args.sha)
    ok, message = wait(fetch, args.workflows, timeout=args.timeout, interval=args.interval,
                       appear_within=args.appear_within, sleep=time.sleep, now=time.monotonic,
                       log=lambda line: print(line, flush=True))
    print(message if ok else f"::error::{message}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
