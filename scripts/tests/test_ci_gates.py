"""The CI gates of WP153 (ADR-0080; AG-01, AG-02, AG-04, AG-08, TM-03, TM-08), read from the workflow files (stdlib, no
YAML parser):
- a `keycloak-it` job of ci.yml runs the Keycloak-tagged tests on every pull request and push to main, and proves they ran;
- images.yml builds and pushes only after the commit's `ci`, `codeql` and `semgrep` runs on main are green (a gate job,
  not `workflow_run`, so github.sha stays the built commit);
- every pushed image is signed by digest with cosign (keyless) and carries a build provenance attestation;
- `id-token: write` and `attestations: write` only where signing needs them;
- a `guarded-paths` workflow fails a pull request that changes a guardrail or instruction file without the owner's label.
Run: python3 -I -m unittest discover -s scripts/tests"""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bump_pins  # noqa: E402
from test_workflows import WORKFLOWS, job_block, jobs_of, maven_commands  # noqa: E402

GITHUB = ROOT / ".github"
CI = GITHUB / "workflows/ci.yml"
IMAGES = GITHUB / "workflows/images.yml"
GUARDED = GITHUB / "workflows/guarded-paths.yml"
PUBLISH = GITHUB / "actions/image-publish/action.yml"
IMAGE_JOBS = ["service", "web", "pdf", "finance"]
DIGEST = r"sha256:[0-9a-f]{64}"


def permissions_of(block):
    """{permission: access} of the `permissions:` mapping of a job block."""
    m = re.search(r"(?m)^    permissions:\n((?:      .*\n?)+)", block)
    if not m:
        return {}
    return dict(re.findall(r"(?m)^      ([\w-]+):\s*(\w+)", m[1]))


def steps_of(text):
    """The `- name:` / `- uses:` / `- id:` headed steps of a workflow job or composite action, in order, as text."""
    parts = re.split(r"(?m)^(?=\s+- (?:name|uses|id):)", text)
    return parts[1:]


class KeycloakTestsRunInCi(unittest.TestCase):
    """AG-01 (a): the cross-tenant login through a real Keycloak was exercised only by the local hook."""

    def test_ci_runs_on_every_pull_request_and_on_main(self):
        top = CI.read_text().split("\njobs:")[0]
        self.assertRegex(top, r"(?m)^  pull_request:\s*$")
        self.assertRegex(top, r"(?m)^  push:\n    branches: \[main\]$")
        self.assertNotRegex(top, r"(?m)^\s+paths(-ignore)?:")

    def test_a_job_runs_the_keycloak_profile_over_the_whole_reactor(self):
        self.assertIn("keycloak-it", jobs_of(CI))
        block = job_block(CI, "keycloak-it")
        commands = maven_commands(block)
        self.assertEqual(len(commands), 1, commands)
        self.assertIn("-Pkeycloak-it", commands[0])
        # the whole reactor: a Keycloak test in any module runs; `test`, so the static gates of verify run once (backend)
        self.assertNotRegex(commands[0], r"(?:^|\s)(?:-pl|--projects)\b")
        self.assertRegex(commands[0], r"\btest\b")
        self.assertIsNone(re.search(r"\b(verify|package|install)\b", commands[0]))
        self.assertNotIn("-Dtest=", commands[0])

    def test_the_job_fails_when_a_keycloak_test_did_not_run(self):
        # a profile that matches no test is green: the reports must show every tagged class ran
        block = job_block(CI, "keycloak-it")
        self.assertRegex(block, r"(?m)^\s+run: python3 -I \.github/scripts/keycloak_tests_ran\.py\s*$")
        self.assertLess(block.index("-Pkeycloak-it"), block.index("keycloak_tests_ran.py"))

    def test_the_job_uses_the_shared_java_setup_after_checkout(self):
        self.assertEqual(jobs_of(CI)["keycloak-it"][:2],
                         ["actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1", "./.github/actions/setup-java"])

    def test_the_hook_note_no_longer_says_ci_skips_the_test(self):
        self.assertNotIn("CI does NOT run", (ROOT / "scripts/hooks/isolation-check.sh").read_text())


class ImagesWaitForGreenCi(unittest.TestCase):
    """AG-02, AG-08, TM-03: a commit on main becomes an image only after its own CI runs are green."""

    def test_the_trigger_stays_the_push_to_main(self):
        on = re.search(r"(?m)^on:\n((?:  .*\n)+)", IMAGES.read_text())[1]
        self.assertRegex(on, r"(?m)^  push:\n    branches: \[main\]$")
        # workflow_run would run on the default branch's head: github.sha, the tag and the provenance would be wrong
        self.assertNotIn("workflow_run", on)

    def test_a_gate_job_waits_for_ci_codeql_and_semgrep_of_the_same_commit(self):
        block = job_block(IMAGES, "wait-for-ci")
        self.assertIn(".github/scripts/wait_for_ci.py", block)
        for workflow in ("ci.yml", "codeql.yml", "semgrep.yml"):
            self.assertRegex(block, rf"\b{re.escape(workflow)}\b")
        self.assertIn('--sha "$GITHUB_SHA"', block)

    def test_the_gate_reads_runs_and_nothing_else(self):
        self.assertEqual(permissions_of(job_block(IMAGES, "wait-for-ci")), {"contents": "read", "actions": "read"})

    def test_the_gate_waits_on_every_main_run_and_decides_the_push(self):
        block = job_block(IMAGES, "wait-for-ci")
        self.assertIn("push: ${{ steps.gate.outputs.push }}", block)
        self.assertIn("MAIN: ${{ github.ref == 'refs/heads/main' }}", block)
        self.assertIn("REGISTRY_SET: ${{ vars.IMAGE_REGISTRY != '' }}", block)

    def test_every_image_job_needs_the_gate(self):
        for job in IMAGE_JOBS:
            with self.subTest(job=job):
                self.assertRegex(job_block(IMAGES, job), r"(?m)^    needs: wait-for-ci$")
        self.assertEqual(set(jobs_of(IMAGES)), {"wait-for-ci", *IMAGE_JOBS})

    def test_the_push_input_is_the_gates_decision_and_only_after_it_succeeded(self):
        expected = "push: ${{ needs.wait-for-ci.result == 'success' && needs.wait-for-ci.outputs.push == 'true' }}"
        for job in IMAGE_JOBS:
            with self.subTest(job=job):
                block = job_block(IMAGES, job)
                self.assertIn(expected, block)
                self.assertNotIn("github.ref == 'refs/heads/main' && vars.IMAGE_REGISTRY", block)


class ImagesAreSignedAndAttested(unittest.TestCase):
    """TM-08: the pushed digest is signed (cosign, keyless, the workflow's identity) and has SLSA build provenance."""

    def setUp(self):
        self.text = PUBLISH.read_text()
        self.steps = steps_of(self.text)

    def step(self, needle):
        found = [s for s in self.steps if needle in s]
        self.assertEqual(len(found), 1, f"one step with {needle!r}")
        return found[0]

    def test_the_push_step_exposes_the_pushed_digest(self):
        push = self.step("podman push --digestfile digest.txt")
        self.assertIn("id: push", push)
        self.assertIn('echo "digest=$(cat digest.txt)" >> "$GITHUB_OUTPUT"', push)
        self.assertIn('echo "name=$registry/$NAME" >> "$GITHUB_OUTPUT"', push)

    def test_cosign_signs_the_digest_never_a_tag(self):
        sign = self.step("sign --yes")
        self.assertIn("if: ${{ inputs.push == 'true' }}", sign)
        self.assertIn('"$IMAGE_NAME@$DIGEST"', sign)
        self.assertRegex(sign, r"\$\{\{ steps\.push\.outputs\.digest \}\}")
        # the GitHub OIDC token request reaches cosign; nothing else of the job's environment does
        self.assertIn("-e ACTIONS_ID_TOKEN_REQUEST_URL -e ACTIONS_ID_TOKEN_REQUEST_TOKEN", sign)
        self.assertNotIn("--key", sign)

    def test_cosign_comes_by_digest_and_the_bump_tracks_it(self):
        m = re.search(rf"ghcr\.io/sigstore/cosign/cosign:v\d+\.\d+\.\d+@{DIGEST}", self.text)
        self.assertIsNotNone(m, "cosign image by tag and digest")
        pin = next((p for p in bump_pins.PINS if p.name == "cosign"), None)
        self.assertIsNotNone(pin, "a bump_pins entry for cosign")
        self.assertIn(".github/actions/image-publish/action.yml", pin.files)
        self.assertIsNotNone(pin.regex.search(self.text))

    def test_the_provenance_attestation_names_the_pushed_digest(self):
        attest = self.step("uses: actions/attest@")
        self.assertIn("if: ${{ inputs.push == 'true' }}", attest)
        self.assertIn("subject-name: ${{ steps.push.outputs.name }}", attest)
        self.assertIn("subject-digest: ${{ steps.push.outputs.digest }}", attest)
        # kept in GitHub's attestation store: pushing it would need the registry login and artifact-metadata: write
        self.assertNotIn("push-to-registry: true", attest)
        self.assertNotIn("sbom-path", attest)
        self.assertNotIn("predicate", attest)

    def test_signing_and_attesting_come_after_the_push(self):
        order = [self.text.index(s) for s in ("podman push --digestfile", "sign --yes", "uses: actions/attest@")]
        self.assertEqual(order, sorted(order))

    def test_the_push_jobs_may_mint_an_oidc_token_and_write_attestations(self):
        for job in IMAGE_JOBS:
            with self.subTest(job=job):
                self.assertEqual(permissions_of(job_block(IMAGES, job)),
                                 {"contents": "read", "packages": "write", "id-token": "write",
                                  "attestations": "write"})


class SigningPermissionsOnlyWhereNeeded(unittest.TestCase):
    """Least privilege: an OIDC token or attestation write only in the jobs that sign or deploy Pages."""
    ALLOWED = {
        "id-token": {("images.yml", job) for job in IMAGE_JOBS} | {("pages.yml", "deploy")},
        "attestations": {("images.yml", job) for job in IMAGE_JOBS},
    }

    def test_no_other_job_holds_them(self):
        for permission, allowed in self.ALLOWED.items():
            found = set()
            for path in WORKFLOWS:
                top = path.read_text().split("\njobs:")[0]
                self.assertNotRegex(top, rf"(?m)^  {permission}:", f"{path.name}: {permission} at the top level")
                for job in jobs_of(path):
                    if permissions_of(job_block(path, job)).get(permission) == "write":
                        found.add((path.name, job))
            with self.subTest(permission=permission):
                self.assertEqual(found, allowed)

    def test_the_composite_action_says_what_its_callers_need(self):
        head = PUBLISH.read_text().split("\ninputs:")[0]
        for permission in ("packages: write", "id-token: write", "attestations: write"):
            self.assertIn(permission, head)


class GuardedPathsNeedTheOwnersLabel(unittest.TestCase):
    """AG-04: a pull request that changes a guardrail or instruction file is red until the owner labels it."""

    def setUp(self):
        self.assertTrue(GUARDED.is_file(), "no .github/workflows/guarded-paths.yml")
        self.text = GUARDED.read_text()

    def test_it_runs_on_every_pull_request_and_on_label_changes(self):
        top = self.text.split("\njobs:")[0]
        self.assertRegex(top, r"(?m)^  pull_request:\n    types: \[opened, synchronize, reopened, labeled, unlabeled\]$")
        # a required check that never reports blocks every merge: no path filter, the script decides
        self.assertNotRegex(top, r"(?m)^\s+paths(-ignore)?:")
        self.assertNotIn("pull_request_target", top)
        self.assertRegex(top, r"(?m)^permissions:\n  contents: read$")

    def test_one_job_named_guarded_paths_reads_the_pull_request_and_nothing_else(self):
        self.assertEqual(list(jobs_of(GUARDED)), ["guarded-paths"])
        self.assertEqual(permissions_of(job_block(GUARDED, "guarded-paths")),
                         {"contents": "read", "pull-requests": "read"})

    def test_the_files_come_from_the_api_and_the_script_decides(self):
        block = job_block(GUARDED, "guarded-paths")
        self.assertIn('gh api --paginate "repos/$GITHUB_REPOSITORY/pulls/$PR/files"', block)
        self.assertIn("python3 -I .github/scripts/guarded_paths.py", block)
        for env in ("PR: ${{ github.event.pull_request.number }}",
                    "CHANGED_FILES: ${{ github.event.pull_request.changed_files }}",
                    "ACTION: ${{ github.event.action }}",
                    "LABEL: ${{ github.event.label.name }}",
                    "SENDER: ${{ github.event.sender.login }}",
                    "APPROVER: ${{ github.repository_owner }}"):
            self.assertIn(env, block)


class NoScriptInjection(unittest.TestCase):
    def test_no_event_text_is_expanded_inside_a_script(self):
        # script injection: event values reach the shell through env only
        for path in WORKFLOWS:
            for step in steps_of(path.read_text()):
                run = step.split("run:", 1)[1] if "run:" in step else ""
                with self.subTest(file=path.name, step=step.splitlines()[0].strip()):
                    self.assertNotIn("${{ github.event.", run)


if __name__ == "__main__":
    unittest.main()
