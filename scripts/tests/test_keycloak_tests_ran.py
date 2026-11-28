"""The proof step of the `keycloak-it` job (.github/scripts/keycloak_tests_ran.py; AG-01, ADR-0080): every test class
tagged `keycloak` in the Java modules has a surefire report with at least one test that ran, so a profile or tag change
that silently selects nothing turns the job red.
Run: python3 -I -m unittest discover -s scripts/tests"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".github/scripts/keycloak_tests_ran.py"
sys.path.insert(0, str(SCRIPT.parent))
import keycloak_tests_ran as k  # noqa: E402

TAGGED = 'package com.x.rls;\n\nimport org.junit.jupiter.api.Tag;\n\n@Tag("keycloak")\nclass CrossTenantAccessTest {}\n'
METHOD_TAGGED = 'package com.x.a;\n\nclass Mixed {\n  @Tag("keycloak") @Test void viaKeycloak() {}\n}\n'
UNTAGGED = 'package com.x.b;\n\nclass PlainTest {}\n'
# a policy test that names the tag in its Javadoc or a comment is not itself a Keycloak test
MENTIONED = ('package com.x.c;\n\n/**\n * The {@code @Tag("keycloak")} tests prove it.\n */\nclass RealmPolicyTest {\n'
             '  // @Tag("keycloak") would need a container\n  @Test void policy() {}\n}\n')


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def report(root, module, fqcn, tests, skipped=0):
    write(root, f"{module}/target/surefire-reports/TEST-{fqcn}.xml",
          f'<?xml version="1.0"?>\n<testsuite name="{fqcn}" tests="{tests}" skipped="{skipped}" failures="0"/>\n')


class Tree(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        write(self.root, "services/core-service/src/test/java/com/x/rls/CrossTenantAccessTest.java", TAGGED)
        write(self.root, "libs/common/src/test/java/com/x/a/Mixed.java", METHOD_TAGGED)
        write(self.root, "services/game-service/src/test/java/com/x/b/PlainTest.java", UNTAGGED)
        write(self.root, "services/core-service/src/test/java/com/x/c/RealmPolicyTest.java", MENTIONED)
        write(self.root, "services/core-service/README.md", '@Tag("keycloak") in prose\n')
        write(self.root, "services/core-service/target/generated/Copy.java", TAGGED)

    def tearDown(self):
        self.tmp.cleanup()

    def test_it_finds_class_and_method_tags_in_test_sources_only_and_not_in_comments(self):
        self.assertEqual(k.tagged_classes(self.root), {
            ("services/core-service", "com.x.rls.CrossTenantAccessTest"),
            ("libs/common", "com.x.a.Mixed"),
        })

    def test_every_class_with_a_report_that_ran_tests_passes(self):
        report(self.root, "services/core-service", "com.x.rls.CrossTenantAccessTest", 6)
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        problems, total = k.check(self.root)
        self.assertEqual(problems, [])
        self.assertEqual(total, 7)

    def test_a_class_without_a_report_fails(self):
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        problems, _ = k.check(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("com.x.rls.CrossTenantAccessTest", problems[0])
        self.assertIn("no surefire report", problems[0])

    def test_a_class_whose_tests_were_all_skipped_fails(self):
        report(self.root, "services/core-service", "com.x.rls.CrossTenantAccessTest", 6, skipped=6)
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        problems, _ = k.check(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("ran no test", problems[0])

    def test_a_truncated_or_malformed_report_fails(self):
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        bad = {
            "truncated": '<?xml version="1.0"?>\n<testsuite name="x" tests="6" skipped="0">\n  <testcase name="a"/>\n',
            "not a testsuite": '<?xml version="1.0"?>\n<testsuites tests="6"/>\n',
            "no tests count": '<testsuite name="x" skipped="0"></testsuite>\n',
            "count not a number": '<testsuite name="x" tests="six" skipped="0"></testsuite>\n',
            "duplicate attribute": '<testsuite tests="0" tests="6" skipped="0"></testsuite>\n',
            "unclosed start tag": '<testsuite name="x" tests="6" skipped="0"\n',
            "empty": "",
        }
        for why, text in bad.items():
            with self.subTest(why=why):
                write(self.root, "services/core-service/target/surefire-reports/"
                      "TEST-com.x.rls.CrossTenantAccessTest.xml", text)
                problems, _ = k.check(self.root)
                self.assertEqual(len(problems), 1, problems)
                self.assertIn("unreadable report", problems[0])

    def test_a_real_surefire_report_is_read(self):
        write(self.root, "services/core-service/target/surefire-reports/TEST-com.x.rls.CrossTenantAccessTest.xml",
              '<?xml version="1.0" encoding="UTF-8"?>\n<testsuite xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
              ' version="3.0.2" name="com.x.rls.CrossTenantAccessTest" time="108.579" tests="6" errors="0"'
              ' skipped="1" failures="0" flakes="0">\n  <properties>\n    <property name="a" value="&lt;b&gt;"/>\n'
              '  </properties>\n  <testcase name="t" time="0.089"/>\n</testsuite>\n')
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        problems, total = k.check(self.root)
        self.assertEqual(problems, [])
        self.assertEqual(total, 6)

    def test_no_xml_parser_reads_the_reports(self):
        # Semgrep's use-defused-xml-parse: no xml.etree / minidom / sax on a file, and no new dependency under -I
        source = SCRIPT.read_text()
        self.assertNotRegex(source, r"(?m)^\s*(import|from)\s+xml\b")

    def test_no_tagged_class_at_all_fails(self):
        empty = pathlib.Path(self.tmp.name, "empty")
        empty.mkdir()
        problems, _ = k.check(empty)
        self.assertTrue(problems)

    def test_exit_status(self):
        done = subprocess.run([sys.executable, "-I", str(SCRIPT)], cwd=self.root, capture_output=True, text=True,
                              check=False)
        self.assertEqual(done.returncode, 1)
        report(self.root, "services/core-service", "com.x.rls.CrossTenantAccessTest", 6)
        report(self.root, "libs/common", "com.x.a.Mixed", 1)
        done = subprocess.run([sys.executable, "-I", str(SCRIPT)], cwd=self.root, capture_output=True, text=True,
                              check=False)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("2 classes, 7 tests", done.stdout)


class TheRepository(unittest.TestCase):
    def test_the_cross_tenant_login_test_is_among_the_tagged_classes(self):
        found = k.tagged_classes(ROOT)
        self.assertIn(("services/core-service", "com.hoopsacademy.core.rls.CrossTenantAccessTest"), found)
        # eleven classes in core, game and athlete (2026-11-29); RealmBrowserSecurityTest and RealmTokenPolicyTest only
        # name the tag in their Javadoc
        self.assertGreaterEqual(len(found), 11)
        self.assertNotIn(("services/core-service", "com.hoopsacademy.core.adapters.out.keycloak.RealmTokenPolicyTest"),
                         found)


if __name__ == "__main__":
    unittest.main()
