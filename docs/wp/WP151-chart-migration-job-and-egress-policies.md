# WP151 — Chart: serving pods without the migrator password; outbound network policies

Model: Opus · high. Wave 2 (2026-11-29, eleventh round): runs alongside WP152 (pins) and WP154 (agent guardrails);
you are the wave's only kind user. You own `deploy/helm/**` and `deploy/kind/**`, and in the services only what the
split of migration and serving needs (start-up configuration, the finance runner's entry point); nobody else touches
those. Depends on: WP148 (`docs/security/threat-model.md`, findings TM-01 and TM-02 with their evidence). Skills:
work-package, quarkus-hexagonal-service, go-hexagonal-service, tenant-isolation-testing, owasp-security,
test-driven-development, verification-before-completion. Worktree:
`~/code/hoops-wt/wp151-chart-migration-job-and-egress-policies`, branch
`wp151-chart-migration-job-and-egress-policies`.

Decision 122 of 2026-11-28: the Medium findings are fixed in this round. ADR-0079 is reserved for you.

## Scope
1. **TM-01** (chart): a serving pod of core, game, athlete or finance holds only its `*_app` credential. The
   migrations run as the `*_migrator` in a step of their own (a Job, a hook or an init container: choose, measure
   on kind, record in ADR-0079) that finishes before the service serves. Red first: a chart test that fails while
   a serving container's environment names a migrator secret. Compose is the developer stack: say in the ADR
   whether it follows now or stays, with the reason.
2. **TM-02** (chart): core, game, athlete and Keycloak get outbound rules through `hoops-lib` (DNS, Postgres,
   Keycloak, Redpanda, the collector, and what each one really calls: read the code), as pdf and finance have. Red
   first: chart tests; then the proof on kind that a pod cannot reach an address outside its list and that the
   smoke still passes.
3. **Docs**: ADR-0079 and its line in `docs/adr/README.md` (append at the end); the runbooks that describe the
   install; the TM-01 and TM-02 entries of `docs/security/threat-model.md`.

## Acceptance
- [ ] Red tests committed before each change
- [ ] `deploy/helm/tests/run.sh` green; `./mvnw -B -ntp -T 1C verify -Dquarkus.http.test-port=0` green if a service
      changed (fresh; totals); `just test-go` green if finance changed
- [ ] On kind, on a quiet machine (do not build while `up.sh --deploy` runs): a fresh install, `deploy/kind/smoke.sh`
      green, the serving pods' environment without a migrator secret, an outbound call outside the list refused
- [ ] `just isolation-check` and `just db-role-check` run by hand in your worktree, results in the handover
- [ ] Handover appended with what the orchestrator must do at merge time on the owner's stack, if anything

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
- **Built**
  - **TM-01**: core, game, athlete and finance-service migrate in an init container `migrate` of their own pod
    (`hoops-lib.deployment`, argument `migrate`: same image, ConfigMap, resources, security context, its own `/tmp`).
    Only it reads `hoops-db-<schema>-migrator`; the service container has its app role's password only.
    - Quarkus: `QUARKUS_INIT_AND_EXIT=true` + `QUARKUS_FLYWAY_MIGRATE_AT_START=true` in the init container,
      `QUARKUS_FLYWAY_MIGRATE_AT_START=false` in the ConfigMap (not overridable by `env`). No Java or
      `application.properties` change: measured with the built jars against a throwaway PostgreSQL 19 that the service
      starts without `*_MIGRATOR_PASSWORD` (Flyway reads its password only to migrate) and that the env switch beats
      game's `%prod.` property. core's migration also needs `hoops-oidc-core-service` (the Keycloak admin client boots
      before Flyway); game's and athlete's need nothing else. Values: `<service>.migration.{enabled, secretEnv}`.
    - finance: `finance-service migrate` (reads only `FINANCE_DB_URL` and the migrator, `config.LoadMigration`), and
      `FINANCE_MIGRATE_AT_START=false` lets the service start without `FINANCE_MIGRATOR_PASSWORD`. Defaults unchanged,
      so compose, quarkus:dev and the test suites keep migrating at start (ADR-0079 §3: compose stays).
    - The migration waits for its database (Flyway `QUARKUS_FLYWAY_CONNECT_RETRIES=60`, ≤ 10 s apart;
      `persistence.WaitForDatabase`, 10 min for finance), and on kind core, game, athlete and finance get
      `progressDeadlineSeconds: 900` (= up.sh's helm timeout, ADR-0076's rule). Found on kind run 2, see below.
  - **TM-02**: core, game, athlete and Keycloak get their NetworkPolicy from `hoops-lib.networkPolicy` with egress: DNS,
    then `networkPolicy.egress.targets` (a map, overlays add or `null` one), Redpanda with events, the collector's
    4317 with the umbrella's collector, `egress.extra` for anything outside the namespace. Lists (from the code: REST
    clients, `hoops.pdf.url`, `CoreInternalClient`, the realm): core `hoops-db`, Keycloak, game, athlete, pdf-service,
    `mailhog`; game `hoops-db`, Keycloak, core, pdf-service; athlete `hoops-db`, Keycloak, core; Keycloak `keycloak-db`,
    `mailhog` (no collector, no broker). Ingress unchanged. The library template got `scrape: false` and `labels`;
    Keycloak's chart now depends on `hoops-lib`. Chart 0.16.0 (hoops-lib 0.2.0, hoops-service 0.10.0, keycloak 0.7.0,
    pdf-service 0.3.0, finance-service 0.3.0).
  - Tests: `deploy/helm/tests/run.sh` sections "migrations apart from the serving container" and "egress of the
    services and Keycloak" (red first, commit a04ac811), the kind deadlines; three default-render checks now match
    metadata names (`^  name:`), not the new egress labels. Go: `TestServingWithoutMigrationNeedsNoMigratorPassword`,
    `TestTheMigrationNeedsOnlyTheMigratorPassword`, `TestWaitingForTheDatabaseEndsWhenItAnswersOrTheTimeIsUp` (red
    first; the last one as a failing stub, because the commit hook now compiles the worktree's Go tests).
    `deploy/kind/smoke.sh`: sections "migrations" and "egress" (ephemeral curl container in the real pods, the web pod
    as control); its probe image line moved up unchanged.
  - Docs: ADR-0079 and its index line; `docs/runbooks/release.md` (migrations and egress, `egress.extra` for a real
    SMTP relay / platform collector / managed database, the install order), `rotate-secrets.md` (who reads the
    migrator Secret); TM-01 and TM-02 rows of `docs/security/threat-model.md` (Fixed, evidence).
- **Verified** (fresh, 2026-11-29)
  - `deploy/helm/tests/run.sh`: ALL CHART TESTS PASSED, 272 ok (kubeconform and gitleaks included).
  - `just test-go`: gofmt, tidy, golangci-lint 0 issues, 15 packages ok, coverage 88.71 % module / 98.84 % domain,
    govulncheck 0 affecting.
  - Maven not run: no Java or Quarkus configuration changed (`git diff --name-only $(git merge-base main HEAD)..HEAD --
    libs services` lists only `services/finance-service`); the Quarkus side is chart-only, proven by the jar runs above
    and on kind.
  - `just test-hooks`: all passed (Python 140 OK, 1 skipped; the `*.test.sh` suites); `helm package deploy/helm/hoops`
    ok (CI's no-symlink step).
  - `just isolation-check` by hand in the worktree: 6 Java + 4 Go passed (twice: after the first Go change and at the
    end); `just db-role-check`: 13 + 2 passed (twice). The commit hook also ran the isolation check on the
    worktree for every commit after the first wave-2 hook change.
  - kind, three fresh installs (`MAVEN_ARGS=-o… deploy/kind/up.sh --deploy --from-host`, throwaway `.env` of random
    values, never printed): run 1 at VM load 24-143 (other agents' builds) failed on athlete's deadline, not
    conclusive; run 2 at load 2-5 failed after 10 m: the PostgreSQL image waited 9.5 min behind the node's other pulls,
    the init containers crash-looped into the back-off and missed 600 s (fixed by the wait and the kind deadline);
    run 3 at load 3-6: `STATUS: deployed` in 10 m 54 s, 0 init restarts, migrations 3 s (finance) / 28-29 s after the
    database answered, `seed-users.sh` ok, **`smoke.sh core game athlete`: SMOKE PASSED, 68 checks** (init containers
    exit 0, no migrator credential in a service container, no `*_migrator` session; egress: each reaches its database,
    times out on the other database and on 1.1.1.1:80; the web pod reaches all three). Warm restart: core's init 17 s,
    finance's 1 s.
  - `just docs-build`: no issues.
- **Decisions/ADRs**: ADR-0079 (init container chosen; pre-/post-install hooks and a plain Job rejected with reasons;
  compose stays; the egress lists; the wait and the kind deadline).
- **Open points / follow-ups**
  - TM-01 proposed extending `just db-role-check` to the chart; `scripts/hooks` belongs to WP154 this round, so the
    chart tests and the smoke carry the check. A follow-up can add `deploy/helm/tests/run.sh`'s "no serving container
    names a migrator credential" to that gate.
  - A fresh kind install still needs about 11 minutes on this network because a new node pulls every image one at a
    time; with a build beside it (load 30+) 15 minutes are not enough (ADR-0076 holds).
  - Real environments: a real SMTP relay, a platform collector or a managed database needs an `egress.extra` rule
    (documented in release.md); the cloud VM uses Mailpit and the chart's collector, so its render needs nothing.
- **Not run / not proven**
  - Not run: `up.sh --deploy --eso`, Tilt, the cloud install, and an upgrade from chart 0.15.0 (only fresh `--deploy`
    installs). The upgrade rolls the four services, and Keycloak and pdf-service once (chart label in their pod
    template; Keycloak is `Recreate`).
  - Allowed peers: on kind only the database was probed as an allowed target. core → game / athlete / pdf-service /
    Mailpit and Keycloak → Mailpit are rendered and chart-tested; the smoke's other sections (tokens, events, the pdf
    render from a core-labelled probe pod) passed with the policies on, but core's own calls to game/athlete usage,
    pdf-service and SMTP were not exercised.
  - The smoke sections were written after the chart change, not red first; the chart and Go tests were red first.
  - The cloud render keeps Kubernetes' 600 s progress deadline; run 2 shows a fresh node can need longer (not a
    regression: before this package the services crash-looped on the database the same way).
  - Threat model: only the TM-01 and TM-02 rows were edited; the rows and chains that still describe the old state
    (lines 97, 102, 104, 171, 221-222, 242 of `threat-model.md`) are for the docs pass.
  - `finance-service migrate` logs nothing while it waits and reports "database not reachable within 10m0s" also when
    the password is refused; the next step is one log line per failed attempt with the error class.
- **Only on GitHub**: CI's `ci` job runs `deploy/helm/tests/run.sh` and the Go gate; `e2e` runs on the compose stack,
  which this package leaves unchanged, so no GitHub job deploys the chart: the init containers and egress policies are
  proven on kind only (above).
- **At merge time on the owner's stack**: nothing. compose is unchanged (it keeps migrating at start, `.env` unchanged);
  an existing kind cluster of the owner upgrades with `up.sh --deploy` (the four services roll once). Expect merge
  conflicts with WP154 in `docs/adr/README.md` (both append a line) and possibly in `deploy/kind/smoke.sh` if WP152
  bumped the curl probe pin (the line moved up, unchanged).
