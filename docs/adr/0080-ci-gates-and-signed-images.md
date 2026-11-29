# ADR-0080: CI gates: the Keycloak tests run, guarded paths need the owner's label, images wait for green CI and are signed

- Status: Accepted
- Date: 2026-11-29
- Related: decisions 122, 125 and 129 of 2026-11-29 (`docs/wp/FOLLOW-UPS.md`, eleventh round),
  [WP153](../wp/WP153-ci-gates-and-image-signing.md); findings AG-01, AG-02, AG-04, AG-08 of
  [`agentic-threat-model.md`](../security/agentic-threat-model.md) and TM-03, TM-08 of
  [`threat-model.md`](../security/threat-model.md); ADR-0043 (SBOMs), ADR-0078 (agent guardrails, the pull request
  flow), [`release.md`](../runbooks/release.md) (verifying an image)

## Context
From wave 2 of the eleventh round every package lands through a pull request that is merged on green checks, and at
the end of the round a ruleset on `main` requires those checks (decision 125). Four gaps made "green" mean less than it
looked. `verify` excludes the tests tagged `keycloak` (root `pom.xml`), so the cross-tenant login through a real
Keycloak and ten other classes ran only in the local commit hook or by hand (AG-01). `images.yml` built and pushed to
ghcr.io on every push to `main` without waiting for `ci`, `codeql` or `semgrep` (AG-02, AG-08, TM-03). A change to a
guardrail or an instruction file (the hook, the gates, the workflows, the gitleaks and pre-commit configuration,
`CLAUDE.md`, the skills) travelled in an ordinary commit with nothing that made it stand out (AG-04). And a pushed image
carried neither a signature nor provenance, so nothing could tell a digest built here from one pushed by someone holding
a registry login (TM-08).

## Decision
1. **`keycloak-it` job in `ci.yml`** (every pull request and every push to `main`): `./mvnw -B -ntp test -Pkeycloak-it`
   over the whole reactor, so a tagged test of any module runs; at `test`, so SpotBugs, PMD, CPD and the coverage gate
   stay the `backend` job's. A second step, `.github/scripts/keycloak_tests_ran.py`, finds every test class whose source
   carries `@Tag("keycloak")` (class or method, `services/*` and `libs/*`) and fails unless each has a surefire report
   with at least one test that ran: a profile or tag change that selects nothing would otherwise be green. Testcontainers
   uses the runner's Docker, as in `backend`.
2. **Images after green CI** (`images.yml`). The trigger stays the push to `main` (with its path filter) and dispatch. A
   first job `wait-for-ci` (`actions: read` only) runs `.github/scripts/wait_for_ci.py` on `main`: it polls the push
   runs on `main` of `ci.yml`, `codeql.yml` and `semgrep.yml` for `github.sha` and passes only when the newest run of
   each concluded `success`; a red, cancelled or skipped run fails at once, a workflow with no run after 10 minutes
   fails, the whole wait times out after 90 minutes, API errors are retried and never pass. Every image job `needs` it,
   so nothing is built, scanned or pushed for a red or unfinished commit, and the push input is
   `needs.wait-for-ci.result == 'success' && needs.wait-for-ci.outputs.push == 'true'` (main and `IMAGE_REGISTRY` set),
   decided once in the gate. A dispatch from another branch builds and scans without waiting and never pushes. After a
   red run is fixed by a re-run, `images` is re-run (or dispatched on `main`): the gate reads the newest attempt.
3. **Signed images with provenance** (`.github/actions/image-publish`). After the push and the SBOM referrers, two
   steps run on the pushed **digest** (never a tag): `cosign sign --yes` from `ghcr.io/sigstore/cosign/cosign:v3.1.4`
   pinned by digest (a `bump_pins.py` entry `cosign`), keyless: the job's GitHub OIDC token gets a short-lived Fulcio
   certificate for the identity `https://github.com/<owner>/<repo>/.github/workflows/images.yml@refs/heads/main`, the
   signature is stored as an OCI referrer of the digest (beside the SBOMs) and logged in the public Rekor log; and
   `actions/attest` (v4.2.2, by commit SHA) writes a SLSA build provenance attestation for the digest into the
   repository's attestation store (not pushed to the registry: that would need the registry login inside the action and
   `artifact-metadata: write`). The four image jobs gain `id-token: write` and `attestations: write`; no other job holds
   them except the Pages deploy's `id-token` (`scripts/tests/test_ci_gates.py` fails on any other). cosign runs as a
   container like ORAS (`--user 0`: rootless Podman maps the container's root to the runner's user, which can read the
   0600 registry auth file; the auth file is handed over as a Docker config directory). The verify commands are in
   `docs/runbooks/release.md`.
4. **`guarded-paths`**, a workflow of its own (`.github/workflows/guarded-paths.yml`, `pull_request` with `opened`,
   `synchronize`, `reopened`, `labeled`, `unlabeled`; no path filter, so it reports on every pull request; `contents:
   read` and `pull-requests: read`). It lists the pull request's files through the API (renames by their old name too;
   a list shorter than the pull request's `changed_files` fails closed) and `.github/scripts/guarded_paths.py` fails when
   one is under `.claude/**`, `scripts/hooks/**`, `.github/**`, or is `.gitleaks.toml`, `.pre-commit-config.yaml`,
   `.mcp.json` or a `CLAUDE.md` (a nested `.claude/` or `CLAUDE.md` too: Claude Code loads them), unless the run is the
   one of a `labeled` event for the label **`guardrails-approved`** whose sender is the repository owner. The label
   approves the head it is set on: any later run (a push, a rebase, another label change) is red until the owner removes
   and adds the label again. The changed files are listed in the run summary.
5. **Required checks**: the names the ruleset requires are listed in WP153's handover; the jobs of `images.yml` and
   `pages.yml` run on push only (path filters) and must never be required.

## Consequences
- What `guarded-paths` stops: a guardrail or instruction change that reaches `main` unnoticed, by mistake or in a
  package that should not have touched those paths; once the ruleset requires it, an agent cannot merge such a change by
  a green CI alone. What it does not stop, while agents use the owner's login (AG-05): an agent that sets the label
  itself (the event's sender is then the owner's login) — the WP154 hook does not ask before `gh pr edit --add-label` (since 2026-11-29 it asks, rule `gh-guardrails-label`,
  ADR-0078 amendment; it reads command text only);
  and, because `pull_request` runs the pull request's own copy of the workflow and script, a pull request that rewrites
  the check it is judged by (that rewrite is a guarded change, but the rewritten check passes it). It is a tripwire that
  makes these changes visible; it becomes a control with a separate agent credential (decision 126) and, then, either
  `pull_request_target` (the base branch's copy judges) or CODEOWNERS with the owner's required review.
- Every Dependabot pull request for GitHub Actions, every `bump-pins` pull request that moves a pin under `.github/`,
  and every work package that edits a workflow, a skill or `CLAUDE.md` (this one included) is red until the owner labels
  it. That is the point: those are the changes that steer CI and agents. The label has to exist in the repository.
- A `main` commit now becomes an image 15 to 25 minutes later (the longest of `ci`, `codeql`, `semgrep` plus the
  builds); the gate job holds a runner while it polls (free for a public repository).
- `e2e` is not waited for: it is a required check on the pull request, and a flaky journey would hold every image.
- A deployment does not yet check the signature or pull by digest: the chart deploys by tag (`hoops-lib`
  `_helpers.tpl`), and `deploy/cloud/install.sh` resolves no digest. Deploying by digest and verifying the signature
  before it is an open point (decision 129), outside this package (WP151 owns the chart).
- The signature, the attestation and the gate are proven only by the first push to `main` after the merge: a pull
  request run does not run `images.yml`.

## Alternatives considered
- **`workflow_run` on a completed `ci`**: rejected. Under `workflow_run` the run's `github.sha` is the default branch's
  head, not the commit `ci` checked, so the tag, the signature certificate and the provenance would name the wrong
  commit when two pushes are close; the path filter is lost; and `workflow_run` cannot wait for three workflows at once.
- **`pull_request_target` for `guarded-paths`**: stronger (the base branch's copy judges, a pull request cannot rewrite
  it), but the check would not exist on the pull request that introduces it, so its name could not be proven before the
  ruleset requires it. Kept as the follow-up once the workflow is on `main`.
- **Only the label, without the sender and without re-approval after a push**: rejected; anyone with triage rights
  sets labels, and a label set before a later push would approve commits the owner never saw.
- **CODEOWNERS with required review now**: the pull requests are opened with the owner's own login, and GitHub does not
  let an author approve their own pull request, so the ruleset could never be satisfied until agents have their own
  credential (AG-05).
- **cosign through `sigstore/cosign-installer`**: another third-party action to pin and trust; the container image by
  digest follows the ORAS pattern and the weekly bump.
- **`actions/attest-build-provenance`**: since v4 a wrapper of `actions/attest`; the action itself is used.
- **Waiting for `e2e` too**: see Consequences.
