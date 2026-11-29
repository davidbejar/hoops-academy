# Architecture overview

Hoops Academy is a multitenant platform for basketball academies: roster and age-category eligibility, offline-first live
match statistics, training and attendance, athlete health and fitness. The full plan is `PLAN.md`; decisions are in
`adr/`. This page is the map. Diagrams are Mermaid (rendered by GitHub and most Markdown viewers). The entity and class
diagrams of each service are on their own pages, listed in [section 10](#10-domain-model).

## 1. System context
```mermaid
flowchart LR
  subgraph Users
    VI["Visitor<br/>(landing page)"]
  SA["Super admin"]
    AD["Administrator"]
    CO["Coach / Assistant"]
    PA["Parent"]
    PL["Player"]
  end
  APP["Hoops Academy<br/>Flutter Web PWA + 5 services"]
  KC["Keycloak<br/>authentication only"]
  MAIL["SMTP<br/>MailHog locally"]
  SA & AD & CO & PA & PL -->|"HTTPS, mobile-first"| APP
  VI -->|"academy request (anonymous)"| APP
  APP -->|"OIDC, PKCE"| KC
  APP -->|"Admin API: create users, temporary passwords"| KC
  KC -->|"password reset e-mails"| MAIL
  APP -->|"sign-up decision e-mails (core)"| MAIL
  APP -. "traces, logs, metrics, OTLP" .-> OTEL["OpenTelemetry collector<br/>Grafana LGTM on kind and compose,<br/>else the environment's backend"]
```

## 2. Containers and services
```mermaid
flowchart TB
  B["Browser: Flutter Web PWA<br/>Drift/IndexedDB outbox, caching service worker"]
  N["nginx (compose) / Envoy Gateway (kind, Helm)<br/>routing, rate limits, security headers"]
  KC["Keycloak 26<br/>realm academy"]
  CORE["core-service :8081<br/>tenancy, identity, roster, eligibility,<br/>approvals, platform, usage, audit"]
  GAME["game-service :8082<br/>matches, event ingest, projections"]
  ATH["athlete-service :8083<br/>training, attendance, plans, health, norms"]
  FIN["finance-service :8085 (Go)<br/>fee plans, dues, payments, expenses, balance"]
  PDF["pdf-service :8084 (Rust)<br/>stateless: roster and match sheet PDFs"]
  PG[("PostgreSQL 19, one database hoops<br/>schemas core, billing, game, athlete, finance")]
  KCDB[("database keycloak")]
  RP[("Redpanda<br/>topics core.*")]
  OT["OpenTelemetry collector<br/>(chart, global.observability.enabled)"]
  LGTM["Grafana LGTM<br/>(kind, compose profile)"]
  B --> N
  N -->|"/auth"| KC
  N -->|"/api/core, /platform"| CORE
  N -->|"/api/game"| GAME
  N -->|"/api/athlete"| ATH
  N -->|"/api/finance"| FIN
  N -. "/internal blocked: 403" .-> N
  GAME -. "rest fallback: /internal/authz, roster (30 s cache)" .-> CORE
  ATH -. "rest fallback: /internal/authz, roster (30 s cache)" .-> CORE
  CORE -->|"/internal/usage"| GAME
  CORE -->|"/internal/usage"| ATH
  CORE -->|"/internal/pdf/team-roster"| PDF
  GAME -->|"/internal/pdf/match-sheet"| PDF
  CORE --> PG
  GAME --> PG
  ATH --> PG
  FIN --> PG
  KC --> KCDB
  CORE -->|"Admin API"| KC
  CORE -->|"outbox publisher"| RP
  RP -->|"roster events into the replicas (default source)"| GAME
  RP -->|"roster events into the replicas (default source)"| ATH
  RP -->|"tenant, person and roster events into its replica"| FIN
  CORE & GAME & ATH & FIN & PDF -. "OTLP traces, logs" .-> OT
  N -. "edge spans (Envoy)" .-> OT
  OT -. "traces, logs, metrics" .-> LGTM
```
Since 2026-11-10 (decision 66, WP98, WP100) game and athlete read the roster and the authorisation context from their
own replicas, fed by core's events (section 5): `hoops.roster.source=replica` is the default in the services, in compose
and in the chart wherever `events.enabled` is on. The dotted REST arrows to core's `/internal` are the fallback
(`GAME_ROSTER_SOURCE` / `ATHLETE_ROSTER_SOURCE=rest`, and the chart without events); `just events-drift` compares core's
rows with both replicas. Dotted arrows to the collector exist only in the chart with `global.observability.enabled`
and in the compose profile `observability` (section 12). pdf-service has no route at the gateway: only core and game
call it, with their own service tokens (section 14).
Locally: `podman compose` (Postgres, Keycloak, MailHog, Redpanda on :19092 without auth, nginx on :8080) plus the three
Quarkus services on the host; pdf-service (:8084, profile `pdf`), finance-service (:8085, profile `finance`) and the
collector with one Grafana LGTM container (profile `observability`, Grafana on 127.0.0.1:3000) run in compose
(`just pdf-up`, `just finance-up`, `just observability-up`; `just services-up` starts the first two with the jars). On
kind: Helm umbrella chart `hoops` (0.16.0, sub-charts `pdf` and `finance` since 0.11.0 / 0.12.0; since 0.14.0 the service sub-charts are built from the library chart `hoops-lib`, ADR-0068, and `global.quarkusEnv` carries the CORS allow-list and the realm URL once for the three Quarkus services; since 0.16.0 core, game, athlete and finance migrate in an init container `migrate` that alone holds the migrator password, and core, game, athlete and Keycloak have egress policies, ADR-0079), CloudNativePG clusters, Keycloak, Mailpit (Service
`mailhog`, also core's SMTP server since chart 0.10.0), Envoy Gateway v1.10.0 (Gateway API, ADR-0031) on :8090 with its rate limit service and the chart's in-memory
`ratelimit-redis` (global rate limits with per-minute and per-second rules; Redis ACL user `ratelimit`, ADR-0033 and
its amendment), and one Redpanda node behind `events.enabled` (section 5) (`runbooks/kind.md`). Secrets come from
`.env` through `deploy/kind/secrets.sh`, or from the External Secrets Operator when `externalSecrets.enabled` is set
(`ExternalSecret`s against a `ClusterSecretStore`; kind: `up.sh --eso` with a Kubernetes-provider store; ADR-0012
amendment); with `global.reloader.enabled` a Stakater Reloader controller (installed by `up.sh`, namespaced) rolls every
workload that reads a rotated Secret (ADR-0012 amendment WP87); with `global.observability.enabled` an OpenTelemetry
collector receives the services' traces and logs and Envoy's edge spans and scrapes their metrics, and sends all three
to one Grafana LGTM pod on kind (24 h retention, anonymous Viewer; the cloud values keep the in-memory Jaeger; ADR-0046
and its WP120 amendment). A `web` image (nginx-unprivileged) serves the PWA there; its anonymous root is a public landing page (es/en/id,
language switch in the header, screenshots per locale) with sign-in and the academy request form (section 7). Without any backend the web app runs in demo mode
(`--dart-define=HOOPS_MOCK_API=true`): an in-process mock serves `/api/core`, `/api/game`, `/api/athlete`,
`/api/finance` and `/platform` through the generated clients (and a tiny PDF for the two PDF operations), so every screen is reachable (the demo user is a super admin unless
`HOOPS_MOCK_SUPER_ADMIN=false`). The mocks share one roster per academy (the core mock owns teams,
players and guardian links; the athlete and game mocks read it) and filter by role per the authz matrix
(`lib/core/mock/mock_authz.dart`; `HOOPS_MOCK_ROLES` switches roles in the demo academy). The same mock, started empty
and seeded per test, is the backend of every widget and provider test (ADR-0070, WP138), and `tool/verify_no_mock.dart`
keeps it out of a release build. The web code is formatted
with `dart format` (80 columns, generated packages excluded; `just web-format-check` runs in CI). Every screen is
built from one design system (ADR-0040): tokens in `lib/core/design/` (`HoopsColors` light and dark, spacing, radii,
type), a token-mapped Material 3 theme in `lib/app/theme.dart` and the shared kit `lib/core/ui/kit.dart` (`PageBody`,
`PageHeader`, `SectionCard`, `ListRow`, `StatusChip`, `StatTile`, `EmptyState`, action sheets); the rules and the
checklist for new screens are in `apps/web/README.md` "Design system". The user picks light, dark or system (the
default) in the menu behind the avatar, next to the language; both are remembered per browser (WP105).

In the cloud (written, **not yet applied**; WP104, ADR-0050): OpenTofu (`infra/tofu`) owns only the outer layer, one
k3s VM on Alibaba Cloud, Jakarta (VPC, a security group with SSH and the Kubernetes API from `admin_cidrs` only and 80 /
443 public, a key pair, `ecs.g7.large`, an EIP with an sslip.io wildcard name, local state encrypted from a
passphrase); cloud-init installs a pinned k3s with Traefik off and ServiceLB on. Everything inside is Helm, as on kind:
`deploy/cloud/install.sh` installs Reloader, Envoy Gateway, CNPG, a self-signed certificate and the chart with
`values-cloud.yaml` (images from ghcr.io, pdf-service and finance-service on, HTTPS, Envoy as a `LoadBalancer`,
`local-path` storage), so no application
secret enters the OpenTofu state. Proof so far: `just tofu-check` (`tofu test` against a mocked provider) and a render
snapshot; the steps are in `runbooks/cloud.md`.

## 3. Request flow: tenant header and row-level security
```mermaid
sequenceDiagram
  participant W as Web app
  participant X as nginx / gateway
  participant S as Service (e.g. game)
  participant C as core-service
  participant D as PostgreSQL
  W->>X: GET /api/game/matches (Authorization, X-Tenant-Id)
  X->>S: forward
  S->>S: validate JWT (sub required, else 401)
  alt replica (default since 2026-11-10)
    S->>D: authz context from the roster replica (game.*_ref)
  else rest (fallback)
    S->>C: GET /internal/authz/{tenant}/{sub} (service token, cached 30 s)
    C-->>S: roles, staffTeamIds, linkedPlayerIds, ownPlayerId, timezone
  end
  Note over S: not a member of the tenant gives 404, never 403
  S->>S: @RequiresTenantRole + fine-grained Authz checks
  S->>D: BEGIN, then select set_config('app.tenant_id', tenant, true)
  S->>D: query as non-owner role game_app, Hibernate filters tenant_id
  D-->>S: rows visible by policy on app.current_tenant()
  S-->>W: 200 JSON or Problem+JSON
```
Two independent isolation layers (ADR-0006, ADR-0011): Hibernate discriminator filter and Postgres RLS (`ENABLE` + `FORCE`)
whose function `app.current_tenant()` raises when the variable is unset, so a forgotten tenant is a loud error. `/me` and
`/platform/**` carry no tenant header (the one anonymous operation is `POST /platform/academy-requests`, ADR-0044);
`/internal/**` requires the `service` role and is blocked at the proxy. Every refusal on this path (no token, invalid
token, not a member, tenant mismatch, missing role, fine-grained check) writes one structured `hoops.security` event
and counts `hoops_authz_denied_total{kind}` (ADR-0043). **Past seasons** (ADR-0042): the authz context also carries
`historicStaffTeamIds`; a team whose season has ended is readable by its former staff and admins, and every write on it
answers 409 `SEASON_ENDED` (match events recorded after the season's last day are REJECTED).

## 4. Live match with offline sync
```mermaid
sequenceDiagram
  participant U as Scorer (coach or parent)
  participant L as Local store (Drift, IndexedDB)
  participant SW as SyncWorker
  participant G as game-service
  U->>L: tap action: write event (UUIDv7 id, deviceId, clientSeq) as PENDING
  L-->>U: local projection updates the box score at once
  Note over SW: triggers: connectivity back, app resume, sign-in, 15 s while a match is open
  SW->>L: read PENDING events of this person, in clientSeq order (max 500)
  SW->>G: POST /matches/{id}/events:batch {events}
  G->>G: per event: schema, duplicate, cancelled, authorization, sequence
  G->>G: lock match row, store, re-project box score
  G-->>SW: ACCEPTED / DUPLICATE (same serverSeq) / REJECTED reason
  SW->>L: mark results, REJECTED stays visible until discarded
  SW->>G: GET /matches/{id}/events?after=maxServerSeq
  G-->>SW: other scorers' events
  SW->>L: merge feed with own events, recompute projection
  Note over SW: failure or 401 returns events to PENDING, backoff 1 to 60 s, 401 pauses until sign-in
```
Idempotency key is the client event id; `(match, deviceId, clientSeq)` is unique. The server validates schema and
authorization only, never game consistency; contradictions become projection warnings that staff fix with VOID
(ADR-0014). The Dart projector mirrors the Java one and both pass the same vectors (`libs/contracts/vectors`).

## 5. Roster events and replicas (the default roster source since 2026-11-10)
```mermaid
flowchart LR
  UC["core use case<br/>(roster write)"] -->|"same transaction"| OB[("core.outbox<br/>topic, seq")]
  OB --> PUB["OutboxPublisherJob<br/>FOR UPDATE SKIP LOCKED, 1 s"]
  PUB -->|"key tenant:aggregate,<br/>state of the aggregate"| T["Redpanda topics core.person, player, team,<br/>team-player, team-staff, guardian-link, tenant<br/>(1 partition, compacted)"]
  T --> GC["game consumer<br/>group game-service.roster"]
  T --> AC["athlete consumer<br/>group athlete-service.roster"]
  GC --> GR[("game.*_ref<br/>applied_event, parked_event")]
  AC --> AR[("athlete.*_ref<br/>applied_event, parked_event")]
  GR --> GP{"hoops.roster.source"}
  AR --> AP{"hoops.roster.source"}
  GP -->|"replica (default)"| GRP["RosterPort + authz context<br/>from the replica"]
  GP -.->|"rest (fallback)"| REST["REST to core /internal<br/>(30 s cache)"]
  AP -->|"replica (default)"| ARP["RosterPort + authz context<br/>from the replica"]
  AP -.->|"rest (fallback)"| REST
  GR & AR -. "just events-drift" .-> DR["drift check against<br/>core's rows"]
```
- **Producer (ADR-0008 amendment, WP67).** Every roster change appends its aggregate's full current state to
  `core.outbox` in the writer's transaction; a scheduled publisher sends pending rows in outbox order per aggregate
  (row locks + a head-of-line rule, no cluster lock), at least once, with a tombstone after `.removed`. A broker outage
  leaves the API working and the publisher's readiness `UP` with state `DEGRADED`; after consecutive failed sends the
  publisher replaces its `KafkaProducer`, so it recovers by itself when its broker user appears late (WP81). Every
  aggregate has a `.removed` event; `POST /platform/events/backfill` (`just events-backfill`) appends one `.changed` per
  aggregate older than the publisher. Event contracts: `libs/contracts/events/core.<aggregate>.schema.json`.
- **Broker (ADR-0036, WP66).** One Redpanda node, topics `core.<aggregate>`, key `<tenant id>:<aggregate id>`,
  compacted (replay from the start rebuilds a replica). In the chart: SASL/SCRAM user per service, prefixed ACLs, a
  NetworkPolicy, a bootstrap Job.
- **Replicas (ADR-0037, WP68, WP69).** game and athlete apply each event in the event's tenant (RLS tenant tables),
  skip known `eventId`s, never let an older `occurredAt` win, keep removals soft and park invalid records in a
  write-only table. `hoops.roster.source=replica|rest` (default `replica` since the flip of 2026-11-10, ADR-0037
  amendment, WP98; the test profile pins `rest`) selects both the `RosterPort` and the authorisation context resolver;
  the consumer runs in both modes, so a rollback to `rest` keeps the replica filled. Both consumers poll every 100 ms
  (a replica typically lags core by 1–2 s; the e2e journeys wait for it after a roster change). A consumer that
  exhausts its retries turns the pod's health DOWN. Removals are soft (identity kept, state nulled, reads treat the row
  as absent; a tenant removal is marked, not cascaded); a nightly retention job per service prunes `applied_event`
  after 7 days and `parked_event` rows 30 days after an operator's inspection mark, walking the tenants of the global
  `replica_tenant` (ADR-0037 amendment WP82).
- **One pipeline, one rule (ADR-0062, ADR-0066; WP130, WP134).** The envelope decoder (schemas from the contracts jar),
  the consumer loop, the meters, the history and parking stores and the retention run are one implementation in
  `com.hoopsacademy.common.replica`; each service keeps only its payload mapper, its appliers and thin `@Scheduled` /
  consumer shims. One policy for both: `max-attempts` 5 with a backoff doubling from 0.5 s, for the apply and the park;
  parked reasons without record values; every topic's parked counter and lag gauge from the start; `parked_event`
  keyed by its position in both schemas (game V10). The membership rule that builds a caller's `AuthzContext` is one
  class, `com.hoopsacademy.common.authz.MembershipRule`, over ports each service implements on its own tables (core
  on the membership tables, game and athlete on their replicas); finance-service keeps a Go copy (ADR-0055). athlete
  keeps each roster answer for one request (`RequestMemoRosterPort`) and takes the tenant zone from the caller's
  context (ADR-0059).
- **Chart (WP71, chart 0.7.0).** `events.enabled` renders the broker; `global.events.enabled` must match (the service
  subcharts see only `global`), and then each service gets `KAFKA_BOOTSTRAP_SERVERS`, SASL settings and its password
  from `hoops-redpanda-<service>`; without events the publisher and consumers are switched off.
  `game.rosterSource` / `athlete.rosterSource` set the switch: empty (the default since chart 0.10.0, WP100) renders
  `replica` with events and `rest` without; an explicit `rest` rolls one service back; `replica` without events is
  refused. With events off core's producer is never created (`CORE_OUTBOX_ENABLED=false`, WP91). Proven on kind:
  publish → apply in under a second, athlete answering from its replica with core scaled to 0, (WP86) game on
  `replica`, and (WP100) a fresh install on `replica` in both services with `just events-drift --kind` equal.
- **Drift check (WP98).** `just events-drift [--kind]` compares core's persons, players, teams, assignments, staff and
  guardian links with each replica (missing, extra, differing rows per aggregate, no personal data in the output) and
  exits non-zero on a difference; runbook `runbooks/events.md` "Drift check" and "Rollback to rest". It replaced the
  shadow period over days that ADR-0037 first asked for.

## 6. Eligibility and season rollover
```mermaid
flowchart TD
  T1["Nightly sweep per tenant<br/>(catches BIRTHDAY rule)"] --> EV
  T2["Rollover: POST /seasons/id/rollover"] --> CL["Clone teams, staff, optional rosters"] --> EV
  T3["Settings change: age rule, play-up limit<br/>team category or gender policy, category, season dates"] --> EV
  EV{"Evaluate open assignments<br/>AgeFunction + CategoryLadder"}
  EV -->|"ELIGIBLE or PLAY_UP n"| OK["Assignment stays valid"]
  EV -->|"INELIGIBLE: reason"| INV["Set invalidated_at + reason<br/>(never delete)"]
  INV --> CASE["Open one eligibility case"]
  INV --> ORPH["Player without a valid assignment becomes ORPHAN"]
  CASE --> RES{"Admin or team staff resolves"}
  RES -->|"REASSIGNED"| NEW["Checked assignment to eligible team"]
  RES -->|"REMOVED_FROM_TEAM"| CLOSE["Assignment closed"]
  RES -->|"DISMISSED"| KEEP["Decision recorded, stays invalid"]
  NEW --> ACT["Player ACTIVE again"]
```
Reasons: `CATEGORY_TOO_LOW`, `PLAY_UP_LIMIT_EXCEEDED`, `GENDER_POLICY`, `MISSING_BIRTH_DATE`, `MISSING_GENDER`,
`PLAYER_NOT_ACTIVE`. Details: ADR-0010, ADR-0015.

## 7. Invitation-only sign-up
```mermaid
sequenceDiagram
  participant V as Visitor (landing page)
  participant C as core-service
  participant S as Super admin (platform console)
  participant M as SMTP
  V->>C: POST /platform/academy-requests (anonymous: name, e-mail, role, academy name, language)
  Note over C: honeypot, 3 pending per e-mail, gateway 10/min + 2/s per IP
  C-->>V: 202 RECEIVED (whatever happened) or 409 ACADEMY_NAME_TAKEN
  S->>C: GET /platform/academy-requests?status=PENDING
  alt accept
    S->>C: POST .../{id}:accept (slug, zone, admin names)
    C->>C: claim the request, createTenant (saga, ADR-0013), requester = first ADMIN, audit tenant.request_accepted
    C-->>S: academy + temporary password (shown once)
    C->>M: acceptance e-mail in the request's language (never the password)
  else reject
    S->>C: POST .../{id}:reject (reason)
    C->>M: rejection e-mail with the reason
  end
```
The request lives in the platform table `core.academy_request` (RLS, only `core_platform`); the academy-name rule is one
SQL function used by a unique index on open requests and by the check against existing academies. Players never
request; any requester (admin, coach or parent) becomes the first ADMIN. Details: ADR-0044, runbook
`onboard-tenant.md` "Requests".

## 8. Key decisions
| Topic | Decision | ADR |
|---|---|---|
| Repository | monorepo, kept outside OneDrive | [0001](adr/0001-repo-outside-onedrive.md), [0002](adr/0002-monorepo.md) |
| Backend | Java 25, Quarkus 3, hexagonal layers enforced by ArchUnit | [0003](adr/0003-quarkus.md) |
| Frontend | Flutter Web PWA, no Node; Drift offline queue | [0004](adr/0004-flutter-web-pwa.md) |
| Identity | Keycloak authenticates; tenant roles live in `core.membership_role` | [0005](adr/0005-keycloak-authentication-only.md) |
| Isolation | shared schema, `tenant_id` + RLS + Hibernate filter, non-owner app roles | [0006](adr/0006-rls-multitenancy.md), [0011](adr/0011-tenant-binding-in-transactions.md) |
| Services | three on Quarkus: core, game, athlete; since the eighth round also `pdf-service` (Rust) and `finance-service` (Go) | [0007](adr/0007-three-services.md), [0051](adr/0051-polyglot-services-finance-in-go-pdf-renderer-in-rust.md) |
| Integration | core outbox publisher (self-recovering producer, removals, backfill), Redpanda and roster replicas (soft removals, retention) behind `RosterPort`, the default since 2026-11-10; synchronous REST to core as the fallback (`hoops.roster.source=rest`); drift check | [0008](adr/0008-sync-rest-then-outbox.md), [0036](adr/0036-redpanda-event-broker.md), [0037](adr/0037-roster-replicas-from-core-events.md) |
| Logo | stored in Postgres, ETag cached | [0009](adr/0009-tenant-logo-in-postgres.md) |
| Age rule | `BIRTH_YEAR` default, `BIRTHDAY` optional | [0010](adr/0010-age-rule-birth-year-default.md) |
| Secrets on Kubernetes | Secrets referenced by name; ESO beyond local; Reloader rolls pods on a rotation | [0012](adr/0012-kubernetes-secrets-strategy.md) |
| Onboarding | saga with compensation; membership index for `/me` | [0013](adr/0013-core-onboarding-saga-and-membership-index.md) |
| Match events | idempotent batch ingest, projections, VOID | [0014](adr/0014-match-event-ingest-and-projection.md) |
| Eligibility | sticky invalidation, cases, rollover | [0015](adr/0015-roster-eligibility-engine-and-rollover.md) |
| Contracts 2.0 | shared core client, job lock | [0016](adr/0016-wp2c-consolidation-contracts-2-shared-core-client-job-lock.md) |
| Audit and hardening | append-only audit trail, headers, limits | [0017](adr/0017-audit-trail-observability-and-http-hardening.md) |
| Web offline shell | own caching service worker, no CDN, update prompt | [0018](adr/0018-web-offline-shell-service-worker.md) |
| Web session | no `offline_access`, local-first sign-out, offline DB wipe | [0019](adr/0019-web-session-and-sign-out.md) |
| Approvals | pending player rows, REJECTED, ORPHAN on creation, player login | [0020](adr/0020-approval-workflow-and-player-lifecycle.md) |
| Authz refinements | assistant rights, match/feed visibility, team-scoped health data | [0021](adr/0021-authorization-refinements-beyond-the-matrix.md) |
| Sign-up | temporary password at first sign-in; one login, many academies; invitation-only academy requests decided by the super admin | [0024](adr/0024-temporary-password-replaces-setup-email.md), [0025](adr/0025-one-login-many-academies-easy-sign-up.md), [0044](adr/0044-invitation-only-sign-up.md) |
| Event feed | filtered by player visibility, in SQL since WP60 | [0030](adr/0030-match-event-feed-filtered-by-player-visibility.md) |
| Edge | Gateway API with Envoy Gateway, global rate limits (Redis, ACL) | [0031](adr/0031-gateway-api.md), [0033](adr/0033-gateway-global-rate-limit.md) |
| Updates | `clear` list names the fields to empty | [0032](adr/0032-update-requests-clear-list.md) |
| Tokens | an audience per service, refresh-token rotation | [0034](adr/0034-token-audience-per-service-and-refresh-token-rotation.md) |
| Keycloak pages | realm CSP, password blocklist, optional OTP | [0038](adr/0038-keycloak-csp-password-blocklist-optional-otp.md) |
| Localized seed content | templates in es/en/id from `Accept-Language` | [0039](adr/0039-localized-template-texts-accept-language.md) |
| Web design system | landing-page tokens, token-mapped theme, shared kit, AA contrast by test | [0040](adr/0040-web-design-system.md) |
| Session plans | a session references any plan directly; item search; quick-add copies | [0041](adr/0041-sessions-reference-plans-directly-quick-add-copies.md) |
| Season history | past seasons read-only for former staff and admins, 409 `SEASON_ENDED` | [0042](adr/0042-season-history-read-only-for-former-staff.md) |
| Security events, SBOM | Keycloak login events, `hoops.security` denial events, CycloneDX SBOM per image | [0043](adr/0043-security-events-login-events-and-sbom.md) |
| SAST / DAST | SpotBugs, CodeQL, Semgrep, ZAP gates with expiring acceptances | [0045](adr/0045-sast-dast-gates-and-expiring-acceptances.md) |
| Observability | OpenTelemetry collector for traces, logs and (since WP120) metrics; one Grafana LGTM pod on kind and in compose, 24 h retention; elsewhere the environment's backend | [0046](adr/0046-opentelemetry-collector-traces-and-logs.md) |
| Exercise catalogue | global exercises (read-only, es/en/id) and the academy's own in one table; items keep `exerciseId` | [0047](adr/0047-exercise-catalogue-global-and-academy-exercises.md) |
| Exports, jersey numbers | one CSV spec; roster and audit CSV built by core (audited, rate-limited; the roster for ADMIN and the team's current coach only, amendment 2026-11-14); the roster as PDF by `Accept` and the match sheet PDF built by the owning service through pdf-service (amendments 2026-11-16); other exports built in the browser; preferred number with carry-over | [0048](adr/0048-exports-csv-spec-and-server-side-roster-and-audit-exports.md) |
| Web contexts | academies of a login plus the application admin, each with its own menu; `/app-admin` hub | [0049](adr/0049-contexts-and-the-application-admin.md) |
| Cloud, first slice | one k3s VM on Alibaba Cloud (Jakarta); OpenTofu for the outer layer, Helm inside; encrypted local state; code only so far | [0050](adr/0050-alibaba-cloud-jakarta-k3s-opentofu-helm-split.md) |
| PDF renderer | Rust, crates as layers, krilla with bundled Roboto, fixed templates in es/en/id, no route, called by core and game with their service tokens; Clippy pedantic, coverage and `cargo deny` gates | [0052](adr/0052-pdf-service-rust-stack-toolchain-and-gates.md) |
| Maintainability | PMD and CPD in `verify`, thresholds from the code of 2026-11-15, acceptances per class with a reason | [0053](adr/0053-pmd-and-cpd-maintainability-gate.md) |
| Java base image | distroless `java25-debian13:nonroot` by digest, no shell, uid 65532 | [0054](adr/0054-distroless-java-25-runtime-image.md) |
| Finance service | Go (net/http, pgx, franz-go), Flyway-named migrations, the tenancy harness rebuilt in Go, membership and roster from its own replica of core's events; gofmt, golangci-lint, coverage, govulncheck | [0055](adr/0055-finance-service-go-stack-and-tenancy-harness.md) |
| Finance model | one ISO 4217 currency per academy in minor units, fee plans per team or category with a cadence, one due per plan, player and period, one full payment per due, voids and waivers with a reason, fixed expense categories, season balance, coach status only | [0056](adr/0056-finance-domain-model.md) |
| Athlete roster reads | each roster answer kept for one request on both sources; `teamsOf` in one replica query; the tenant zone from the caller's context | [0059](adr/0059-athlete-request-roster-memo-and-context-zone.md) |
| Outbox sends | the publisher hands a whole batch to the producer and awaits all acknowledgements; a failed batch is sent again whole | [0060](adr/0060-outbox-batches-sent-whole.md) |
| Web lists | a list a screen needs whole is read through `fetchAll` (never a silent cut), an unbounded one pages with the kit `Pager` | [0061](adr/0061-web-lists-read-whole-or-paged.md) |
| Replica pipeline | decoder, consumer, meters, stores and retention once in common-quarkus, one retry policy | [0062](adr/0062-one-roster-replica-pipeline-in-common.md) |
| Finance replica and tests | `applied_event` pruned after 7 days; 0 s token leeway; one test Postgres per `just test-go` | [0063](adr/0063-finance-replica-retention-and-test-database.md) |
| pdf-service alignment | 0 s token leeway and the `ProblemType` slugs of common-quarkus | [0064](adr/0064-pdf-service-token-leeway-and-problem-names.md) |
| CI | superseded pull request runs cancelled (never on `main`), each gate once, composite actions, one place per tool version | [0065](adr/0065-ci-concurrency-gates-once-and-composite-actions.md) |
| Membership rule | one `MembershipRule` in common-quarkus over per-service ports, under PIT once | [0066](adr/0066-membership-rule-once-in-common.md) |
| Web helpers | one home for dates, validators, error words, block states, server exports | [0067](adr/0067-web-one-home-for-dates-validators-errors-and-states.md) |
| Chart library | the service sub-charts share `hoops-lib`; kind and the cloud VM take their operator pins from `deploy/lib/platform.sh` | [0068](adr/0068-chart-library-and-one-source-for-deploy-pins.md) |
| Shared plumbing | Problem exceptions, paging, `PagedQuery`, language, clock, pdf client, shared settings and test support in common-quarkus; domain code per service | [0069](adr/0069-generic-plumbing-in-common-domain-code-per-service.md) |
| Web tests | widget tests on the demo mock, empty and seeded per test, through the real repositories; no repository fakes | [0070](adr/0070-web-tests-on-the-seeded-demo-mock.md) |
| Realm URL | `OIDC_AUTH_SERVER_URL` for the realm, `KEYCLOAK_ADMIN_URL` for the Admin API base, with working defaults | [0071](adr/0071-one-name-for-the-realm-url-and-the-admin-base-url.md) |
| Season rollover | the web wizard copies the opened season into a later one; core and the demo mock refuse the rest alike | [0072](adr/0072-rollover-wizard-copies-the-opened-season-into-a-later-one.md) |
| PostgreSQL 19 | one minor in compose, the chart and the test harnesses, bumped when both registries publish it; a compose volume per major, `scripts/pg-major-move.sh`; a CloudNativePG cluster with data moves by import | [0073](adr/0073-postgresql-19.md) |
| Database spans | the services' SQL as spans of the request, parameterised statement only, no parentless database span | [0074](adr/0074-database-spans-in-the-services-traces.md) |
| Exercise and item search | no trigram index: under RLS the app role's search cannot use one; the RLS owner index bounds the search | [0075](adr/0075-no-trigram-index-for-the-exercise-and-item-search.md) |
| kind on a busy VM | 5 s probe answers, a minute to a kill and 5 minutes to start on kind; Keycloak's progress deadline equals helm's 15 minutes | [0076](adr/0076-kind-probes-for-a-busy-vm.md) |
| Threat modelling | STRIDE for the product, LINDDUN for privacy, MAESTRO for the agent-driven build system; PASTA's rating and attack chains; a boundary change updates its model | [0077](adr/0077-threat-modelling-methods.md) |
| Agent guardrails | the commit and push gates run in the checkout the git command acts on; destructive commands ask the owner; a gate log; packages land by pull request | [0078](adr/0078-agent-guardrails-enforced.md) |
| Migrations and egress | migrations in an init container with the migrator password, the service container with its app role only; egress lists for core, game, athlete and Keycloak | [0079](adr/0079-migrations-in-an-init-container-and-egress-policies.md) |
| CI gates and signed images | Keycloak tests in CI, images only after green `ci` / `codeql` / `semgrep`, keyless cosign and provenance, `guarded-paths` with the owner's label | [0080](adr/0080-ci-gates-and-signed-images.md) |

Not done yet: billing exists as seams (`billing.plan`, `billing.tenant_subscription`, a no-op `EntitlementService`; the
application admin hub shows a placeholder); the purge job; erasure and a per-person export (privacy findings P-01,
P-02). See `roadmap.md`.

## 9. Data ownership
| Schema | Owner service | Main tables | App role / migrator |
|---|---|---|---|
| `core` | core-service | `tenant`, `tenant_settings`, `tenant_logo`, `app_user`, `person`, `membership_role`, `user_membership_index`, `player`, `guardian_link`, `season`, `age_category`, `team`, `team_player`, `team_staff`, `eligibility_case`, `approval_request`, `usage_snapshot`, `outbox` (published to Redpanda), `audit_event`, `academy_request` (platform table, WP90) | `core_app`, `core_platform` (registry, usage, billing, audit insert only, outbox queue columns read-only, academy requests) / `core_migrator` |
| `billing` | core-service | `plan`, `tenant_subscription` | `core_platform` / `core_migrator` |
| `game` | game-service | `match`, `match_roster`, `match_event` (append-only), `match_player_stats`, `match_summary` projections; roster replica `*_ref` (soft `removed`), `applied_event`, `parked_event` (global; the app role inserts, and deletes for retention), `replica_tenant` (global, tenants to prune) | `game_app` / `game_migrator` |
| `athlete` | athlete-service | `training_schedule`, `training_session`, `training_plan` (templates have no tenant; texts in es/en/id), `exercise` (catalogue: global rows without a tenant, es/en/id, plus the academy's own; WP92), `plan_item` (optional `exercise_id`), `plan_assignment`, `plan_completion`, `planned_absence`, `attendance`, `injury`, `body_measurement`, `physical_test_type`, `physical_test_result`, `physical_test_norm`; roster replica `*_ref` (soft `removed`), `applied_event`, `parked_event` (global; the app role inserts, and deletes for retention), `replica_tenant` (global, tenants to prune) | `athlete_app` / `athlete_migrator` |
| `finance` | finance-service | `settings` (currency), `fee_plan`, `due`, `payment` (voided rows kept), `expense`, `audit_event` (append-only); replica `tenant_ref`, `person_ref`, `player_ref`, `team_ref`, `team_player_ref`, `team_staff_ref`, `guardian_link_ref` (no birth date or gender), `applied_event`, `parked_event`, `replica_tenant` | `finance_app` / `finance_migrator` (its Go migration runner) |
| database `keycloak` | Keycloak | users, credentials, sessions | role `keycloak` |
Cross-service reads go through `RosterPort` (REST to core `/internal`, or the service's own replica fed by core's
events); no service reads another schema; finance knows members, teams and guardian links only from its replica, and
pdf-service has no database. game denormalises
player names at roster creation so offline sync never depends on core. The exact table lists are authoritative in each
service's Flyway migrations; the entity and class diagrams per service are in [section 10](#10-domain-model).

## 10. Domain model
The entity-relationship and class diagrams are not on this page: each service has its own model page, generated from
its Flyway migrations and sources (`just diagrams`; CI fails when one is stale, `just diagrams-check`).

| Service | Model page | What it shows |
|---|---|---|
| core-service | [`domain/core-model.md`](domain/core-model.md) | tenancy and identity (academies, people, logins, memberships and roles, guardian links), the roster (seasons, age categories, teams, staff, players, eligibility, approvals), billing seams, audit log, sign-up requests, outbox |
| game-service | [`domain/game-model.md`](domain/game-model.md) | matches and their rosters, the append-only event log, the projections (box score, scoreboard, season statistics), the roster replicas |
| athlete-service | [`domain/athlete-model.md`](domain/athlete-model.md) | training schedules, sessions and attendance, training plans and the exercise catalogue, injuries, body measurements, physical tests and norms, the roster replicas |
| finance-service | [ADR-0056](adr/0056-finance-domain-model.md) (not generated: `just diagrams` covers the Java services) | currency, fee plans, dues, payments, expenses, the season balance, the replica |

Each page has three parts: **Tables** (ER diagrams), **Domain classes** (class diagrams) and **Application ports**.

## 11. Testing strategy and current counts
The per-module JVM counts are the ones WP146 reports for its fresh `just test` (2026-11-24/25, on PostgreSQL 19.0);
WP152's fresh `verify` of the eleventh round (2026-11-29) has the same per-module counts. The Rust count is WP153's (the
same as WP132's), the Go count WP143's (coverage from WP153), the Flutter count WP152's. The 43 Keycloak-tagged tests
(11 classes) run in the CI job `keycloak-it` since WP153. They change with every commit.

| Layer | Kinds of test | Count |
|---|---|---|
| `libs/common-quarkus` | unit, `@QuarkusTest` with Testcontainers Postgres as the non-owner role, RLS meta/isolation suites shipped as a test-jar, ArchUnit rules, Problem+JSON (incl. control characters and NUL as 400), paging offsets, security events and token-failure reasons, `ContainerStarts`, the real realm in Keycloak Testcontainers (`TestRealm`), the shared replica retention and roster broker fixture, shipped-config checks; since the ninth round the replica pipeline (decoder, consumer, stores, housekeeping), the membership rule and its table test, paging, `PagedQuery`, the Problem plumbing, language, clock, the pdf client and the shared-settings contract | 585 (WP146) |
| `libs/contracts` | OpenAPI convention tests (incl. the named public operations), JSON Schema validity and examples, OpenAPI/JSON Schema consistency, strict generator validation, strict-validator compatibility (no `allOf`, ADR-0027), `clear`-list convention per service (ADR-0032), season history and academy request contracts, the core event schemas incl. `.removed`, platform users, the exercise catalogue, jersey numbers and the CSV exports; since the eighth round `pdf.yaml` and `finance.yaml` (conventions, strict validator, the PDF operations of core and game) | 346 (WP146) |
| `services/core-service` | domain unit and jqwik property tests (eligibility, sign-up), REST role-matrix tests, cross-tenant 404, RLS suites per table, responses and requests validated against `core.yaml`, scheduler tests, outbox appends per use case, the publisher and its producer recovery on Redpanda, backfill, season history, academy requests with decision mails, token audience and refresh rotation through real Keycloak, database role meta test, Keycloak Testcontainers (opt-in profile), platform users and own name, jersey carry-over, CSV exports, the printed roster against a WireMock pdf-service (request validated against `pdf.yaml`, failures as 503, nothing logged), named audit team targets; the outbox batch send (ADR-0060) | 1,267 (WP146) |
| `services/game-service` | domain/projection tests with shared vectors, event admission rules, feed visibility in SQL against `EventVisibility` (ADR-0030), ingest API tests, season close, WireMock peers, RLS suites, contract validation, `RosterPort` and authz contract cases on REST and replica, consumer, replay, removals and retention, the shipped roster source per profile, the match sheet PDF per role against a WireMock pdf-service, the replica start guard, the feed cursor and the ingest statement counts (WP126) | 530 (WP146) |
| `services/athlete-service` | domain, norm seed and band resolver tests, template languages, session plans and quick-add, season history caps, role matrix, RLS suites (incl. nullable-tenant tables), contract validation, `RosterPort` and membership contracts on REST and replica, consumer, replay, removals and retention, the exercise catalogue and its migration, the per-request roster memo and the context's zone (ADR-0059) | 1,028 (WP146) |
| `apps/web` | `flutter test`: unit, provider, widget per role and state, design-system kit and contrast, goldens (360 px, light and dark), projector vectors, sync worker, sign-out, refresh serialisation, tenant/person-scoped match cache, service worker / CSP / build guards, l10n key parity, landing page and its per-locale screenshots, academy requests, past seasons, demo mock routes, role filtering and persistence, capability matrix, the Dart mutation tool, contexts and the application admin hub, exports (CSV, ICS, deferred XLSX), jersey dialogs, the exercise catalogue (also read-only for families), theme mode and the avatar menu, the chooser's language and theme, the PDF buttons, the Finance area (money, periods, the finance mock's contract, providers, screens and goldens per role), lists read whole (`fetchAll`, `Pager`); since WP138 every widget and provider test runs the real repositories on the seeded demo mock (no repository fake) | 1,958 (WP141) |
| `services/pdf-service` (Rust) | `just test-rust`: rustfmt, Clippy all + pedantic with warnings denied, unit and HTTP tests (templates, validation that never echoes a value, the realm's JWKS, the layering manifest test), coverage under cargo-llvm-cov, `cargo deny` | 105; 95.72 % lines, 99.80 % domain (WP146) |
| `services/finance-service` (Go) | `just test-go`: gofmt, golangci-lint, domain and use-case tests (a balance property test over 2,000 cases), REST against a test realm, every `finance.yaml` operation served, the RLS schema inspection and generic isolation suite per tenant table, the database role check and the layering check (each proven on planted violations), the replica consumer and the dues job, govulncheck | 174 top-level (WP143); 88.68 % module, 98.84 % domain (WP146) |
| `e2e` | black-box journey through the gateway with real Keycloak logins: 32 ordered steps (since WP123 the printed roster, the match sheet and finance), two tenants, every request and response validated against the OpenAPI, token audience and refresh-token reuse, edge headers, the sign-up flow, mail checks against MailHog or Mailpit; `MailSinkTest` unit tests run in every `verify` | 6 unit + 32 steps; 38 tests green on compose after the WP144 merge on PostgreSQL 19.0 (the orchestrator's run) |
| Browser | `tool/web_smoke.sh` (mock mode) in the `ci` job `web-browser`; browser login round trip with a temporary password in the `e2e` job; `tool/lighthouse.sh` and `tool/offline_cold_start.sh` locally (WP54) | CI green on `main`; Lighthouse PWA score 1 |
| Security (CI) | SpotBugs + find-sec-bugs in `verify`; CodeQL `security-extended` (Java, and since the eighth round Rust and Go) and Semgrep (registry incl. `p/rust` and `p/golang`, plus repository rules) with SARIF gates; ZAP API scan per service after the journeys and the ZAP baseline; gate scripts' unit tests (ADR-0045) | 0 SpotBugs findings; every CodeQL/Semgrep/ZAP result fixed or accepted with an expiry |
| Chart/infra | `deploy/helm/tests/run.sh`: lint, snapshots, kubeconform (incl. the ExternalSecret schema), Gateway API route and policy assertions, Redpanda and event wiring, Reloader annotations, collector and NetworkPolicies, gitleaks; `deploy/kind/smoke.sh` and `ratelimit-check.sh` (with the load guard) on kind | ALL CHART TESTS PASSED, 272 ok (WP151), chart 0.16.0; kind `smoke.sh` 68 checks (WP151: init containers, no migrator credential in a service container, egress allowed and refused) |
| Cloud module | `just tofu-check`: `tofu fmt`, `validate`, `tofu test` (every run a `plan` against a mocked provider: guards on SSH CIDRs, memory, hostname, Traefik, IMDSv2, public IP), trivy config, checkov (local, optional), shellcheck, pins equal to kind's; CI job `tofu-check` | 25 tests (WP104); never applied |
| Mutation (on demand) | PIT per module (`just mutation [module]`) and the Dart tool for the web rule code (`just web-mutation`), workflow `mutation.yml` manual + monthly; never in `verify`; baselines equal to the scores rounded down; see [`quality/mutation.md`](quality/mutation.md) | common 486/487, core 920/921, game 505/507, athlete 620/620 (WP137), web every file at 100 % (494 mutants); none for Rust and Go yet |

JVM total: **3,794 tests** (WP152's fresh `verify`, 2026-11-29; 0 failures, 32 skipped: the journey steps without a
stack), line coverage above the gates (80 % overall, 90 % in `domain`, the domain rule in the root pom since WP137),
PMD / CPD and SpotBugs clean; plus 43 Keycloak-tagged tests in `keycloak-it`. Rust **105**, Go **174** top-level
(WP143), Flutter **1,958** tests, analyze and format checks clean. e2e: **38 tests** in the CI `e2e` workflow with the
ZAP API scans of core, game, athlete and finance (last on the owner's compose stack after the WP144 merge). On kind
WP151 ran `smoke.sh` on chart 0.16.0 (68 checks); the journey and `tilt ci` (last on 0.9.0) did not run there.
Statement-by-statement evidence: [`conformance.md`](conformance.md).

## 12. Security posture
- Authentication: Keycloak, PKCE for the web client, password policy (12+ characters, a 10,000-entry blocklist), OTP
  optional for every login, brute-force protection (ADR-0038). Tokens must carry `sub` and the receiving service's
  audience (ADR-0034); refresh tokens rotate with reuse detection. Platform role `super_admin` is the only role in
  Keycloak.
- Authorization: tenant filter (404 for non-members), `@RequiresTenantRole`, fine-grained checks, RLS; the oracle is
  [`domain/authz-matrix.md`](domain/authz-matrix.md) and role-matrix tests.
- Network: `/internal/**` blocked at the proxy and by NetworkPolicy; rate limits (429); security headers and CSP, on
  Keycloak's pages too (realm CSP, residual `script-src 'unsafe-inline'`); Keycloak admin console hidden unless
  explicitly exposed. The broker accepts SASL/SCRAM per service with prefixed ACLs and a NetworkPolicy (ADR-0036).
- Logging and observability: one structured `hoops.security` event per refused request and
  `hoops_authz_denied_total{kind}` (never tokens, claims or names; ADR-0043; finance-service emits the same events
  in Go); Keycloak login and admin events (jboss-logging, stored 30 days); with `global.observability.enabled` the
  services export traces and logs over OTLP to the chart's OpenTelemetry collector, which strips concrete paths and
  Kafka keys from spans, scrapes the services' metrics and forwards to the environment's backend; on kind and in
  compose that is one Grafana LGTM pod with 24 h retention and an anonymous Viewer, whose dashboards never query
  subject, roles or tenant (ADR-0046 amendment, `runbooks/observability.md`). Since WP143 each service's SQL is a span
  of the request that runs it, with the parameterised statement and never a bound value; a database span without a
  parent is dropped (ADR-0074).
- Data: non-owner DB roles without `BYPASSRLS` (also `finance_app`, checked by finance's Go role test); append-only
  audit trails (core; finance has its own) ([ADR-0017](adr/0017-audit-trail-observability-and-http-hardening.md)); no PII in audit metadata; Problem+JSON without stack traces.
  Replica tables are tenant tables; events are applied in the event's tenant; parked records are write-only for the
  app role.
- Secrets: from `.env` locally and on kind, or from a secret manager through the External Secrets Operator in the
  chart (ADR-0012 amendment), rolled into the pods by Stakater Reloader after a rotation (`global.reloader.enabled`,
  ADR-0012 amendment WP87); never in git (gitleaks).
- Supply chain: gitleaks (pre-commit and CI), Trivy (filesystem and images), dependency-check (CI, needs an NVD key;
  cache saved on success only, false positives suppressed with an expiry; for Rust `cargo deny`, for Go `govulncheck`),
  non-root distroless images (Java on `java25-debian13:nonroot`, ADR-0054; pdf on `cc-debian13`, finance on `static`),
  GitHub Actions pinned to
  commit SHAs with the tag as a comment (WP50), Dependabot (weekly grouped updates for Maven, pub and GitHub Actions,
  SHA and comment bumped together; automated security fixes; semver-major updates of `json-schema-validator` ignored
  until the strict OpenAPI validator moves to networknt 3.x, WP43; 7-day cooldown since WP84), a weekly `bump-pins`
  PR for image digests, chart tags and kind pins (WP89), a validated CycloneDX SBOM per image attached as an OCI
  referrer (ADR-0043). SAST and DAST gate CI: SpotBugs + find-sec-bugs in `verify`, CodeQL and Semgrep with SARIF
  gates, ZAP API scans per service and the ZAP baseline; every acceptance has a reason and an expiry (ADR-0045,
  `security/sast-dast.md`). Since the eleventh round (ADR-0068 amendment, ADR-0080): images, tools and installs by
  digest or checksum, Maven with strict checksums, `pub get --enforce-lockfile`, Semgrep rulesets by SHA-256; `images`
  waits for green `ci`, `codeql` and `semgrep`, then signs every pushed digest with keyless cosign and attests its
  provenance; the CI job `keycloak-it` runs the Keycloak-tagged tests.
- Threat models (ADR-0077, eleventh round): STRIDE per boundary for the product (`security/threat-model.md`,
  TM-01..14), LINDDUN for privacy (P-), MAESTRO for the agent-driven build system (`security/agentic-threat-model.md`,
  AG-01..16), likelihood × impact ratings and attack chains; a change of a boundary, service, data store or agent
  guardrail updates its model. Fixed this round: serving pods without the migrator password and egress policies
  (ADR-0079), supply-chain pins, agent guardrails in the Claude Code hook with a gate log (ADR-0078), CI gates and
  signed images (ADR-0080). A ruleset on `main` requires a pull request and the green checks (2026-11-29). Open: deploy by digest, the agent
  token, the Low findings.
- Privacy (LINDDUN, WP112, `security/privacy-threat-model.md`): P-01..P-13, P-01..P-05 to be closed before real
  academies (erasure and export, retention, outbox history, health audit, privacy notice); P-07, P-10 (finance),
  P-11 and P-12 mitigated in part by the eighth round; P-14 (a major move's copies, fixed by WP154's
  `pg-major-move.sh --clean-up`) and P-15 (ids in exception events on spans, open) since WP150.
- Findings (status 2026-11-07, after the fifth round): F-01..F-24: 22 fixed, F-11 and F-22 accepted by design
  (ADR-0025); round 5 SAST/DAST findings SD-01..SD-08: 7 fixed (WP84), SD-03 (Keycloak CORS reflection, no
  credentialed read path) accepted until 2027-05-07. Requests with a C0 control character in the URI or a NUL in a
  JSON body are a 400 Problem; page offsets never wrap.
- Edge: nginx locally; Gateway API with Envoy Gateway in the chart (ADR-0031): per-IP global rate limits shared by
  every Envoy replica (Envoy Gateway's rate limit service with a Redis counter store behind a NetworkPolicy and an ACL
  whose only user `ratelimit` may run `PING`/`INCRBY`/`EXPIRE` on the rate-limit keys; per-minute limits plus per-second
  burst caps, 10/s token + login form and 20/s `events:batch`, 10/min + 2/s on each CSV export (WP100); fail open when Redis is down, ADR-0033 and its WP46
  amendment), `/internal` and the Keycloak admin console routed to a 403, HSTS on the HTTPS listener; no
  body-size limit at the gateway (the services reject bodies above 2 MB, accepted in ADR-0033). The edge forwards no
  client `Upgrade` / `Connection` and pins `Host` (compose; the chart with `gateway.hostname`), and its deny pages and
  Keycloak's answers carry `Permissions-Policy`, COOP and CORP (SD-04, SD-06, SD-08, WP84).
Documents: [`security/review-2026-11.md`](security/review-2026-11.md) (24 findings: 0 critical, 0 high, 6 medium;
plus SD-01..SD-08, 0 high), [`security/sast-dast.md`](security/sast-dast.md),
[`security/threat-model.md`](security/threat-model.md), [`security/privacy-threat-model.md`](security/privacy-threat-model.md),
[`security/agentic-threat-model.md`](security/agentic-threat-model.md), [`security/asvs-checklist.md`](security/asvs-checklist.md).

## 13. Contexts, exports, jersey numbers and the exercise catalogue (sixth and seventh rounds)
- **Contexts and the application admin (ADR-0049, WP91, WP99).** A context is one academy of the login or, for a super
  admin, "Application admin"; each has its own menu, and a switcher in the shell (bottom sheet on a phone, panel beside
  the rail) moves between them. With one context the app lands in it, with several on the last one used in this browser
  or on the chooser. Application admin is a hub at `/app-admin` (Academies, Users, Pending approvals with a badge, Audit
  trail, a Billing placeholder); old `/platform/...` web links redirect. Users reads `GET /platform/users` (core 3.4.0;
  logins with their memberships per academy, through `core_platform` and V18 column grants; read-only, not audited).
  Every member edits their own first and last name through `PATCH /me` with `tenantId` (decision 73); since core 3.6.0
  `/me` returns `givenName` and `familyName` per membership as that academy stores the person, and the form starts from
  them (decision 84, WP106, WP108).
- **Exports (ADR-0048, WP96, WP97, WP101).** One CSV spec (UTF-8 with BOM, RFC 4180, CRLF, a formula guard, labels in
  the user's language, `hoops-<slug>-<what>-<yyyyMMdd>`). Core builds the files with personal data or a trail as
  `:export` operations: the team roster with staff and guardians (ADMIN for any team, a COACH for a team they are on
  the staff of now; a former coach of an ended season gets 403, decision 83), the academy audit trail
  and the platform audit trail; each writes an audit row (`team.roster_exported`, `audit.exported`), stops at 10,000
  rows (422 `EXPORT_TOO_LARGE`) and is rate-limited at the gateway. The browser builds player stats, the box score and
  the team calendar from data it already holds: CSV, Excel (`.xlsx`, a deferred library loaded on first use and kept out
  of the precache, decision 69) and ICS for the calendar.
- **Jersey numbers (ADR-0048, WP96, WP101).** A player has an optional preferred number (`core.player`, V19), set by
  ADMIN or COACH and wished by the linked PARENT or the PLAYER. Assigning a player without a number takes the preferred
  one if free on the team, else the number of the most recent numbered assignment if free, else none; the response says
  which (`jerseySource`), and `GET /teams/{id}/jersey-numbers` lists the taken numbers for the picker.
- **Exercise catalogue (ADR-0047, WP92, athlete 3.0.0).** Global exercises (the template items plus the Cooper test,
  es / en / id, read-only) and the academy's own (created, edited and archived by plan managers) in one table with a
  nullable owner and per-command RLS; template items reference the catalogue, and quick-add copies an exercise's text
  into a plan or session item that keeps the `exerciseId`. PARENT and PLAYER browse it read-only at
  `/training/exercises` (decision 82, WP108); staff keep it in the plan library.

## 14. PDF and finance (eighth round)
- **The PDF path (ADR-0051 amendment, ADR-0052, ADR-0048 amendments, decision 89).** The service that owns the data
  builds the PDF: the browser asks core for `GET /api/core/teams/{id}/roster:export` with `Accept: application/pdf`
  (ADMIN or the team's current coach, the same rule, audit row and rate limit as the CSV, `format` `pdf`) or game for
  `GET /api/game/matches/{id}/box-score:pdf` (every member who sees the box score, the same lines; not audited). The
  service gathers the data, checks the sheet's limits (roster: 60 players, 20 staff, 4 guardians per player, else 422
  `EXPORT_TOO_LARGE`), and posts it to `pdf-service` (`/internal/pdf/team-roster`, `/internal/pdf/match-sheet`) with
  its own client-credentials token (audience `pdf-service`, realm role `service`), then returns the bytes with its own
  file name and `Cache-Control: no-store`; any failure of pdf-service becomes 503 `UPSTREAM_UNAVAILABLE`, and nothing
  of the body is logged. pdf-service is stateless (no database, no broker), has no gateway route, accepts only core and
  game through its NetworkPolicy, renders fixed templates in es / en / id with bundled Roboto, and never repeats a
  request value in a Problem. Game takes the academy's name from its replica (`tenant.changed`, game V7).
- **The finance bounded context (ADR-0055, ADR-0056, decisions 92–99).** `finance-service` in Go owns schema `finance`
  with RLS on every tenant table, the role pair `finance_app` / `finance_migrator`, its own append-only audit table and
  its own replica of core's events (tenant, person, player, team, assignments, staff, guardian links; never birth date
  or gender); it calls no other service. ADMIN manages the currency (fixed by the first due or expense), fee plans
  per team or age category with a MONTHLY, QUARTERLY or SEASON cadence, dues (generated by hand with a preview or by a
  daily job under an advisory lock, each academy on its own date), one full payment per due (voided with a reason,
  kept), waivers and amount changes with a reason, expenses in six fixed categories, the season balance and two CSV
  exports (`dues:export`, `expenses:export`, 10,000 rows, audited, rate-limited). A team's current COACH reads only
  who is up to date; PARENT reads the dues and payments of linked players and PLAYER their own, without reasons or
  notes; ASSISTANT_COACH has nothing. The web reaches it through the gateway (`/api/finance`, audience
  `finance-service` on the web client) and shows it in the Finance area of the admin hub, a status section on the team
  page and a "Dues" tab in the player hub.
