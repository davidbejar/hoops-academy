#!/usr/bin/env python3
"""The proof step of the `keycloak-it` job of ci.yml (AG-01, ADR-0080). Stdlib only.

`-Pkeycloak-it` selects the tests tagged `keycloak`; a profile, tag or module change that selects nothing would leave the
job green. This finds every test class of the Java modules (services/*, libs/*) whose source carries @Tag("keycloak"),
on the class or a method (not in a comment), and fails unless each has a surefire report in its module with at least
one test that ran (not skipped). Run from the repository root after `./mvnw test -Pkeycloak-it`.
"""
import pathlib
import re
import sys
import xml.etree.ElementTree as ET  # noqa: S405 (our own surefire reports)

TAG = re.compile(r'@Tag\(\s*"keycloak"\s*\)')
# block and line comments: a Javadoc that names the tag ({@code @Tag("keycloak")}) is not a tagged class
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)
PACKAGE = re.compile(r"(?m)^package\s+([\w.]+)\s*;")
MODULES = ("services/*", "libs/*")


def tagged_classes(root):
    """{(module, fully qualified class name)} of the tagged test classes."""
    found = set()
    for pattern in MODULES:
        for module in sorted(root.glob(pattern)):
            sources = module / "src/test/java"
            for path in sorted(sources.rglob("*.java")) if sources.is_dir() else []:
                text = COMMENT.sub("", path.read_text(encoding="utf-8"))
                if TAG.search(text):
                    package = PACKAGE.search(text)
                    name = f"{package[1]}.{path.stem}" if package else path.stem
                    found.add((module.relative_to(root).as_posix(), name))
    return found


def ran(report):
    suite = ET.parse(report).getroot()  # noqa: S314
    return int(suite.get("tests", 0)) - int(suite.get("skipped", 0))


def check(root):
    """(problems, tests that ran)."""
    classes = tagged_classes(root)
    if not classes:
        return [f"no test class tagged keycloak under {', '.join(MODULES)}"], 0
    problems, total = [], 0
    for module, name in sorted(classes):
        report = root / module / "target/surefire-reports" / f"TEST-{name}.xml"
        if not report.is_file():
            problems.append(f"{name} ({module}): no surefire report {report.relative_to(root)}")
            continue
        count = ran(report)
        if count <= 0:
            problems.append(f"{name} ({module}): ran no test")
        total += max(count, 0)
    return problems, total


def main():
    root = pathlib.Path.cwd()
    problems, total = check(root)
    for problem in problems:
        print(f"::error::{problem}")
    print(f"keycloak-tagged: {len(tagged_classes(root))} classes, {total} tests ran")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
