#!/usr/bin/env python3
"""The proof step of the `keycloak-it` job of ci.yml (AG-01, ADR-0080). Stdlib only.

`-Pkeycloak-it` selects the tests tagged `keycloak`; a profile, tag or module change that selects nothing would leave
the job green. This finds every test class of the Java modules (services/*, libs/*) whose source carries
@Tag("keycloak"), on the class or a method (not in a comment), and fails unless each has a surefire report in its
module with at least one test that ran (not skipped). Run from the repository root after `./mvnw test -Pkeycloak-it`.

The reports are read without an XML parser (no xml.etree: Semgrep's use-defused-xml-parse, and no defusedxml under
`python3 -I`): only the root `<testsuite ...>` start tag's attributes count, and a report that is not an optional XML
declaration, that start tag and, unless it is self-closing, a body ending in `</testsuite>` is unreadable and fails.
"""
import pathlib
import re
import sys

TAG = re.compile(r'@Tag\(\s*"keycloak"\s*\)')
# block and line comments: a Javadoc that names the tag ({@code @Tag("keycloak")}) is not a tagged class
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)
PACKAGE = re.compile(r"(?m)^package\s+([\w.]+)\s*;")
MODULES = ("services/*", "libs/*")
DECLARATION = re.compile(r"\A\ufeff?(?:<\?xml[^>]*\?>)?\s*")
START = re.compile(r'<testsuite((?:\s+[\w:.-]+\s*=\s*"[^"<]*")*)\s*(/?)>')
ATTRIBUTE = re.compile(r'([\w:.-]+)\s*=\s*"([^"<]*)"')
COUNT = re.compile(r"[0-9]+")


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


def ran(text):
    """Tests run minus skipped of a surefire report's text; ValueError when it is not a whole report."""
    start = START.match(text, DECLARATION.match(text).end())
    if not start:
        raise ValueError("no <testsuite> start tag")
    attributes = {}
    for name, value in ATTRIBUTE.findall(start[1]):
        if name in attributes:
            raise ValueError(f"attribute {name} twice")
        attributes[name] = value
    rest = text[start.end():].strip()
    if start[2] == "/" and rest:
        raise ValueError("content after a self-closing <testsuite/>")
    if start[2] != "/" and not rest.endswith("</testsuite>"):
        raise ValueError("no </testsuite> at the end (truncated?)")
    tests, skipped = attributes.get("tests", ""), attributes.get("skipped", "0")
    if not (COUNT.fullmatch(tests) and COUNT.fullmatch(skipped)):
        raise ValueError(f"tests={tests!r} skipped={skipped!r} are not counts")
    return int(tests) - int(skipped)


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
        try:
            count = ran(report.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as error:
            problems.append(f"{name} ({module}): unreadable report {report.relative_to(root)}: {error}")
            continue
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
