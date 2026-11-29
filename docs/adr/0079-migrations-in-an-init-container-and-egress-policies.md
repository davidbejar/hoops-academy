# ADR-0079: Migrations in an init container of the service's pod; outbound NetworkPolicies for every service and Keycloak

- Status: Accepted
- Date: 2026-11-29
- Related: decision 122 of 2026-11-28 (the Medium findings are fixed in the eleventh round),
  [WP151](../wp/WP151-chart-migration-job-and-egress-policies.md), findings TM-01 and TM-02 of
  [`threat-model.md`](../security/threat-model.md) (WP148), ADR-0006 (roles: `*_migrator` owns, `*_app` serves),
  ADR-0012 (Secrets created outside the chart), ADR-0052 / ADR-0055 (pdf-service and finance-service, whose policies
  already limited egress), ADR-0068 (the library chart `hoops-lib`), ADR-0076 (kind on a busy VM)

## Context
- **TM-01**: every serving pod of core, game, athlete and finance-service had its schema's migrator password in its
  environment (`*_MIGRATOR_PASSWORD`), because Flyway and the Go runner migrated at start in the serving process. The
  migrator owns the tables: a compromised process could turn `FORCE ROW LEVEL SECURITY` off, read every academy of its
  schema and delete audit rows.
- **TM-02**: the NetworkPolicies of core, game, athlete and Keycloak had `policyTypes: [Ingress]` only, so a compromised
  pod could reach the internet and every pod of the cluster. pdf-service and finance-service already limited egress
  through `hoops-lib.networkPolicy`.
- The migration must finish before the service serves, on a fresh install too, where the CloudNativePG clusters are
  part of the same release, and on every path that deploys the chart: `helm --wait` (up.sh, the cloud VM), Tilt, the
  External Secrets render (`--eso`), Reloader's rolls.

## Decision
1. **The migration runs in an init container `migrate` of the service's own pod** (`hoops-lib.deployment`, argument
   `migrate`): the same image, the service's ConfigMap, resources and security context, an `/tmp` of its own for the
   JVM. Only this container reads the `hoops-db-<schema>-migrator` Secret; the kubelet starts the service container
   only after it has exited 0. The service container gets its app role's password only and never migrates.
   - core, game, athlete: `QUARKUS_INIT_AND_EXIT=true` and `QUARKUS_FLYWAY_MIGRATE_AT_START=true` in the init
     container (Quarkus' own init-task mode: it starts, runs Flyway, and exits before the HTTP server, the broker
     client or a scheduler starts); `QUARKUS_FLYWAY_MIGRATE_AT_START=false` in the ConfigMap, which `env` cannot turn
     back on. No service code or `application.properties` changes: Quarkus reads `quarkus.flyway.password` only when it
     migrates, so the service starts without `*_MIGRATOR_PASSWORD` (measured with the built jars against a throwaway
     PostgreSQL 19, and for game also that the environment switch overrides its `%prod.` property). core's Keycloak
     admin client is created before Flyway runs and refuses to start without a client secret, so core's migration also
     reads `hoops-oidc-core-service`; game's and athlete's need nothing else. The hoops-service chart switches it with
     `migration.enabled` and `migration.secretEnv` (off by default for a service without migrations).
   - finance-service: a subcommand `finance-service migrate` (same binary, no Containerfile change) reads only
     `FINANCE_DB_URL` and the migrator's login, migrates and exits; `FINANCE_MIGRATE_AT_START=false` lets the service
     start without `FINANCE_MIGRATOR_PASSWORD`. Without the switch the service still migrates at start.
   - **The migration waits for its database** instead of exiting: Flyway retries the connection
     (`QUARKUS_FLYWAY_CONNECT_RETRIES=60`, at most 10 s apart) and `finance-service migrate` waits up to 10 minutes
     (`persistence.WaitForDatabase`). The first fresh kind install showed why: the PostgreSQL image waited 9.5 minutes
     behind the other pulls of a new node, the init containers exited into the kubelet's back-off (up to 5 minutes
     between tries) and core, game and athlete missed their 600 s progress deadline. On kind they now get
     `progressDeadlineSeconds: 900`, up.sh's helm timeout, as Keycloak did in ADR-0076; other renders keep 600 s.
2. **Rejected for the migration step**:
   - a Helm `pre-install` / `pre-upgrade` hook Job: on a fresh install it runs before the release's CNPG Cluster (and,
     with `--eso`, the release's ExternalSecrets) exist, so it has no database and no password to use;
   - a `post-install` / `post-upgrade` hook Job: Helm runs it after `--wait`, so the services would have to be Ready
     on a schema that is not migrated yet (on an upgrade, new code on the old schema); the event broker's bootstrap Job
     shows that ordering (up.sh's note);
   - a plain Job in the release with the Deployments waiting for it: the waiting needs an init container that watches
     the Job through the API (a service account token, RBAC, a `kubectl` image to pin), and a Job's pod template cannot
     change, so every upgrade needs a new Job name; Tilt renders hooks as plain objects and would not order them either.
   The init container needs none of that: no token, no RBAC, no new image, no new pin.
3. **compose stays as it is**: the services there migrate at start with both passwords (the defaults above). compose
   is the developer stack on the owner's machine, where every container already reads the one `.env`; a separate
   migration container per service would add three containers and a start-up order and protect nothing that is not
   already on that disk. quarkus:dev and the Testcontainers suites keep migrating at start too. The chart is where the
   boundary is.
4. **Egress of core, game, athlete and Keycloak through `hoops-lib.networkPolicy`**, as pdf-service and
   finance-service already had: DNS (`k8s-app: kube-dns` in `kube-system`), then pods of the namespace by label and port:
   | Workload | Egress (besides DNS) |
   | --- | --- |
   | core | `hoops-db` 5432, `keycloak` 8080, game 8082, athlete 8083, pdf-service 8084, `mailhog` 1025 (SMTP), Redpanda 9092 with events, the collector 4317 with the umbrella's collector |
   | game | `hoops-db` 5432, `keycloak` 8080, core 8081, pdf-service 8084, Redpanda, the collector |
   | athlete | `hoops-db` 5432, `keycloak` 8080, core 8081, Redpanda, the collector |
   | Keycloak | `keycloak-db` 5432, `mailhog` 1025 (the realm's `smtpServer`); no collector, no broker; no identity provider or federation is configured |
   The peers come from the code: core's `game-usage` / `athlete-usage` REST clients and `hoops.pdf.url`; game's and
   athlete's `CoreInternalClient` and reachability check, game's `hoops.pdf.url`. The targets are a map in the values
   (`networkPolicy.egress.targets`, name -> `{podLabels, port}`), so an overlay adds or removes one (`null`); anything
   outside the namespace (a real SMTP relay, a platform collector, a managed database) goes into
   `networkPolicy.egress.extra` as written NetworkPolicy rules. Ingress is unchanged. The library template gained two
   optional arguments: `scrape: false` (the Quarkus services' first ingress rule already admits the collector) and
   `labels` (Keycloak keeps its own); a workload without `egress.collector` gets no collector rule. Keycloak's chart
   now depends on `hoops-lib`.
5. Proof: `deploy/helm/tests/run.sh` (no serving container in any render names a migrator Secret or password; each
   service's init container; each egress list exactly; `egress.extra`), `deploy/kind/smoke.sh` on a fresh kind install
   (the init containers ended with 0, no serving container names a migrator credential, no database session runs as a
   `*_migrator`; an ephemeral container in the real core, game, athlete and Keycloak pods reaches its database but times
   out on the other database and on 1.1.1.1).

## Measured on kind
Fresh installs with `deploy/kind/up.sh --deploy --from-host` (2026-11-29), each on a new kind node:

| Run | VM load (1 min) | Outcome |
| --- | --- | --- |
| 1 | 24-143 (other agents' builds) | helm failed after 15 m (athlete's progress deadline); the database came up after 10.5 minutes, every pod restarted under the load; not conclusive |
| 2 | 2-5 | helm failed after 10 m: core, game, athlete `Init:CrashLoopBackOff` (6 tries): the PostgreSQL image had waited 9.5 minutes behind the node's other pulls, the init containers exited and the back-off outlasted the 600 s deadline (the cause of the wait and deadline items above) |
| 3 | 3-6 | `STATUS: deployed` after 10 m 54 s; database ready 9 m 14 s after the install began; each init container ran once (0 restarts): finance migrated 3 s after the database answered, core, game and athlete 28-29 s after (Flyway's retries, then the migrations); the services were ready 4-64 s later |

On run 3's cluster: `deploy/kind/seed-users.sh` passed and `deploy/kind/smoke.sh core game athlete` **passed, 68
checks**, among them the four init containers ended with 0, no service container names a migrator Secret or password,
no database session runs as a `*_migrator`, and the egress probes (curl in an ephemeral container of the real pod):
core, game and athlete reach `hoops-db-rw:5432`, Keycloak `keycloak-db-rw:5432`; the other database and 1.1.1.1:80 time
out for all four, while from the web pod (no egress policy) all three connect. A warm restart (the migrations already
applied, VM load 15-20) costs core's init container 17 s and finance's 1 s.

## Consequences
- A compromised service process holds only its app role (bound by RLS) and reaches only its list; the migrator's
  password is in the init container's environment for the seconds it runs. It is still referenced in the pod spec,
  so the kubelet fetches the Secret for the pod; a process in the service container cannot read another container's
  environment (no shared process namespace, no service account token). Whoever may read Secrets through the API can
  still read it; that is RBAC, outside this chart.
- Every pod start runs the migration first: one more JVM start for the Quarkus services (see the measurements), a few
  milliseconds for finance. With several replicas each runs it; Flyway's lock and finance's advisory lock serialise
  them, and a migration that is already applied is a no-op.
- A failed migration leaves the new pod in `Init:Error` / `Init:CrashLoopBackOff` while the old ReplicaSet serves;
  its log is `kubectl logs deploy/<service> -c migrate` (`docs/runbooks/release.md`).
- A new outbound call (a new peer, an external API, a real SMTP relay) needs a target or an `egress.extra` rule, or the
  connection times out; the chart tests list each workload's egress exactly, so the change is reviewed.
- TM-01 proposed extending `just db-role-check`; its script belongs to WP154 in this wave, so the property is checked
  by the chart tests and the kind smoke instead (follow-up in the WP151 handover).
