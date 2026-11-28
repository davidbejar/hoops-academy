#!/usr/bin/env python3
"""The `guarded-paths` check of a pull request (AG-04, ADR-0080). Stdlib only.

A pull request that changes a guardrail or an instruction file (the agent hook and gates, the workflows and this script,
the secret-scan and pre-commit configuration, CLAUDE.md and the skills) fails, unless this run is the one of the owner's
own `labeled` event for LABEL. The label approves the head it is set on: a later push or label change runs the check
again and it is red until the owner removes and adds the label. Agents use the owner's login today (AG-05), so this
catches mistakes and makes the change visible; it does not stop an agent that sets the label itself.

Usage: guarded_paths.py FILES.jsonl, one JSON object per line with `filename` and, for a rename, `previous_filename`
(the pull request files API). Environment: ACTION, LABEL, SENDER (the event's), APPROVER (the repository owner),
CHANGED_FILES (the pull request's count: a shorter list fails closed), GITHUB_STEP_SUMMARY (optional).
"""
import json
import os
import sys

LABEL = "guardrails-approved"
# any directory level: Claude Code also loads a nested CLAUDE.md and the skills of a nested .claude directory
GUARDED_DIRS = (".claude", ".github")
GUARDED_PREFIXES = ("scripts/hooks/",)
GUARDED_FILES = {".gitleaks.toml", ".pre-commit-config.yaml", ".mcp.json"}
GUARDED_NAMES = {"CLAUDE.md"}


def is_guarded(path):
    if not path:
        return False
    parts = path.split("/")
    return (path in GUARDED_FILES or parts[-1] in GUARDED_NAMES or path.startswith(GUARDED_PREFIXES)
            or any(part in GUARDED_DIRS for part in parts[:-1]))


def guarded(paths):
    return sorted({p for p in paths if is_guarded(p)})


def paths_from_lines(lines):
    """(the file names, every path a change touches: the names and the old names of renames)."""
    names, paths = [], []
    for line in lines:
        if not line.strip():
            continue
        record = json.loads(line)
        names.append(record["filename"])
        paths.append(record["filename"])
        if record.get("previous_filename"):
            paths.append(record["previous_filename"])
    return names, paths


def shown(path):
    """A path as one line of the summary: no newline or backtick can leave its code span."""
    return "".join(ch if ch.isprintable() and ch != "`" else "?" for ch in path)


def decide(paths, *, action, label, sender, approver, changed_files, listed=None):
    """(passes, the summary lines). `paths`: the names and old names the API listed; `listed`: how many files it
    listed (default: len(paths)); `changed_files`: the pull request's own count, None when unknown."""
    listed = len(paths) if listed is None else listed
    if changed_files is None or listed < changed_files:
        return False, [f"The API listed {listed} of {changed_files} changed files; the check fails closed."]
    touched = guarded(paths)
    if not touched:
        return True, ["No guardrail or instruction file changed."]
    listing = [f"- `{shown(p)}`" for p in touched]
    approved = bool(approver) and action == "labeled" and label == LABEL and sender.casefold() == approver.casefold()
    if approved:
        return True, [f"Guardrail or instruction files changed, approved by `{shown(sender)}` with `{LABEL}`:", *listing]
    if action == "labeled" and label == LABEL:
        why = f"`{shown(sender)}` set `{LABEL}`; only `{shown(approver)}` approves."
    else:
        why = (f"Only the owner's own `{LABEL}` label approves, on the run of that label event: after a push or another "
               f"label change, remove and add `{LABEL}` again.")
    return False, ["Guardrail or instruction files changed without the owner's approval:", *listing, "", why]


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        names, paths = paths_from_lines(handle)
    count = os.environ.get("CHANGED_FILES", "")
    ok, lines = decide(paths, action=os.environ.get("ACTION", ""), label=os.environ.get("LABEL", ""),
                       sender=os.environ.get("SENDER", ""), approver=os.environ.get("APPROVER", ""),
                       changed_files=int(count) if count.isdigit() else None, listed=len(names))
    text = "\n".join(["## guarded-paths", "", *lines, ""])
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
