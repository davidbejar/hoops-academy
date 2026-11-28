# WP153 — CI: the Keycloak tests run, guarded paths are checked, images wait for CI and are signed

Model: Opus · high. Wave 3 (2026-11-29, eleventh round): starts after WP152 and WP154 are merged (both touch the
workflows before you) and runs alone. You own the structure of `.github/workflows/**` (jobs, triggers,
permissions), `.github/CODEOWNERS` if you add one, and the workflow tests under `scripts/tests`. Depends on: WP148
(TM-03, TM-08), WP149 (AG-01, AG-02, AG-04, AG-08), WP152, WP154. Skills: work-package, owasp-security (its
config-and-supply-chain reference), test-driven-development, verification-before-completion. Worktree:
`~/code/hoops-wt/wp153-ci-gates-and-image-signing`, branch `wp153-ci-gates-and-image-signing`.

Decisions 122 and 125 (FOLLOW-UPS). ADR-0080 is reserved for you.

## Scope
1. **AG-01, CI part**: a job runs the Keycloak-tagged tests (`-Pkeycloak-it`, the cross-tenant login tests
   among them) on every pull request and on `main`. Red first: a workflow test that fails while no job runs them.
2. **AG-02, TM-03, AG-08**: images are built and pushed only for a `main` commit whose `ci` run is green. The
   ruleset on `main` is the orchestrator's step at the end of the round: write in your handover the exact check
   names it must require, and prove each name exists on a pull request run.
3. **AG-04**: a `guarded-paths` job that fails a pull request changing a guardrail or instruction file
   (`.claude/**`, `scripts/hooks/**`, `.github/**`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `CLAUDE.md`)
   unless the pull request carries a label only the owner sets; say in the ADR what this stops and what it does
   not while agents use the owner's login (AG-05).
4. **TM-08**: the pushed images are signed with cosign (keyless, the workflow's identity) and carry a provenance
   attestation; the release runbook says how to verify one. Deploying by digest in the chart is not in this
   package: list it as an open point.
5. **Docs**: ADR-0080 and its line in `docs/adr/README.md` (append at the end); the entries of your findings in
   the two threat models; `docs/security/sast-dast.md` where it lists the jobs.

## Acceptance
- [ ] Red tests committed before each change; the workflow tests under `scripts/tests` green; `actionlint` clean
- [ ] Least privilege kept: no job gains a permission it does not use (`id-token: write` only where signing needs
      it)
- [ ] What can only be proven on GitHub (the new jobs, the signing) is listed for the orchestrator to check on
      the pull request's run
- [ ] Handover appended: the required check names, and how to verify a signature

## Working rules
- Work only in your worktree on your branch; `source scripts/env.sh` first. Do not touch `main`, do not push: the
  orchestrator opens the pull request and merges it on green CI (decision 125).
- Commit: `gitleaks protect --staged`, then a plain `git commit` with explicit paths, one at a time and not from a
  helper script (never `git add -A`, never `--no-verify`: the session refuses it). The pre-commit hooks run and may
  trim whitespace: re-add and commit again. Conventional Commits. A Claude Code hook runs a ~40 s tenant-isolation
  test before every commit (it resyncs the Podman VM clock itself); it is expected, do not try to bypass it; if it
  times out under load, retry when a build has finished. End every commit message with a `Co-Authored-By:` line
  naming the model that did the work.
- Red test first, committed before the change it proves (a chart test, a script test, a workflow test).
- Threat model: when a finding of yours is fixed, edit only that finding's row or entry in its document (status,
  the fix, the evidence); other packages edit other rows of the same file.
- Do not read `.env` or `.claude/settings.local.json`, and do not edit `.claude/settings.json`; do not stop or change
  the owner's running compose stack and remove no volume.
- If your context runs low, stop at a green commit, append a handover part (what is done, what comes next in order)
  and report; a fresh agent continues in this worktree.
- Other agents build at the same time: on a Testcontainers "localhost:2375 failed to respond" or a port clash, re-run
  that module alone with `-Dquarkus.http.test-port=0`. Maven offline: `./mvnw -o
  -Daether.remoteRepositoryFilter.prefixes=false` when the network stalls.
- Do not edit README.md, docs/HANDOVER.md, docs/wp/FOLLOW-UPS.md; notes go in this file's Handover.
- Finish per the `work-package` skill. Final report to the orchestrator: short, the detail stays in the
  handover.

## Handover
- **Built** (red tests in 01b11bc5, before every change):
  - **AG-01, CI part** (08fc6a5d): job `keycloak-it` of `ci.yml` (every pull request, every push to `main`):
    `./mvnw -B -ntp test -Pkeycloak-it` over the whole reactor (at `test`: the static gates stay `backend`'s), then
    `.github/scripts/keycloak_tests_ran.py` fails unless every class whose source carries `@Tag("keycloak")` (class or
    method, not in a comment) has a surefire report with a test that ran. Writing it found that two classes,
    `RealmBrowserSecurityTest` and `RealmTokenPolicyTest`, only name the tag in their Javadoc: the real count is 11
    classes, as the threat model says. `scripts/hooks/isolation-check.sh`'s note no longer says CI skips the test.
  - **AG-02, AG-08, TM-03** (06420d62): `images.yml` keeps its push trigger and path filter (plus the gate script) and
    gets a first job `wait-for-ci` (`contents: read`, `actions: read`): on `main` it runs
    `.github/scripts/wait_for_ci.py --sha "$GITHUB_SHA" ci.yml codeql.yml semgrep.yml`, which polls the push runs on
    `main` of the three workflows for that commit every 30 s and passes only when the newest run of each concluded
    `success` (red, cancelled, skipped: fail at once; no run after 10 min: fail; 90 min: timeout; API errors retried,
    never pass). It decides the push once (`main` and `IMAGE_REGISTRY` set); every image job `needs` it and passes
    `push: ${{ needs.wait-for-ci.result == 'success' && needs.wait-for-ci.outputs.push == 'true' }}`. A dispatch from
    another branch builds and scans without waiting and never pushes. Not `workflow_run` (ADR-0080: `github.sha` would
    be the branch head, so tag, certificate and provenance could name the wrong commit). `e2e` is not waited for.
  - **TM-08** (06420d62): `image-publish` exposes the pushed `name` and `digest` (step id `push`), then signs
    `"$IMAGE_NAME@$DIGEST"` with `cosign sign --yes`, keyless, from
    `ghcr.io/sigstore/cosign/cosign:v3.1.4@sha256:0f06…`
    (multi-arch index amd64/arm64 checked with skopeo; new `bump_pins.py` entry `cosign`, added at the end of `PINS`
    only), as a container like ORAS (`--user 0`, the auth file as a Docker config directory, only the two
    `ACTIONS_ID_TOKEN_REQUEST_*` variables passed in), and writes a SLSA build provenance attestation with
    `actions/attest@1e69f48a…` (v4.2.2; `attest-build-provenance` is a wrapper of it since v4) into the repository's
    attestation store (not pushed to the registry). The four image jobs gain `id-token: write` and
    `attestations: write`; a test fails if any other job holds them (only Pages' deploy has `id-token`).
  - **AG-04** (cff1d2ef): `.github/workflows/guarded-paths.yml`, job `guarded-paths`, on `pull_request` `[opened,
    synchronize, reopened, labeled, unlabeled]`, no path filter, `contents: read` + `pull-requests: read`. It lists the
    files through `gh api --paginate repos/…/pulls/N/files` (renames by their old name too; fewer than the event's
    `changed_files` fails closed) and `.github/scripts/guarded_paths.py` fails on `.claude/**`, `scripts/hooks/**`,
    `.github/**`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `.mcp.json` or any `CLAUDE.md` (nested `.claude/` too),
    except on the run of a `labeled` event for **`guardrails-approved`** whose sender is the repository owner. Any
    later run (push, rebase, other label change) is red until the owner removes and adds the label. Event values reach
    the shell through `env:` only (a test checks every workflow for `${{ github.event.` inside a `run:`).
  - **Docs** (6c77b9ef): ADR-0080 and its index line (appended); status entries for AG-01, AG-02, AG-04, AG-08
    (`agentic-threat-model.md`) and the TM-03, TM-08 rows (`threat-model.md`); three rows in `sast-dast.md`'s table;
    `release.md` section 3 "Signature and provenance" with the verify commands.
- **Verified** (2026-11-29, in this worktree):
  - `python3 -I -m unittest discover -s scripts/tests`: 246 tests OK (1 skipped, the online multi-arch check); new:
    `test_ci_gates.py` (23), `test_guarded_paths.py` (15), `test_wait_for_ci.py` (12), `test_keycloak_tests_ran.py` (7);
    all red before their change (red commit: `test_ci_gates.py` 25 failures and 6 errors counting subtests, the other
    three could not import their script).
  - `actionlint` 1.7.12: clean (it shellchecks the `run:` blocks); the four `*.test.sh` of the `scripts` job: exit 0.
  - `./mvnw -B -ntp test -Pkeycloak-it` (whole reactor, Podman): BUILD SUCCESS in 22:38 min under load (other agents
    building), 43 tests in 11 classes, 0 failures; then `python3 -I .github/scripts/keycloak_tests_ran.py`:
    "11 classes, 43 tests ran", exit 0 (before the comment fix it reported the two Javadoc-only classes, exit 1).
  - The cosign invocation of the action against a throwaway local registry with htpasswd auth (key-based instead of
    keyless, `--use-signing-config=false --tlog-upload=false`): the copied podman auth file works as `DOCKER_CONFIG`
    (without it: `UNAUTHORIZED`), `cosign verify` passes, and after `scripts/sbom.sh attach` plus the signature, ORAS
    `discover` lists both the CycloneDX referrer and the sigstore bundle. Registry and test images removed afterwards.
  - `just docs-build`: "No issues found".
  - PR 26's `semgrep` was red on `use-defused-xml-parse` (`xml.etree` in `keycloak_tests_ran.py`): the checker now reads
    only the root `<testsuite>` start tag with regexes and fails a truncated or malformed report (red test 7240548f).
    The semgrep job locally (podman, pinned rulesets, scan, gate): "error=26, warning=1 | accepted in baseline: 26 of
    26", exit 0; no finding under `.github/scripts`; no baseline entry added.
  - The commit hook's isolation check: green on every commit; once (the handover commit) its first try failed on a
    Postgres Testcontainer start timeout under load (other agents' builds), the retry passed.
  - `just test` (fresh, after the last code commit): exit 0 in 1310 s. Maven `verify` (unit, integration, arch, RLS
    suites, coverage gates): 0 failures, 0 errors in the surefire reports (3837 tests counted, 32 skipped); pdf-service
    rustfmt, clippy, 105 tests, coverage 95.72 % lines (domain 99.80 %), cargo deny; finance-service gofmt, tidy,
    golangci-lint, tests, coverage 88.68 % (domain 98.84 %), govulncheck "No vulnerabilities found".
- **Proven only after merge** (a pull request does not run `images.yml`): the gate, the signature and the
  attestation. The orchestrator checks the first `images` run on `main` after the merge (it starts with the push, its
  `wait-for-ci` job finishes after `ci`, `codeql` and `semgrep`; then the four image jobs). The merge commit touches
  `.github/actions/image-publish/**` and `images.yml`, so the push triggers it. Verify on `core-service` (the `pdf`
  job may still be red from the distroless CVE that `fix-distroless-digests` handles); the digest comes from the tag,
  which is the 40-character commit SHA of the head of that push:
  ```bash
  repo=davidbejar/hoops-academy sha=<head commit of the push to main>
  digest=$(podman run --rm quay.io/skopeo/stable:v1.20.0 inspect --format '{{.Digest}}' \
    "docker://ghcr.io/$repo/core-service:$sha")
  img=ghcr.io/$repo/core-service@$digest
  podman run --rm ghcr.io/sigstore/cosign/cosign:v3.1.4 verify "$img" \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com \
    --certificate-identity "https://github.com/$repo/.github/workflows/images.yml@refs/heads/main"
  gh attestation verify "oci://$img" --repo "$repo" \
    --signer-workflow "$repo/.github/workflows/images.yml" --source-ref refs/heads/main
  ```
  (private ghcr packages: `podman login ghcr.io` and mount the auth file as in `docs/runbooks/release.md`). Also check
  in that run: `wait-for-ci` logs `success` for the three workflows before any image job starts. What can be proven on
  this pull request: `keycloak-it` and `guarded-paths` appear and report, and after the owner's label
  `gh pr checks` shows `guarded-paths` as pass (the run of the `labeled` event supersedes the red runs before it: the
  flow rests on that).
- **The label is the last step before the merge.** Any event after it (a push, the rebase this branch needs once
  `fix-distroless-digests` lands, since both touch `scripts/bump_pins.py`, another label) runs `guarded-paths` again
  and it is red until the owner removes and adds `guardrails-approved`. So: rebase, wait for the other checks, then the
  owner labels, then the rebase merge.
- **Keyless signing inside the container**: the local run used a key. cosign v3.1.4's GitHub provider
  (`pkg/providers/github/github.go` at the tag) is enabled by, and reads, only `ACTIONS_ID_TOKEN_REQUEST_TOKEN` and
  `ACTIONS_ID_TOKEN_REQUEST_URL`, the two variables the step passes in; Fulcio, Rekor and the TUF root are reached over
  the runner's network. Still proven only by the first run on `main`.
- **This pull request is red until the owner labels it**: it changes `.github/**` and `scripts/hooks/**`, so
  `guarded-paths` fails until the owner sets the label `guardrails-approved` (after the last push). The label does not
  exist yet: creating it (`gh label create guardrails-approved`) and setting it are repository writes for the owner or
  orchestrator, not done here. The first `guarded-paths` run on the PR (event `opened`) is red by design; it proves the
  check reports.
- **Required checks for the ruleset on `main`** (names as `gh pr checks` prints them; all run on every pull request,
  no path filters): `secrets-scan`, `backend`, `keycloak-it` (new), `rust`, `go`, `scripts`, `model-diagrams`,
  `docs-site`, `flutter`, `web-browser`, `helm-chart-tests`, `tofu-check`, `dependency-check`, `trivy-fs`,
  `zap-baseline` (workflow `ci`); `analyze (java-kotlin, manual)`, `analyze (rust, none)`, `analyze (go, manual)`
  (`codeql`); `semgrep` (`semgrep`); `journeys` (`e2e`); `guarded-paths` (new, its own workflow). All except the two new
  ones were seen passing on PR 24 and on the Dependabot PR 22 (Dependabot has its own `NVD_API_KEY`). Choose GitHub
  Actions as the source of each required check, so a commit status from elsewhere cannot satisfy it. `CodeQL` and
  `Semgrep OSS` in the list are code-scanning results, not jobs: require them, if at all, with the ruleset's code
  scanning rule, not as status checks. **Must not be required** (push or schedule only, path filters): the jobs of
  `images.yml` (`wait-for-ci`, `service (core-service)` …, `web`, `pdf`, `finance`), of `pages.yml` (`build`,
  `deploy`), `bump-pins.yml` and `mutation.yml`.
- **Decisions/ADRs**: ADR-0080 (gate job instead of `workflow_run`; keyless cosign as a container plus `actions/attest`,
  attestation in GitHub's store; `guarded-paths` on `pull_request` with an owner-sent label event that a later run
  revokes; what it does not stop under AG-05).
- **Open points**:
  - Deploying by digest and verifying the signature before a deploy (decision 129; the chart half of TM-08): the
    `hoops-lib` image helper renders `repository:tag`; it would need a `digest` value per image, and
    `deploy/cloud/install.sh` would resolve the digest of the commit's tag and run `cosign verify` (identity as above)
    before `helm upgrade`. WP151 owns `deploy/helm/**`; not touched here.
  - `guarded-paths` to `pull_request_target` once it is on `main` (the base branch's copy judges; a one-line trigger
    change, itself a guarded change), and CODEOWNERS with the owner's required review once agents have their own
    credential (AG-05, decision 126).
  - The hook does not ask before `gh pr edit --add-label` / `gh label create` (ADR-0078's `ASK_RULES`): an agent with
    the owner's login can set `guardrails-approved` itself. A rule for that label belongs to the hook (WP154's area).
  - Every Dependabot GitHub Actions PR and every `bump-pins` PR that moves a pin under `.github/` (Trivy, cosign) now
    needs the label; `docs/runbooks/release.md` section 6 and the `wp-round` merge steps could say so (not edited:
    `.claude/**` is a guarded path of its own and the skill is the orchestrator's).
  - The SBOM referrers stay unsigned (`actions/attest` with `sbom-path`, or `cosign attest --type cyclonedx`).
  - `threat-model.md`'s "hijacked GitHub Action" row (not a finding row of this package) still lists the write scopes
    of `images.yml` as `packages: write` only; it now also has `id-token: write` and `attestations: write` in the four
    image jobs. For the docs pass.
  - `wait-for-ci` holds a runner while it polls (free for a public repository); an images run for a commit whose CI was
    re-run to green must itself be re-run.
