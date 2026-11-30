# Cross-cutting follow-ups (owned by the orchestrator)

Collected from the WP handovers and the WP20 review (2026-11-02); reconciled with the product interview of 2026-11-05
(WP26), with the WP26–WP37 handovers on 2026-11-06, with the WP38–WP42 handovers on the evening of 2026-11-06, with
the WP43–WP51 handovers (third round) later that evening, with the WP52–WP71 handovers (fourth round) that night and
with the WP72–WP90 handovers (fifth round) on 2026-11-07, with the WP91–WP103 handovers (sixth round) on 2026-11-10,
with the WP104–WP109 handovers (seventh round) on 2026-11-14, with the WP111–WP124 handovers (eighth round) on
2026-11-16 (WP125), with the WP126–WP139 handovers (ninth round) on 2026-11-24 (WP140), with the WP142–WP146
handovers (tenth round) on 2026-11-25 (WP147) and with the WP148–WP154 handovers (eleventh round) on 2026-11-29
(WP155).
Grouped by area; **[v2]** marks items that are out of v1 by decision (PLAN §8, roadmap); **→ WPnn** marked an item the plans below assigned to a work package (all closed). Resolved items are listed at the bottom with the WP or decision that
closed them. The statement-by-statement status of the spec is in [`../conformance.md`](../conformance.md).

## Plan (2026-11-05)
Work packages run as parallel agents in git worktrees under `$HOME`, merged in waves (decision 12). Briefs and
handovers: `docs/wp/WP<n>-*.md`. **All twelve are done**: merged into `main` on 2026-11-05/06 in the order WP26…WP37
(WP37 before WP36 at the end).

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP26 | Docs reconciliation and decisions | Opus | Done (ADR-0025) |
| 1 | WP27 | Fitness norms: cited tables | Opus | Done (370 of 630 rows cited) |
| 1 | WP28 | Web bugs: own box-score line, REJECTED label | Sonnet | Done |
| 1 | WP29 | Contract validation: allOf/additionalProperties, MatchEvent oneOf | Opus | Done (ADR-0027; core 2.3.1, game 2.0.1, athlete 2.0.1) |
| 1 | WP30 | Infra hygiene: e2e readiness, Tiltfile sync, image pins | Sonnet | Done |
| 1 | WP31 | Shared login e-mail propagates to every academy | Opus | Done (ADR-0026) |
| 2 | WP32 | Temporary password expiry (event-triggered sweep) | Opus | Done (ADR-0028; core 2.4.0) |
| 2 | WP33 | Match feed filtered for parents and players (F-01) | Opus | Done (ADR-0030; game 2.1.0) |
| 3 | WP34 | Audit log read API and console screens | Opus | Done (ADR-0029; core 2.5.0) |
| 3 | WP35 | Web UX gaps | Sonnet | Done |
| 4 | WP36 | Gateway API (Envoy Gateway) replaces ingress-nginx | Opus | Done (ADR-0031; chart 0.2.0) |
| 4 | WP37 | Mutation testing: on-demand PIT runs, mutants fixed, baseline kept (not in every build) | Opus | Done (baselines 95/95/95/100) |

### Decisions of 2026-11-05 (product owner)
1. **Project nature.** Hoops Academy is a learning project, not commercial (yet). Easy sign-up (temporary password,
   reset at first login, no e-mail verification, no consent flow) matters more than closing account-linking gaps,
   because the owner tests by creating many users. One login being a member of several academies is a feature (a parent
   with children in two academies, a coach working for two). ADR-0025.
2. **F-11** (inviting an existing login links it and reveals that it exists): accepted by design (1). ADR-0025.
3. **Pre-account hijacking** (security review F-22; ADR-0024): accepted by design (1). ADR-0025.
4. **Temporary password expiry → WP32.** A temporary password older than 3 days is expired. No scheduler: a sweep runs
   in the background, triggered by a person's first login and by every issuance, one at a time across replicas
   (`runExclusive`). The sweep disables the login in Keycloak (only logins still on their temporary password; never one
   that chose its own), records it on `core.app_user` and in the audit log; Keycloak's `hoops` login theme shows
   "temporary password expired, ask your academy administrator" in es/en/id; re-issue re-enables. Accepted gap: an
   expired login works until the next sweep.
5. **F-01 match event feed → WP33.** PARENT/PLAYER get team-level events plus the events of their own or linked
   players, filtered server-side; the authz matrix and guides follow.
6. **Suspended / withdrawn academy.** Logins stay enabled (they may belong to other academies); the up-to-30 s
   membership cache in game/athlete is accepted; no cache invalidation call. ADR-0025.
7. **Shared login e-mail → WP31.** When the super admin changes the e-mail of a login used in several academies, every
   academy's `core.person.email` for that login changes in the same transaction (one person, one e-mail).
8. **Audit log → WP34.** ADMIN reads the events of their own academy, super admin reads everything; filters by date
   range and event type. The existing `core.audit_event` table suffices (tenant, actor, action, target, metadata, at);
   names are resolved at read time and never stored; no retention job (v2 purge job).
9. **ghcr.io packages.** Make the four packages public (the owner's click in GitHub). Done: public as of 2026-11-05
   (see Resolved).
10. **Ingress → WP36 (last).** Move the chart from ingress-nginx to Gateway API (Envoy Gateway).
11. **Fitness norms → WP27.** Research the missing cited tables now.
12. **Orchestration.** Work packages run as parallel agents in git worktrees under `$HOME`, merged in waves.
13. **Bugs** → WP28 (web: PLAYER's own box-score line, REJECTED label), WP29 (contract `allOf` +
    `additionalProperties:false`, `MatchEvent` oneOf validation), WP30 (e2e readiness `status == UP`, Tiltfile chart
    sync, pinned `ubi9/openjdk-21-runtime`, guava pin).
14. **Web UX gaps → WP35** (not-a-member-yet state, tenant timezone, usage chart, session edit/plan picker, availability
    badge, measurement/test/absence editing).

## Plan (2026-11-06)
Second round, decided in the interview of 2026-11-06 (decisions 15–23 below); same mechanics (worktrees, waves,
rebase + fast-forward, one docs pass at the end). **All five are done**: merged into `main` on 2026-11-06 in the order
WP38, WP40, WP39, WP42, WP41 (WP39 rebased on WP38 and re-verified).

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP38 | Core: audit actor masked for academy admins, `ApprovalPayload.empty()` removed | Opus | Done (ADR-0029 amended; core 2.6.0) |
| 1 | WP39 | Athlete: `clear` list on update requests (ADR-0032), test-type code edit and delete | Opus | Done (ADR-0032; athlete 2.1.0) |
| 1 | WP40 | Gateway: global rate limiting with the Envoy rate-limit service and Redis (ADR-0033) | Opus | Done (ADR-0033; chart 0.3.0) |
| 2 | WP41 | Web: demo mock for platform and athlete, academy time zone from `/me` | Sonnet | Done (no contract change; web 646 tests) |
| 2 | WP42 | kind: e2e mail checks through Mailpit, `tilt ci` on the Gateway API chart | Sonnet | Done (journey 21/21 on kind with mail checks; `tilt ci` green) |

### Decisions of 2026-11-06 (product owner)
15. **Fitness norms (WP27) stay**: FitBack 2023 for the beep test and the "20 cm = toes" sit-and-reach scale are kept.
16. **Audit actor masking → WP38.** Academy ADMINs keep reading the super admin's free-text `reason`; platform actors
    are shown to them as "Platform administrator" (no subject, person or name). The super admin's view is unchanged.
17. **Clearing fields → WP39.** Update requests get a `clear` list of property names (absent/null = unchanged, named in
    `clear` = set to null). Repository convention (ADR-0032); athlete adopts it now, core and game when they need it.
18. **Gateway rate limits → WP40.** Global rate limiting (Envoy rate-limit service + Redis) replaces the per-replica
    local limits (ADR-0033). No gateway body-size limit: the services' 2 MB limit is the control (accepted).
19. **Academy time zone → WP41.** `/me` already carries `authz.timezone` per membership (WP2c); the web reads it from
    there and drops the tenant-profile call. No contract change.
20. **Test types → WP39.** A custom type's `code` can be changed; a custom type can be deleted unless results reference
    it (409).
21. **Demo mock → WP41.** Mock mode serves `/platform/*` and `/api/athlete/*` so every screen is reachable in the demo.
22. **kind gaps → WP42.** The e2e journey runs the mail checks on kind through Mailpit's API; `tilt ci` is re-run
    against the Gateway API chart and fixed.
23. **Podman VM clock drift**: the hook scripts resync the VM clock before each check (done 2026-11-06,
    `scripts/hooks/_common.sh`); no manual step. `ApprovalPayload.empty()` is deleted in WP38.

## Plan (2026-11-06, third round)
Decided in the second interview of 2026-11-06 (decisions 24–33). Same mechanics; the `dart format` pass runs alone at
the end because it touches every web file. **All nine are done**: merged into `main` on 2026-11-06 in the order WP50,
WP48, WP43, WP45, WP46, WP44, WP51, WP47, WP49 (WP44 rebased on WP45 and re-verified).

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP43 | json-schema-validator 3.x migration (Dependabot #3) | Opus | Done (not migrated: stays 2.0.8, Dependabot ignores the major, #3 closed; migration recorded) |
| 1 | WP46 | Gateway: Redis ACL for the rate-limit service, per-second burst cap | Opus | Done (ADR-0033 amended; chart 0.4.0) |
| 1 | WP48 | Web: injury edit dialog | Sonnet | Done (no contract change) |
| 1 | WP50 | GitHub Actions pinned to commit SHAs | Sonnet | Done (31 refs in four workflows) |
| 2 | WP44 | Core adopts the `clear` list (ADR-0032) | Opus | Done (ADR-0032; core 2.7.0) |
| 2 | WP45 | Game adopts the `clear` list (ADR-0032) | Sonnet | Done (ADR-0032; game 2.2.0) |
| 3 | WP47 | Web: demo mock parity (shared rosters, role filtering) | Sonnet | Done (no contract change; web 668 tests) |
| 4 | WP49 | Web: `dart format` policy (80 columns) and CI check | Sonnet | Done (`just web-format-check` in CI) |
| 3 | WP51 | `wp-round` skill: how a round is planned and run; CLAUDE.md pointer; HANDOVER conventions trimmed | Opus | Done (`.claude/skills/wp-round`) |

### Decisions of 2026-11-06, second interview (product owner)
24. **Dependabot.** Green PRs are merged (done: #1 actions, #2 Maven minor/patch, #4 cupertino_icons 2.0; the
    regenerated Dart clients differed only by whitespace). #3 (json-schema-validator 3.x) is fixed by migration → WP43
    (outcome: not migrated, the strict validator still needs 2.x; see Resolved).
25. **`.claude/skills/flutter-feature/SKILL.md`** front-matter quoting: committed.
26. **ADR-0032 everywhere** → WP44 (core 2.7.0), WP45 (game 2.2.0): null = unchanged, `clear` empties.
27. **Gateway hardening** → WP46: Redis ACL for the rate-limit service and a per-second rule next to the per-minute
    one so a minute-boundary burst cannot double the limit.
28. **Demo mock parity** → WP47: one roster source for the three mocks, role filtering per the authz matrix, data for
    every demo academy.
29. **Injury edit dialog** → WP48.
30. **Dart formatting** → WP49: default `dart format` (80 columns) for `apps/web` (not the generated packages), CI
    check.
31. **Actions pinned to commit SHAs** → WP50; Dependabot maintains them. The kind runbook's 18080 port-forward clash
    with Tilt stays as documented.
32. **Audit storage**: the stored audit row keeps the super admin's subject (accountability); only the academy read
    path masks it (WP38). Accepted. S-08 (`tilt ci` with core) is Implemented, as the docs pass recorded.
33. **Orchestration as a skill → WP51.** The round procedure (interview, briefs, waves, models, merge protocol, docs
    pass) becomes `.claude/skills/wp-round`; CLAUDE.md keeps one pointer line per skill; HANDOVER keeps state and
    environment facts only; memory keeps what the repo cannot derive.

## Plan (2026-11-06, fourth round)
Decided in the third interview of 2026-11-06 (decisions 34–51). Same mechanics (`wp-round` skill). One kind user
per wave; the web is owned by one WP per wave; wave 4 and 5 are the v2 events work. **All twenty are done**: merged
into `main` on 2026-11-06 in the order WP64, WP55, WP52, WP60, WP63, WP56, WP58, WP53, WP70, WP59, WP65, WP61, WP57,
WP54, WP62, WP66, WP67, WP69, WP68, WP71 (history order; WP71 added by the orchestrator after the WP67/WP69
handovers).

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP52 | Web: match edit, jersey removal, member data and academy contact edits | Sonnet | Done (no contract change; web 690 tests) |
| 1 | WP56 | Realm and services: token audience per service (F-14), refresh-token rotation (F-08) | Opus | Done (ADR-0034; common 1.1.1; F-08, F-14 fixed; e2e 23/23) |
| 1 | WP58 | Core: no-op PATCH audit rows, ended-season team ids, logins for guardians | Opus | Done (ADR-0024 amendment; core 2.8.0; mutation 99.8 %) |
| 1 | WP60 | Game: feed visibility filter in SQL | Opus | Done (ADR-0030 amendment; 4 statements per page; game 324 tests) |
| 1 | WP63 | kind: proofs re-run on chart 0.4.0 (2 replicas, tilt ci, controller restart) | Sonnet | Done (no code change; all proofs passed, journey 21/21 on kind) |
| 1 | WP64 | CI: NVD cache on success only, dependency-check findings reviewed | Sonnet | Done (cache saved on success; 2 CPE false positives suppressed) |
| 2 | WP53 | Web: demo mock role-filtered core reads, COACH on staff, persistence | Sonnet | Done (no contract change; web 713 tests) |
| 2 | WP55 | CI: browser smoke and login round trip on the runner | Sonnet | Done (`web-browser` in `ci`, login round trip in `e2e`; Chrome 157) |
| 2 | WP57 | Keycloak: CSP headers, password blocklist, optional OTP | Opus | Done (ADR-0038; ASVS 6.2.4 met; F-24 fixed) |
| 2 | WP59 | Core 3.0.0: remove the deprecated `resendTenantAdminInvitation` alias | Opus | Done (ADR-0035; core 3.0.0) |
| 2 | WP61 | Athlete: training-plan templates in es/en/id | Opus | Done (athlete 2.2.0; mutation 100 %) |
| 2 | WP65 | Chart: Secrets from the External Secrets Operator | Opus | Done (ADR-0012 amendment; chart 0.5.0; 14/14 synced on kind) |
| 3 | WP54 | Web: PWA installability, airplane-mode cold start, F-07 cache keys | Sonnet | Done (Lighthouse PWA score 1; airplane-mode check green; F-07 fixed; web 777 tests) |
| 3 | WP62 | Athlete: remaining fitness-norm placeholders | Opus | Done (475/630 cited; athlete 679 tests, mutation 100 %) |
| 3 | WP66 | Events infra: Redpanda in compose, chart and kind; Dev Services | Opus | Done (ADR-0036; chart 0.6.0; kind smoke 35 checks) |
| 4 | WP67 | Core: outbox publisher and the event contracts | Opus | Done (ADR-0008 amendment; 7 event schemas; core 871 tests, mutation 99.6 %) |
| 5 | WP68 | Game: roster replica from core events behind `RosterPort` | Opus | Done (ADR-0037; game 411 tests, mutation 99.5 %; e2e 23/23 on replica) |
| 5 | WP69 | Athlete: roster replica from core events behind `RosterPort` | Opus | Done (athlete 790 tests, mutation 100 %; e2e 23/23 on replica) |
| 2 | WP70 | Web: public landing page (teaser, features, roadmap, invitation request placeholder) | Opus (copy by Fable) | Done (no contract change; web 724 tests) |
| 6 | WP71 | Chart: services wired to the broker behind `events.enabled`, outbox and replicas proven on kind (orchestrator addition after the WP67/WP69 handovers: no WP owned the chart) | Opus | Done (chart 0.7.0; kind smoke 46 checks, athlete replica flip proven) |

### Decisions of 2026-11-06, third interview (product owner)
34. **Web edits → WP52**: match edit dialog, jersey removal, member personal data, academy contact.
35. **Demo mock → WP53**: role-filtered core reads, the demo COACH on the staff list, changes persisted in the
    browser with a reset action.
36. **PWA → WP54**: Lighthouse installability (from a container, no Node on the host), scripted airplane-mode cold
    start, F-07 cache keys by tenant + person.
37. **Browser checks in CI → WP55**: mock-mode smoke in `ci`, login round trip in `e2e`.
38. **Token audience and refresh rotation → WP56** (F-14, F-08; ADR-0034).
39. **Keycloak hardening → WP57**: CSP headers (ZAP acceptances removed), password blocklist, OTP optional for
    everyone (no breached-password extension; ADR-0038).
40. **Core fixes → WP58**: no-op PATCH writes no audit row; ended seasons leave `staffTeamIds`/`playerTeamIds`;
    guardians added with an e-mail get a login with a temporary password (core 2.8.0).
41. **Deprecated alias removed → WP59**: core 3.0.0 (ADR-0035).
42. **Feed filter in SQL → WP60.**
43. **Template i18n → WP61** (athlete 2.2.0).
44. **Fitness norms → WP62**: another research pass on the 260 uncited rows.
45. **kind proofs → WP63**: 2 replicas, `tilt ci`, the controller-restart branch, on chart 0.4.0.
46. **CI → WP64**: NVD cache saved on success only; dependency-check findings below the gate reviewed once.
47. **External Secrets Operator → WP65** (ADR-0012 amendment).
48. **v2 events start → WP66, WP67, WP68, WP69**: Redpanda (ADR-0036), core outbox publisher with event contracts
    in `libs/contracts/events`, game and athlete replicas behind `RosterPort` with `hoops.roster.source` (ADR-0037).
    Not started: billing, the purge job (stay in v2).
49. **Envoy Gateway descriptor collision**: the orchestrator drafts the upstream issue text; the owner files it.
50. **Landing page → WP70.** The anonymous root of the web app becomes a marketing landing page: teaser of what the
    product does, basketball-only positioning, feature areas, roles, why it costs less, roadmap teaser, and two
    calls to action (request an invitation, sign in). The copy (es/en/id) is written by the orchestrator in
    `docs/marketing/landing-copy.md` and used verbatim; an Opus agent builds the page.
51. **Invitation-only sign-up (follow-up, not scheduled).** The landing form is a placeholder for now. The real
    flow: a visitor requests an invitation with name, e-mail, role (academy admin, coach or parent; players cannot
    request a new academy) and academy name (validated against existing academies); the super admin gets a
    workbench of pending requests and accepts or rejects; accepting runs the existing "create academy" logic
    (temporary password, fields prefilled from the request). Open question: what happens when the request comes
    from a parent or a coach rather than an admin (who becomes the academy's ADMIN?). See the Open item.

## Plan (2026-11-06, fifth round)
Decided in the fourth interview of 2026-11-06 (decisions 52–63 below). Same mechanics (`wp-round` skill). The web is
redesigned this round: one design-system WP first, then one WP per feature area; one kind user per wave; whole-tree
passes (mutation, security fixes) run last and alone. **All eighteen are done** (WP79 was not used): merged into
`main` on 2026-11-06/07 in the order WP72, WP75, WP87, WP78, WP74, WP83, WP81, WP73, WP89, WP86, WP80, WP76, WP82,
WP85, WP90, WP77, WP88, WP84 (history order; commits in `docs/HANDOVER.md`).

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP72 | Web: design system (tokens, theme, shared widgets, shell) to the landing-page look | Opus | Done (ADR-0040; web 865 tests; 21 new + 16 re-recorded goldens) |
| 1 | WP78 | Athlete: session references any plan directly; exercise search inside templates and quick-add | Opus | Done (ADR-0041; athlete 2.3.0; mutation 100 %; web 890 tests; e2e 23/23) |
| 1 | WP81 | Core: producer recovery, `.removed` events on deletion, backfill and shadow period | Opus | Done (core 3.1.0 backfill op; producer reset; .removed types; core 887 tests, mutation 98.8 %; e2e 23/23 both replicas) |
| 1 | WP83 | CI: SAST (CodeQL, Semgrep, find-sec-bugs) and DAST (ZAP API scan, full scan on kind) gates, findings triaged | Opus | Done (ADR-0045; SpotBugs in verify; CodeQL + Semgrep + ZAP API gates; findings SD-01..SD-08 for WP84) |
| 1 | WP87 | Chart: Reloader on Secret rotation, remaining kind proofs, rate-limit load guard, Testcontainers flake | Opus | Done (chart 0.8.0 Reloader; ADR-0012 amendment; flake root cause; kind proofs moved to WP86 step 0) |
| 2 | WP73 | Web redesign: training, plans, sessions, health and fitness screens | Opus | Done (web 918 tests on the combined tree; kit ListRow details; 10 goldens) |
| 2 | WP74 | Web redesign: live match, match list and match statistics screens | Opus | Done (web 910 tests on the combined tree; 14 match goldens; kit SheetAction key) |
| 2 | WP75 | Web redesign: admin, platform, auth, profile and shell screens | Sonnet | Done (web 877 tests; kit IconTile; platform usage goldens) |
| 2 | WP80 | Season history: read-only access to past seasons for former staff and admins (core, game, athlete, web) | Opus | Done (ADR-0042; core 3.2.0, game 2.3.0, athlete 2.4.0; combined verify green; mutation core 98.8 / game 99.6 / athlete 100) |
| 2 | WP86 | Chart: OpenTelemetry collector, services' logs and traces exported, proven on kind | Opus | Done (ADR-0046; chart 0.9.0; WP87 six kind proofs run; trace Envoy→core→game/athlete) |
| 2 | WP89 | CI: scheduled bump of image digests, chart image tags and kind pins | Sonnet | Done (bump-pins.yml weekly; 12 pins; 5 outdated found) |
| 3 | WP76 | Web: gaps bundle (account console link, template refetch on language, match edit from the list, profile edits, guardian password, sit-and-reach hint) | Sonnet | Done (web 959 tests; 7 items; past-seasons selector) |
| 3 | WP82 | Game + athlete: replica housekeeping (applied/parked retention), `.removed` for every aggregate | Opus | Done (ADR-0037 amendment; game V6 / athlete V9; retention jobs; Kafka Dev Services off in tests; game 450 / athlete 870 tests) |
| 3 | WP85 | Security logging: Keycloak login events, authz-failure events in the services, SBOM in CI | Opus | Done (ADR-0043; security events + metric; realm events 30 d; SBOM per image; combined verify 0 failures) |
| 3 | WP90 | Invitation-only sign-up: request API, super admin workbench, landing form wired, rejection mail | Opus | Done (ADR-0044; core 3.3.0, V17; core 968 tests, mutation 98.9 %; web 997; e2e 25/25 with mails) |
| 4 | WP77 | Landing: language switch in the header, screenshots per locale re-captured from the redesigned app | Sonnet | Done (header language menu; 12 per-locale screenshots; web 1005 tests; Lighthouse PWA 1) |
| 4 | WP88 | Mutation round: wider PIT scope, baselines raised, Dart mutation tool for the web rule code | Opus | Done (PIT common 210/211, core 777/778, game 548/550, athlete 687/687; Dart tool 430/430; web 1077 tests on the combined tree) |
| 5 | WP84 | Security fixes: every SAST/DAST finding of WP83 fixed or accepted, review file updated | Opus | Done (SD-01..SD-08: 7 fixed, SD-03 accepted; e2e 26/26; all gates green) |

### Decisions of 2026-11-06, fourth interview (product owner)
52. **UI redesign → WP72, WP73, WP74, WP75 (WP77 at the end)**: the whole app takes the landing page's look this
    round: a design system first (tokens, theme, shared widgets, shell; ADR-0040), then every feature area; goldens
    re-recorded per feature; the landing screenshots re-captured only at the end.
53. **Session plans → WP78**: a session item references any plan directly (tenant plan or global template) by id; no
    assignment needed; assignment stays as an optional shortcut (pre-fills suggestions); templates stay read-only
    (copy to edit, as today). Athlete 2.3.0.
54. **Exercises → WP78 now, catalogue next round**: this round the plan/session search finds an exercise inside a
    template (typing "cooper" finds it) and one or several template items can be quick-added to a session or plan
    without going through the template. Next round: an exercise catalogue as its own entity (global localised ones
    plus tenant-defined), templates referencing it (athlete 3.0.0). Templates stay as curated collections.
55. **SAST and DAST → WP83 (tools), WP84 (fixes)**: all of them: CodeQL (Java, security-extended), Semgrep (Java and
    Dart rulesets, container), SpotBugs/find-sec-bugs in `verify`, a ZAP API scan per service driven by the OpenAPI
    contracts with a logged-in token in CI, a ZAP full scan against nginx/Keycloak on kind by hand; findings fixed in
    a second, last WP and recorded in the review file.
56. **Mutation round → WP88**: extract pure rules so PIT covers use cases and container-only code; baselines raised
    to the current scores (core 99.6, game 99.5, athlete 100); a Dart mutation tool (no Node) for the web rule code
    with its own baseline; survivors killed.
57. **Landing language and screenshots → WP77**: language switch moves to the header; screenshots stay PNGs,
    captured per locale (es/en/id) from the redesigned app at the end of the round. The existing PNGs are the
    reference for the design system and are not modified before WP72 is complete. (Live mock screens were judged
    too slow for the landing page.)
58. **Sign-up → WP90**: anyone with an admin, coach or parent role may request a new academy; on acceptance the
    requester becomes the academy's first ADMIN; rejection sends an e-mail with the reason; players never request.
    ADR-0044.
59. **Events hardening → WP81, WP82**: the core producer recovers by itself after a failed first SASL login (no
    rollout restart on a fresh install); deletions publish `.removed` events for every aggregate; a core backfill
    appends one `.changed` per aggregate older than WP67 and a documented shadow period measures parked and lag; the
    default stays `rest` (the flip is a later decision). Replica `applied_event` and `parked_event` get retention jobs.
60. **ASVS gaps → WP85, WP86**: Keycloak realm login events with retention and structured authorization-failure
    events in the services (16.3.1, 16.3.2; ADR-0043); CycloneDX SBOM for the images in CI; an OpenTelemetry collector
    in the chart with logs and traces exported (16.4.3; ADR-0046). Breached-password check not now.
61. **Web gaps → WP76**: one Sonnet WP after the redesign: account-console link, templates refetch on language
    change, match edit from the list tile, self-service name and locale edits, guardian temporary password from the
    member page, sit-and-reach unit hint.
62. **Season history → WP80**: past seasons' teams, matches, attendance and health records are readable (never
    editable) by the coaches who were staff then and by admins; a "past seasons" selector in the web lists. ADR-0042.
63. **Infra → WP87, WP89**: Stakater Reloader (pinned) restarts the pods that read a rotated Secret (closes the
    three rotation open points; ADR-0012 amendment); the kind proofs not yet run (events off, game flip, `tilt ci`,
    `--eso` with events, `up.sh --eso --deploy`); a load guard in `ratelimit-check.sh`; the Testcontainers flake;
    a scheduled bump of image digests, chart image tags and kind pins. Optimised Keycloak image not now.

## Plan (2026-11-10, sixth round)
Decided in the interview of 2026-11-10 (decisions 64–74 below). Same mechanics (`wp-round` skill), with two changes:
at most four building agents per wave (the 2-CPU Podman VM), and every brief names the model *and* the reasoning
effort of its agent. Core carries one WP per wave (WP91, then WP96); WP92 carries its own web part because athlete
3.0.0 is breaking; WP100 is the only kind user; WP103 runs on compose after kind is gone; the docs pass is last.
Found while planning: the weekly `bump-pins` workflow failed on its first scheduled run (2026-11-09, run
42629848979, skopeo "Exec format error": an arm64 digest on the amd64 runner) → WP93.

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP91 | Core: `GET /platform/users`, own-name edit in `PATCH /me`, events-off producer switch, `ContainerStarts` in core | Opus · high | Done (core 3.4.0, V18; ADR-0029 amendment; core 1029 tests, mutation 779/780; `CORE_OUTBOX_ENABLED`) |
| 1 | WP92 | Athlete + web: exercise catalogue (athlete 3.0.0), quick-add in the new-session dialog and plan editor | Opus · high | Done (ADR-0047; athlete 3.0.0, V10; athlete 1000 tests, mutation 713/713; web 1146) |
| 1 | WP93 | Tooling: bump-pins multi-arch pin, hook false positive with a shell test, Podman machine playbook + doctor | Sonnet · medium | Done (skopeo index pin; hook matcher 49 cases; Podman playbook + doctor) |
| 1 | WP94 | Docs: ER and class diagrams per service, generated and drift-checked | Sonnet · medium | Done (three model pages; `just diagrams`, `diagrams-check`; CI job) |
| 1 | WP95 | Web leftovers: kit follow-ups, Indonesian bottom nav, audit label, landing screenshots out of the precache | Sonnet · medium | Done (web 1091 tests; kit follow-ups; "Laga"; precache en only) |
| 2 | WP96 | Core: preferred jersey number with carry-over, free numbers; server-side CSV exports (roster, audit log) | Opus · high | Done (ADR-0048; core 3.5.0, V19; core 1163 tests, mutation 925/926) |
| 2 | WP97 | Web: browser-built exports for player stats, box score and team calendar (CSV, deferred XLSX, ICS) | Sonnet · high | Done (web 1372 tests; `excel_community` deferred, not precached) |
| 2 | WP98 | Events flip: `replica` by default in game and athlete, drift check, shared replica code, e2e await | Opus · high | Done (ADR-0037 amendment; `just events-drift`; common 403, game 467, athlete 999 tests; e2e 26/26 on replica) |
| 2 | WP99 | Web: context switcher, application admin hub, own-name edit | Sonnet · high | Done (ADR-0049; `/app-admin` routes; web 1250 tests) |
| 3 | WP100 | Chart and kind: replica default, core SMTP, Envoy Gateway v1.10.0, pending proofs, chart 0.10.0 | Opus · high | Done (chart 0.10.0, keycloak 0.6.0, hoops-service 0.8.0; Envoy Gateway v1.10.0; kind proofs; ADR-0031, ADR-0033 amendments) |
| 3 | WP101 | Web: jersey preference and assignment dialogs, roster and audit export buttons | Sonnet · medium | Done (web 1436 tests; core Dart package 3.5.0) |
| 4 | WP103 | Seed a test academy through the real API (`just seed-academy`) | Sonnet · medium | Done (`just seed-academy`; 23 logins; run in the main checkout, drift check equal) |
| 5 | WP102 | Docs pass | Opus · medium | Done (HANDOVER, FOLLOW-UPS, README, conformance V-01 Implemented, roadmap, architecture, ADR index, guides es/en/id) |

### Decisions of 2026-11-10, fifth interview (product owner)
64. **Scope of the round → WP91–WP103**: the four owner-requested features (super admin hub, jersey numbers,
    exports, exercise catalogue) and four hygiene threads (tooling fixes, chart and kind, model diagrams, the
    leftovers bundle) in one round.
65. **Round size**: at most four building agents per wave; docs-only and script-only agents on top.
66. **Events flip now, with a drift check → WP98, WP100**: `replica` becomes the default roster source of game and
    athlete without the shadow period over days of ADR-0037 (the replica is fresher than the 30 s REST cache; the
    risk is silent divergence, answered by a reconciliation command that compares core's rows with each replica).
    `rest` stays as the fallback switch.
67. **Export formats → WP96, WP97, WP101**: CSV (UTF-8 with BOM) for every export; ICS for the team calendar; a
    real `.xlsx` for the browser-built exports (team calendar, player stats, box score). PDF later.
68. **Export side, hybrid**: the team roster with guardians and the audit log are produced by core, audited and
    rate-limited; player stats, box score and the team calendar are built in the browser from JSON already loaded.
69. **XLSX library on demand only**: loaded when the user asks for an Excel export (Dart deferred import), never in
    the initial bundle and not precached.
70. **Jersey preference → WP96, WP101**: ADMIN and COACH set a player's preferred number; PARENT and PLAYER may
    set it as a wish for their linked or own player; staff decide the real number on assignment.
71. **Super admin navigation → WP91, WP99**: one context switcher lists each academy of the login (e.g. "Hangtuah",
    "Dewa United", "Baskonia") plus "Application admin" for a super admin, each with its own menu; the application
    admin context is a hub (Academies, Users, Pending approvals with a badge, Audit trail, Billing placeholder).
    WP99 first finds out why `superadmin@hoops-academy.com` lands on the audit trail.
72. **Exercise catalogue → WP92** (closes decision 54): the seeded global templates' distinct items become
    localised catalogue exercises (plus the Cooper test) and templates reference them; tenant plan and session items
    keep their own text and gain an optional exercise reference. Athlete 3.0.0, ADR-0047.
73. **Own data → WP91, WP99**: a non-admin member edits their own first and last name; the e-mail stays with the
    admin.
74. **Test academy seed → WP103** (owner's addition to the plan): "Test Academy" created through the real API with
    `testadmin1..2`, `testcoach1`, `testparentplayer1..10` each linked to `testplayer1..10` (players with logins),
    one team with the ten players; every login active with the final shared password `TEST_ACADEMY_PASSWORD` kept
    in `.env`, where the script also records the usernames (`TEST_ACADEMY_USERS`). Sonnet · medium instead of the
    Haiku · max first written (accounts, passwords and tenant data need judgement).

## Plan (2026-11-14, seventh round)
Decided in the interview of 2026-11-14 (decisions 75–85 below). Same mechanics (`wp-round` skill; at most four
building agents per wave; model and effort in every brief). Nobody uses kind this round: the cloud slice is code
only. Core carries one WP (WP106); its web part (WP108) waits for the contract and for WP105, which rebuilds the
place where the profile's settings live. WP107 is script-only and uses the compose stack and the services on
8081–8083. WP109 works on the branch `jdk-25`, which is pushed as a draft pull request and **not merged**; only its
handover lands on `main`. Before the round, on `main`: Quarkus platform 3.40.1.2 (c8ae9580) and Flutter 3.50.0 with
the `material_ui` / `cupertino_ui` migration (51f2dd0c). At the start of the round the `images` workflow's Trivy gate
failed on 31 fixable HIGH findings in the service base image (run 43602719552 on d20faf34); de481062 moved to a newer digest and runs `microdnf -y
update`, which leaves 14 (`krb5-libs`, fix not yet in the UBI repositories), so `images` stays red (Pending user
actions). **All done**: WP105, WP107, WP104, WP106, WP108 merged into `main` on 2026-11-14 in that order; WP109 is on
the branch `jdk-25` (draft pull request #7), only its handover is on `main`.

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP104 | Infra: OpenTofu module for one k3s VM on Alibaba Cloud (Jakarta), cloud values for the chart; code only | Opus · high | Done (ADR-0050; `just tofu-check` 25 tests on a mocked provider; nothing applied) |
| 1 | WP105 | Web: light / dark / system theme; language and theme in the avatar menu | Sonnet · high | Done (web 1454 tests; avatar menu; 4 new + 6 re-recorded goldens) |
| 1 | WP106 | Core: roster export for current staff only; given and family name in `/me` | Opus · high | Done (core 3.6.0; ADR-0048 amendment; 3388 tests, core mutation 925/926) |
| 1 | WP107 | Seed: demo data in the Test Academy that looks like the landing screenshots | Sonnet · medium | Done (`just seed-academy` demo phase; idempotent; drift check equal) |
| 2 | WP108 | Web: exercise catalogue for PARENT and PLAYER; own-name form on given / family name; export button rule | Sonnet · medium | Done (web 1466 tests; `/training/exercises`; 1 new golden) |
| 2 | WP109 | JDK 25 on the branch `jdk-25` (draft pull request, not merged) | Opus · high | Done on the branch (3388 tests and all mutation baselines on JDK 25; ADR-0003 amendment; not merged) |
| 3 | WP110 | Docs pass | Opus · medium | Done (HANDOVER, FOLLOW-UPS, README, conformance, roadmap, architecture, ADR index, guides es/en/id) |

### Decisions of 2026-11-14, sixth interview (product owner)
75. **Scope of the round → WP104–WP110**: the cloud deployment first slice, the theme switch, demo data, JDK 25 and
    three ride-alongs (decisions 82–84). The observability backend (one Grafana pod instead of the in-memory Jaeger
    on kind) waits; the landing screenshots are not recaptured this round.
76. **Cloud provider → WP104**: Alibaba Cloud, Jakarta region (international site, never a mainland region: ICP
    filing, and ghcr.io / quay.io pulls are slow or blocked there).
77. **Code only this round → WP104**: no account, no API key, no server. The module is proven with `tofu fmt`,
    `tofu validate` and `tofu test` against mocked providers, the chart values with a render snapshot. A real
    `tofu apply` is next round.
78. **Name of the test deployment → WP104**: no domain yet; a free wildcard DNS name derived from the server's
    address (sslip.io style). OpenTofu manages no DNS record.
79. **Theme and language → WP105**: the user chooses light, dark or system (default: system), remembered in the
    browser like the language. Language and theme move together from the profile screen to the menu behind the
    avatar, reachable from every screen; the landing header keeps its own pickers (language, and now theme).
80. **Demo data → WP107**: the existing Test Academy (WP103) is extended, no second academy; its data should look
    like the landing screenshots so the design can be checked against a real backend.
81. **JDK 25 → WP109**: done this round on a dedicated branch, pushed as a draft pull request so CI proves it; not
    merged into `main` until the owner says so.
82. **Exercise catalogue for families → WP108**: PARENT and PLAYER can browse the catalogue in the web app (the API
    already allows it). Closes the open decision of WP92.
83. **Roster export → WP106, WP108**: the roster CSV with the guardians' contact data is for the team's current
    staff and ADMIN only; a former coach keeps the screens of an ended season (ADR-0042) but not the export.
    ADR-0048 amendment. Closes the open decision of WP96.
84. **Given and family name in `/me` → WP106, WP108**: core returns them per membership (core minor); the web's
    "Your name" form stops splitting the display name.
85. **Models**: Opus · high for the OpenTofu module, core and JDK 25 (infra, authorisation, the whole build);
    Sonnet · high for the shell change of WP105 (goldens in two themes); Sonnet · medium for the seed script and the
    routine web of WP108; Opus · medium for the docs pass.

## Plan (2026-11-15, eighth round)
Decided in the interview of 2026-11-15 (decisions 86–103 below). Same mechanics (`wp-round` skill; at most four
building agents per wave; model and effort in every brief). The round builds both services of ADR-0051: `pdf-service`
(Rust) first, then `finance-service` (Go) through to its web screens. The chart is touched by one WP per wave, which
is also that wave's kind user: WP111 (chart 0.11.0), WP118 (0.12.0), WP120 (0.13.0). The PMD gate lands in wave 1,
before any Java change of the round, so waves 2–4 are written under it. The finance contract is written whole in
WP118 (contract first), so the web (WP121) starts one wave later while the Go service is still being filled
(WP119, WP123). No cloud apply this round (decision 88). **All done**: merged into `main` on 2026-11-15 and
2026-11-16 in this order: WP112, WP115, WP113, WP114, WP111, WP116, WP117, WP118, WP122, WP120, WP121, WP119, WP124,
WP123; then the docs pass WP125. Fixes and additions by the orchestrator at merge time (no work package) are under
"Resolved", "Eighth round".

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP111 | pdf-service in Rust: match sheet and team roster, toolchain through just, CI, images, chart, Tilt | Opus · high | Done (ADR-0052; `pdf.yaml` 1.0.0; chart 0.11.0; 100 Rust tests, Maven 3,392; kind proof; realm audience mappers follow on `main`) |
| 1 | WP112 | Security docs: LINDDUN privacy threat model | Opus · medium | Done (`docs/security/privacy-threat-model.md`; findings P-01..P-13, P-01..P-05 before real academies) |
| 1 | WP113 | Build: PMD and CPD maintainability gate in `verify` | Opus · medium | Done (ADR-0053; PMD 7.29.0 + CPD in `verify`; 3,392 tests; 5 PMD and 1 CPD exclusions) |
| 1 | WP114 | Images: Java services on a distroless Java 25 base | Opus · medium | Done (ADR-0054; `gcr.io/distroless/java25-debian13:nonroot` by digest; Trivy 0 HIGH locally; kind and amd64 not proven) |
| 1 | WP115 | Small fixes: language and theme on the academy chooser, compose nginx limits, audit wording | Sonnet · medium | Done (web 1507 tests; 4 chooser goldens; nginx 10/min + 2/s on exports and academy requests) |
| 2 | WP116 | Core: team roster PDF through pdf-service; team name on the audit `team` target | Opus · high | Done (core 3.7.0; ADR-0048 and ADR-0034 amendments; 3,453 tests, core mutation 932/933; real pdf-service call not run) |
| 2 | WP117 | Game: match sheet PDF through pdf-service; start guard for `replica` without consumer | Opus · high | Done (game 2.4.0; ADR-0048 amendment; migration V7 academy name; 3,526 tests, game mutation 555/557; real pdf-service call not run) |
| 2 | WP118 | finance-service in Go: toolchain, isolation harness, whole contract, settings and fee plans, chart | Opus · high | Done (ADR-0055, ADR-0056; `finance.yaml` 1.0.0; chart 0.12.0; 133 Go tests; kind proof; 17 operations still 501 for WP119 / WP123) |
| 3 | WP119 | Finance: roster replica, dues (manual and job), payments, coach and family reads | Opus · high | Done (ADR-0056 amendment; migrations V10–V12; contract unchanged 1.0.0; 165 Go tests; 8 operations still 501 for WP123) |
| 3 | WP120 | Observability: one Grafana LGTM pod on kind and compose, dashboards | Opus · high | Done (ADR-0046 amendment; chart 0.13.0; `grafana/otel-lgtm` 0.41.0 by digest; kind proof incl. core → pdf-service trace; no database spans; `tilt ci` not run) |
| 3 | WP121 | Web: Finance area for ADMIN (settings, fee plans, dues, payments) | Sonnet · high | Done (web 1687 tests with WP122; Finance under the admin hub; 16 finance goldens; against the mock only) |
| 3 | WP122 | Web: PDF buttons for the match sheet and the team roster | Sonnet · medium | Done (web 1542 tests; PDF buttons on team detail and live match; 13 goldens re-recorded; no real browser check) |
| 4 | WP123 | Finance: expenses, season balance, CSV exports; e2e journey and ZAP for finance and the PDFs; demo data | Opus · high | Done (ADR-0056 amendment; no 501 left; migrations V20–V22; 204 Go tests; journey 32 steps green on compose incl. both real PDF calls; finance ZAP scan and seed not run locally) |
| 4 | WP124 | Web: finance expenses, balance, exports; coach status view; family dues | Sonnet · high | Done (web 1801 tests; expenses, balance, exports; coach status on the team; family dues tab; against the mock only) |
| 5 | WP125 | Docs pass | Opus · medium | Done (HANDOVER, FOLLOW-UPS, README, conformance, roadmap, architecture, ADR index, privacy model status, release runbook, guides es/en/id; CI observed) |

### Decisions of 2026-11-15, seventh interview (product owner)
86. **Scope of the round → WP111–WP125**: `pdf-service` (Rust), `finance-service` (Go) whole, the PMD gate, the
    LINDDUN privacy threat model, the observability backend, a new base image and the small fixes. Not this round: the
    landing screenshots, the Users area depth.
87. **`images` red → WP114**: neither wait nor accept the 14 `krb5-libs` findings: the three Java services move to a
    distroless Java 25 base image, pinned by digest. ADR-0054.
88. **Cloud apply**: the account is not prepared; the first real `tofu apply` stays a pending user action.
89. **How a PDF is made → WP111, WP116, WP117**: the service that owns the data calls `pdf-service` and returns the
    PDF (game: match sheet / box score; core: team roster), with the audit record of an export. `pdf-service` gets no
    gateway route and is never called by the browser. ADR-0051 amendment (§3 and §5).
90. **PDF scope → WP111, WP116, WP117, WP122**: the service, both sheets in es / en / id, and PDF buttons next to the
    existing export buttons in the web app.
91. **Observability → WP120**: one Grafana all-in-one pod (traces, logs, metrics, Grafana) behind the existing
    collector, replacing the in-memory Jaeger on kind and offered as a compose profile; a few provisioned dashboards.
    ADR-0046 amendment.
92. **Finance depth → WP118, WP119, WP121, WP123, WP124**: the whole service and its web screens this round.
93. **Due periods → WP118, WP119**: each fee plan chooses its cadence: monthly, quarterly or once per season.
94. **Currency → WP118**: one ISO 4217 currency per academy, set in its finance settings, amounts in minor units, no
    conversion; fixed once the first due exists.
95. **Payments → WP119**: a due is paid in full by one hand-recorded payment (no partial payments, no refunds); a
    wrong payment is voided with a reason and the due is open again.
96. **Finance roles → WP118, WP119, WP123**: ADMIN manages everything. PARENT reads the dues and payments of linked
    players, PLAYER their own. A team's current COACH reads who of the team is up to date (status only, no amounts,
    no expenses, no balance). ASSISTANT_COACH has no access.
97. **Mid-period joins and leaves → WP119**: a due for every period in which the player is on the roster on any day,
    at the full amount; ADMIN may waive an open due or change its amount, with a reason. No proration.
98. **How dues are created → WP119**: both: a daily job creates each period's dues and adds joiners; ADMIN can also
    generate the dues of a plan and period by hand (idempotent, with a preview).
99. **Expense categories → WP118, WP123**: a fixed built-in list (court rental, salaries, kit, tournament fees,
    travel, other), localised in the web; no management endpoints.
100. **Small fixes → WP115, WP116, WP117**: language and theme on the academy chooser, compose nginx `limit_req` for
    the exports and the public academy request, the audit-events wording (WP115); the team name on the audit `team`
    target (WP116); game's start guard for `replica` without its consumer (WP117).
101. **PMD gate → WP113**: `maven-pmd-plugin` and CPD in `verify`, thresholds from today's code. ADR-0053.
102. **LINDDUN → WP112**: `docs/security/privacy-threat-model.md`; its findings become items here.
103. **Models**: Opus · high for the two new services, core, game and the kind work; Opus · medium for PMD, the base
    image, LINDDUN and the docs pass; Sonnet · high for the finance web; Sonnet · medium for the PDF buttons and the
    small fixes.

## Plan (2026-11-23, ninth round)
Decided in the interview of 2026-11-23 (decisions 104–113 below), after a read-only audit of the whole repository for
duplication and inefficiencies (twelve reviewers, six verifiers: 173 findings, 119 confirmed, 49 confirmed with
corrections, 5 already known, none refuted). The audit files are local working material, not committed (decision
111); every brief names its finding IDs (`CORE-01`, `X-03`, …) and every handover ends with an ID-by-ID table, so the
record is in the work packages. Same mechanics (`wp-round` skill; at most four building agents per wave). A wave is
disjoint by area: the three Quarkus services first, each alone in its own module; then the three moves into
`common-quarkus`, one per wave because each touches the library and the services (WP130, WP134, WP137); the web has one
WP per wave (WP129, WP135, WP138); the chart and kind belong to WP136; the realm variable rename (WP139) touches
compose, chart, properties and scripts and runs alone. **All done**: merged into `main` on 2026-11-23 and 2026-11-24
in this order: WP129, WP126, WP127, WP128, WP132, WP133, WP131, WP130, WP135, WP136, WP134, WP138 parts 1 and 2,
WP137, WP138 parts 3 and 4, WP139, WP138 part 5; then the docs pass WP140. Fixes by the orchestrator at merge time are
under "Resolved", "Ninth round".

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP126 | Game: ingest reads the match once, `sync_receipt` dropped, feed cursor race, parked events unique | Opus · high | Done (ADR-0030 and ADR-0037 amendments; migrations V8, V9; game 556 tests, mutation 572/574; feed cursor and parked-twice bugs fixed) |
| 1 | WP127 | Athlete: roster reads per request, tenant zone from the context, the 90 % domain gate, one test group | Opus · high | Done (ADR-0059; migration V11; 90 % domain gate; athlete 1023 tests, mutation 671/671; Monday-dependent test fixed; reactor verify green) |
| 1 | WP128 | Core: guardian-link N+1, outbox sends, one paged-query builder, dead code, test profiles and helpers | Opus · high | Done (ADR-0060; migrations V20, V21; core 1256 tests, mutation 941/942; Quarkus boots 6 → 4; CORE-02 locking, CORE-20, CORET-08 left with reasons) |
| 1 | WP129 | Web: lists read every page (`fetchAll`, one `Pager`), live match stops polling, dead keys | Opus · high | Done (ADR-0061, ADR-0040 amendment; `fetchAll` + one `Pager`; live match disposes; web 1861 tests) |
| 2 | WP130 | Roster replica pipeline once in `common-quarkus` (decoder, consumer, history store) | Opus · high | Done (ADR-0062, ADR-0037 amendment; game migration V10 (`parked_event` shape); services −649 lines, library +663; common 469, game 556, athlete 1025 tests; mutation 414/415, 551/553, 644/644) |
| 2 | WP131 | Finance: test support once, one Postgres per test run, `applied_event` retention, small clean-ups | Opus · medium | Done (ADR-0063; one test Postgres per run; `applied_event` retention; token leeway 0 s; contract guard strict; 167 Go tests; open: 413/415 in `finance.yaml` → WP137) |
| 2 | WP132 | pdf-service: test helpers and contract cache, `tower` to dev, token leeway and Problem names aligned | Sonnet · medium | Done (ADR-0064; token leeway 0 s as Quarkus; Problem slugs follow `ProblemType`; `pdf.yaml` unchanged 1.0.0; 105 Rust tests; PDF-01, 07–10 left with reasons) |
| 2 | WP133 | CI and scripts: concurrency groups, gates run once, pins, composite actions, generator version | Sonnet · high | Done (ADR-0065; concurrency groups; static gates once; six composite actions; `images` without `charts`; pin tests for Go, Rust, Trivy; `gen-api.sh` reads the generator version; 70 script tests) |
| 3 | WP134 | Replica authorisation rule once in `common-quarkus`, under mutation testing | Opus · high | Done (ADR-0066, ADR-0053 amendment; `MembershipRule` in common under PIT, 29/29 mutants; game 500 on a team without season end fixed; common 492, core 1276, game 552, athlete 1025 tests) |
| 3 | WP135 | Web: one home for dates, validators, export buttons, error messages, section states | Sonnet · high | Done (ADR-0067; shared dates, validators, export button, error table, section states; four small bugs fixed; web 1921 tests; no golden changed; six findings partly done with reasons) |
| 3 | WP136 | Chart: library chart for the service sub-charts; one source for the kind and cloud install pins | Opus · high | Done (ADR-0068; chart 0.14.0, library chart `hoops-lib` 0.1.0; renders unchanged; snapshots 1.69 → 0.37 MB; one pins file for kind and cloud; kind proof not green on the loaded VM, repeated in WP139) |
| 4 | WP137 | Common plumbing: Problem exceptions, paging, language, clock, shared properties, poms, test support, vectors | Opus · high | Done (ADR-0069, ADR-0053 and ADR-0014 amendments; `finance.yaml` 1.1.0 (413, 415); 25 shared properties, poms, Problem plumbing, paging, one `PagedQuery`, test support and one copy of the vectors in the library; common 576, core 1259, game 527, athlete 1025 tests) |
| 4 | WP138 | Web: the tests run against the demo mock; the separate test fakes go | Opus · high | Done (ADR-0070; five parts; test fakes 3,565 → 0 lines, only the sync worker's contract fake stays; 18 mock/contract differences decided; web 1954 tests) |
| 5 | WP139 | One name for the realm URL everywhere; one login helper for the scripts; database roles from one list | Opus · high | Done (ADR-0071; `OIDC_AUTH_SERVER_URL` + `KEYCLOAK_ADMIN_URL`; kind smoke 57 checks; e2e 38 on compose) |
| 6 | WP140 | Docs pass | Opus · medium | Done (HANDOVER, FOLLOW-UPS, README, conformance, roadmap, architecture, ADR index, mutation page, skills (X-14), web README; CI observed) |
| 7 | WP141 | Web: the season rollover wizard asks for a target season; the demo mock refuses what core refuses | Opus | Done (ADR-0072; web 1958 tests; added after the round with the owner, 2026-11-24) |

### Decisions of 2026-11-23, eighth interview (product owner)
104. **Scope of the round → WP126–WP140**: everything the audit confirmed: the bugs and gaps found on the way, the hot
    paths, build and CI time, and the duplication, including the large moves. Left alone because deliberate or already
    tracked: the two transactions per finance request (FIN-01), a domain `Sheet` trait in pdf-service (PDF-01), the
    `infra/` copies in the chart (DEP-04; ADR-0022, ADR-0038), the retention job per service (WP98), the passive ZAP
    baseline in `ci.yml` (ADR-0045), ADR-0048's "no new SQL" (CORE-11).
105. **Lists cut at the first page → WP129**: lists a screen needs whole (members, players, guardians, absences, fee
    plans) load every page through one shared `fetchAll`; open-ended lists (audit, dues, feeds) use one shared `Pager`
    widget in place of the four copies. No contract change. ADR-0061.
106. **Roster replica pipeline → WP126, WP130**: game's `parked_event` gets its unique key now (WP126); decoder,
    consumer (one retry and metric policy, one reason limit) and history store move into `common-quarkus` (WP130). The
    retention job stays per service (WP98). ADR-0062 (amends ADR-0037).
107. **Replica authorisation rule → WP134**: written once in `common-quarkus`, used by core, game and athlete, under
    mutation testing once. ADR-0066 (amends ADR-0053, whose argument for per-service copies does not hold for the
    tenant-isolation rule).
108. **Web fake backends → WP138**: the widget tests run against the demo mock (seeded per test); the separate test
    fakes are deleted feature by feature. ADR-0070 (amends ADR-0030).
109. **`game.sync_receipt` → WP126**: dropped (port, adapter, call and table) in a new migration; nothing reads it.
110. **Realm URL → WP139**: one variable for the realm URL and one for the admin base URL in every service, compose,
    the chart, kind, Tilt, the scripts and `.env.example`, with working defaults; the stale `localhost:8180` goes. The
    orchestrator updates the owner's `.env` at merge time. ADR-0071.
111. **Audit files**: `audit/2026-11-23/` stays untracked while the round runs and is deleted at close-out after asking
    the owner; this file and the handovers are the record.
112. **Rules copied across languages (X-11) → WP131, WP132**: the Go and Rust services take the Java services' token
    clock leeway, and pdf-service the Problem type names of `common.yaml`; each side adds a test that reads the value
    from the contract or states the shared number.
113. **Models**: Opus · high for the three services, the three moves into the library, the chart, the realm rename
    and both web WPs that change behaviour or the test base; Opus · medium for finance and the docs pass; Sonnet · high
    for CI and the web duplication; Sonnet · medium for pdf-service.

## Plan (2026-11-24, tenth round)
Decided in the interview of 2026-11-24 (decisions 114–118 below): a short round around the PostgreSQL upgrade the
owner asked for, with four infrastructure and database items that sit next to it. Same mechanics (`wp-round` skill).
The pins go first because the upgrade wants the current CloudNativePG; the database spans touch only the services and
run beside them; the upgrade runs alone (it moves the database under every suite and is the kind user); the trigram
index and the kind and CI hardening follow on the new version; the docs pass closes. At the WP144 merge the
orchestrator moves the owner's compose stack: a dump of the old database outside the repo, the old volume kept, a
fresh volume, the seeds, the checks and the e2e journey; on failure back to the old image and volume. **All done**:
merged into `main` on 2026-11-24 and 2026-11-25 in this order: the hook fix 4ed1a1e4 (orchestrator, below), WP142
(c9daa73e), WP143 (status commit b2e269f5), WP144 (status commit 1781cfcb), WP145 and WP146 (status commit
d6539fc6); then the docs pass WP147. What the orchestrator ran at merge time is under "Resolved", "Tenth round".

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP142 | Infra: apply the outdated pins; the bump script tracks PostgreSQL | Sonnet · high | Done (12 pins applied; bump script tracks PostgreSQL; local stack on Redpanda v26.3.1, e2e 38/38) |
| 1 | WP143 | Services: the SQL calls of every service appear in its traces | Opus · medium | Done (ADR-0074; Maven 3,794 tests; proven in Tempo on compose: 1,660 database spans, no orphan, no value) |
| 2 | WP144 | Database: PostgreSQL 17 to 19 (18.7 if a dependency refuses 19) | Opus · high | Done (ADR-0073; PostgreSQL 19.0; kind smoke 57/57; local stack moved to a fresh volume `hoops_pgdata-19` and reseeded, e2e 38/38; the 17 volume and a dump are kept) |
| 3 | WP145 | athlete: a trigram index for the exercise search | Opus · medium | Done (ADR-0075: no index; measured on 19.0 that under RLS the search cannot use a trigram index, and it runs in under 1 ms) |
| 3 | WP146 | kind and CI: the install waits for Keycloak under load; the skipped shell tests run in CI | Opus · medium | Done (ADR-0076; the four shell tests run in CI; kind probes and waits hardened, smoke 57/57 on a quiet machine; a fresh install under heavy load still misses 15 min on the 2-vCPU VM) |
| 4 | WP147 | Docs pass | Opus · medium | Done (HANDOVER, FOLLOW-UPS, README, conformance, roadmap, architecture, ADR index, release and SAST runbooks, skills; PostgreSQL 19 in the current docs; CI observed) |

### Decisions of 2026-11-24, ninth interview (product owner)
114. **PostgreSQL version** → WP144: 19 (19.0 is published by Docker Hub and CloudNativePG). The package first checks
     Keycloak, Flyway, the JDBC driver, pgx and CloudNativePG against 19; if one refuses it, the whole project lands
     on 18.7 instead. ADR-0073.
115. **The owner's local data** → orchestrator at the WP144 merge: a backup first (a dump outside the repo, the old
     volume kept), then a fresh volume and the seeds. If that fails, back to the backup and another way (dump and
     restore, then `pg_upgrade`). The fresh volume also proves the bootstrap from the one role list (WP139, INF-03).
116. **What rides along** → WP142, WP143, WP145, WP146: the outdated pins including the workflow-file pins, and the
     bump script tracks PostgreSQL's minor; database spans in the traces of core, game, athlete and finance
     (ADR-0074); the trigram index for the exercise search with `pg_trgm` in the bootstrap (ADR-0075); the kind
     install under load and the three shell tests no workflow runs (ADR-0076 reserved).
117. **IDR minor digits**: not this round; the item stays open.
118. **Models**: Opus · high for the upgrade; Opus · medium for the spans, the index, the kind and CI package and the
     docs pass; Sonnet · high for the pins.

## Plan (2026-11-28, eleventh round)
Decided in the interview of 2026-11-28 (decisions 119–124 below), after the owner asked whether the MAESTRO
framework could improve the project's threat modelling. Same mechanics (`wp-round` skill). Wave 1 is three documents
written side by side: the STRIDE model brought up to date with ratings and attack chains, a new MAESTRO model of the
agent-driven build system, and the method ADR with the privacy model refresh and the keep-current rule. The
orchestrator then reads the findings (`TM-`, `AG-`, new `P-`), shows them to the owner and briefs wave 2: the High
and Medium findings get a fix, the rest become open items. The docs pass closes.

**All done**, the ruleset on `main` included (set by the orchestrator after WP155 on 2026-11-29, ruleset 28323411). Wave 1 (2026-11-28) was pushed to
`main` directly: WP148 (75cc0c08), WP150 (28836b5d), WP149 (f74797a6), then the wave-2 briefs and decisions 125–130
(3c15e61a), the last direct push (decision 125). From wave 2 on every change landed by pull request and rebase merge,
in this order (2026-11-28 and 2026-11-29): WP152 (PR #23, head da844937), WP154 (PR #24, 831e7fb9), a fix of the
distroless digests (PR #25, ecadda31), a fix of ZAP 40018 on core's audit export (PR #27, 7e76fae3), WP151 (PR #28,
c5459555), WP153 (PR #26, 59c504c0; labelled `guardrails-approved` by the owner); then this docs pass WP155. The
pull request numbers and heads are the orchestrator's record; the commits are on `main` in that order (`git log`). What
the fixes did is under "Resolved", "Eleventh round"; the findings' status per model is in the three threat models.

| Wave | WP | Title | Model | Status |
|---|---|---|---|---|
| 1 | WP148 | Security docs: the STRIDE threat model covers the system as built, with ratings and attack chains | Opus · high | Done (75cc0c08; boundaries 7–11, four chains; TM-01..14: 0 High, 7 Medium, 7 Low) |
| 1 | WP149 | Security docs: a threat model of the agent-driven build system (MAESTRO) | Opus · high | Done (f74797a6; `docs/security/agentic-threat-model.md`; AG-01..16: 5 High, 9 Medium, 2 Low) |
| 1 | WP150 | Security docs: the method ADR, the privacy model refresh, the keep-current rule | Opus · medium | Done (28836b5d; ADR-0077; privacy §9 and §10 as built; P-14 Medium, P-15 Low) |
| 2 | WP151 | Chart: serving pods without the migrator password; outbound network policies (TM-01, TM-02) | Opus · high | Done (PR #28, c5459555; ADR-0079; chart 0.16.0: hoops-lib 0.2.0, hoops-service 0.10.0, keycloak 0.7.0, pdf-service 0.3.0, finance-service 0.3.0; chart tests 272 ok; kind smoke 68 checks; TM-01, TM-02 fixed) |
| 2 | WP152 | Supply chain: digests, checksums, enforced lock files (TM-04, TM-05, AG-12) | Sonnet · high | Done (PR #23, da844937; ADR-0068 amendment; 27 `bump_pins.py` entries; Maven `-C`, wrapper checksum, `--enforce-lockfile`, Semgrep rulesets by SHA-256; TM-04, TM-05, AG-12 fixed, residuals open) |
| 2 | WP154 | Agent guardrails: hook follows the worktree and asks before destructive commands; gitleaks, skill checksums, gate log, PR flow (AG-01, AG-03, AG-05..07, AG-09..11, AG-13, AG-14, P-14) | Opus · high | Done (PR #24, 831e7fb9; ADR-0078; hook tests 229/229; AG-03, AG-07, AG-11, AG-14, P-14 fixed, AG-01 hook half; AG-05 runbook, the token pending; AG-06 settings lines proposed, not applied) |
| 3 | WP153 | CI: Keycloak tests run, guarded paths, images after green CI and signed (AG-01, AG-02, AG-04, AG-08, TM-03, TM-08) | Opus · high | Done (PR #26, 59c504c0; ADR-0080; jobs `keycloak-it` (11 classes, 43 tests) and `guarded-paths`, `wait-for-ci`, keyless cosign and provenance; first signed images from images run 46228186630, green after `wait-for-ci` saw `ci`, `codeql`, `semgrep` green; `cosign verify` and `gh attestation verify` passed for the core image's digest, see HANDOVER) |
| 4 | WP155 | Docs pass; then the orchestrator sets the ruleset on `main` | Opus · medium | Done; the ruleset set on 2026-11-29 (28323411) (FOLLOW-UPS, HANDOVER, README, conformance, roadmap, architecture, ADR index, the three threat models, drift in `sast-dast.md` and ADR-0036/0037/0043/0045 amendment lines); the ruleset pending |

### Decisions of 2026-11-28, tenth interview (product owner)
119. **STRIDE model** → WP148: brought up to date in this round: the four boundaries the privacy model already has
     (Redpanda, telemetry, pdf-service, finance-service), a build and supply-chain boundary, a rating for every
     residual risk.
120. **Other frameworks** → WP148, WP150 (ADR-0077): a combination, not one method. From PASTA the likelihood and
     impact rating and attack chains for the top assets; LINDDUN stays the privacy method and its two "planned"
     sections are rewritten as built; from VAST the rule that a change of a trust boundary updates the model
     (Definition of Done, round close-out). Trike and OCTAVE are not used: the authz matrix already is Trike's
     matrix, and OCTAVE is for organisations.
121. **MAESTRO** → WP149: applied to the agent-driven build system only, as a separate document; the product has no
     AI. A short closing section says what an AI feature in the product would have to meet.
122. **Hardening** → wave 2: High and Medium findings are fixed in this round; the rest become open items.
123. **The prompt-audit edits** of 2026-11-25 (14 skill files and `CLAUDE.md`): committed and pushed before the round
     (7288707a).
124. **Models**: Opus · high for the two threat models; Opus · medium for the method ADR and privacy refresh and the
     docs pass; wave 2 by finding.

### Decisions of 2026-11-29, eleventh interview (product owner, on the findings of wave 1)
125. **Branches and pull requests** → WP154 (procedure), WP153 (checks), orchestrator (ruleset): from wave 2 on a
     package lands through a pull request that waits for green CI and is merged with a rebase merge; at the end of
     the round the orchestrator sets a ruleset on `main` that requires the checks (TM-03, AG-02). The commit with
     the wave-2 briefs is the last direct push.
126. **A separate credential for agents** (AG-05): a pending action of the owner; WP154 writes the runbook.
127. **Destructive commands and `.env`** (AG-06, AG-07) → WP154: the hook asks, so the owner can approve at the
     prompt and an agent alone cannot; reading `.env` gets a deny rule in the committed settings, shown to the
     owner before it is committed. Both match command text and stop accidents, not a determined bypass; the
     operating-system sandbox is recorded as an open item to evaluate.
128. **Second factor** (TM-07): decision 39 stays; revisit before real academies.
129. **Not in this round**: the Low findings and deploying by digest (the chart half of TM-08) become open items.
130. **Models**: Opus · high for the chart, the guardrails and the CI gates; Sonnet · high for the pins; Opus ·
     medium for the docs pass.

## Open

### Pending user actions
- **First real `tofu apply` on Alibaba Cloud** (WP104, decisions 77 and 88; still the first candidate). The owner
  prepares, per `docs/runbooks/cloud.md` "Before the first apply": an international account with a payment method; a
  RAM user `hoops-tofu` with programmatic access and the runbook's regional ECS/VPC policy; its key in `.env`
  (`ALIBABA_CLOUD_ACCESS_KEY_ID` / `_SECRET`) or an aliyun profile; `TF_VAR_state_passphrase` (16+ characters, backed
  up); `terraform.tfvars` with their IP as /32 and their public key; a `main` commit whose images are on ghcr.io;
  strong fresh values everywhere in `.env` (`install.sh` refuses `change-me`). Since the eighth round the cloud values
  also install pdf-service and finance-service (both on in `values-cloud.yaml`; never applied either).
- **Eleventh round, the owner's actions and open decisions** (2026-11-29; state as the orchestrator reported it at
  WP155):
  - **The ruleset on `main`**: done, ruleset 28323411 on `main` (set by the orchestrator on 2026-11-29: no deletion, no force push, a pull request required, the 21 required checks of WP153 bound to GitHub Actions; no bypass actors) (decision 125, TM-03, AG-02, AG-13). Limit: an admin login (the owner's, which every agent uses, AG-05) can edit or delete the ruleset; the hook asks before a `gh api` write. Its refusal of a
    direct push and of a merge with pending checks is to verify (HANDOVER Pending 13). Required checks, as `gh pr checks` prints them (WP153 handover; GitHub Actions as the source of each): `secrets-scan`,
    `backend`, `keycloak-it`, `rust`, `go`, `scripts`, `model-diagrams`, `docs-site`, `flutter`, `web-browser`,
    `helm-chart-tests`, `tofu-check`, `dependency-check`, `trivy-fs`, `zap-baseline` (workflow `ci`); `analyze
    (java-kotlin, manual)`, `analyze (rust, none)`, `analyze (go, manual)` (`codeql`); `semgrep`; `journeys` (`e2e`);
    `guarded-paths`. Not to be required (push or schedule only, path filters): the jobs of `images.yml`, `pages.yml`,
    `bump-pins.yml`, `mutation.yml`. No force push, no deletion.
  - **The agent token** (AG-05, decision 126): a fine-grained token for agent sessions per
    `docs/runbooks/agent-credentials.md`; not created. Until then every agent acts with the owner's admin `gh` login,
    which limits AG-02, AG-04 and the label check below.
  - **The label `guardrails-approved`** on every pull request that touches `.claude/**`, `scripts/hooks/**`,
    `.github/**`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `.mcp.json` or a `CLAUDE.md` (ADR-0080), set by the owner
    as the last step before the merge: any later push, rebase or label change makes `guarded-paths` red until the
    owner removes and adds it. This includes Dependabot GitHub Actions PRs and `bump-pins` PRs that move a pin under
    `.github/` (Trivy, cosign). The step is in `wp-round` Mechanics 4.6; the hook asks before a command sets it
    (`gh-guardrails-label`, 2026-11-29).
  - **The hook's "ask" prompts reach the owner**: seen and approved for the three kind cluster deletions of WP151's
    agent. **To verify**: whether the prompt reached the owner for the orchestrator's one `git push
    --force-with-lease` (gate log `ask git-force-push asked`, 2026-11-29T04:19Z); the orchestrator saw no prompt in its
    own view.
  - **Evaluate the Claude Code OS sandbox** (decision 127, AG-06, AG-07): the hook and deny rules match command text;
    the sandbox is the layer that would enforce. The deny rules of 2026-11-29 (`Read(//**/.env)`,
    `Read(~/hoops-backups/**)`) stop the Read tool, not `cat .env` or another command in an agent's shell.
  - **The PostgreSQL 17 volume and its dump**: kept; the owner confirmed on 2026-11-29 that they stay, since the owner
    has not run the application since the upgrade (item "The PostgreSQL 17 volume and its dump" below;
    `pg-major-move.sh --clean-up` lists them).
- **`.env` has three new keys** (WP118): `FINANCE_MIGRATOR_PASSWORD`, `FINANCE_APP_PASSWORD`,
  `REDPANDA_FINANCE_SERVICE_PASSWORD` (see `.env.example`); kind's `env-keys.sh` requires them. The owner's `.env` in
  the main checkout got them on 2026-11-16 (copied by the orchestrator from WP118's worktree); any other machine or a
  fresh `.env` needs them too, with strong values before a cloud install. Since WP139 (ADR-0071) `just up` requires
  `FINANCE_MIGRATOR_PASSWORD` / `FINANCE_APP_PASSWORD` too, `KEYCLOAK_URL` and `E2E_KEYCLOAK_ADMIN_URL` are gone (the
  admin base is `KEYCLOAK_ADMIN_URL`, the realm `OIDC_AUTH_SERVER_URL`; the compose defaults fit), and a private
  `values-local.yaml` that sets `KEYCLOAK_URL` or calls `hoops-service.*` helpers in a `tpl` string must follow
  (`hoops-lib.*` since WP136). The owner's `.env` was checked at the WP139 merge and needed no change.
- **Audit files deleted** (decision 111, 2026-11-24): the owner agreed; the audit files of 2026-11-23 are gone from
  the main checkout. The briefs and handovers (finding IDs, ID-by-ID tables) are the record.
- **Other stacks after the round** (WP117, WP119, WP123 handovers): the owner's compose stack is done (the orchestrator
  ran `just events-backfill force` and `just seed-academy` after 9bb4bdb2: "7 things created", then "nothing to
  create", `just events-drift` equal). Any other stack (another machine, kind, the cloud): `just finance-up` (roles,
  migrations to V22), `just events-backfill force` (finance's academy slug and team names, game's academy names, which
  only arrive with a `tenant.changed` / `team.changed`; until then the match sheet prints "Hoops Academy"), then
  `just seed-academy`. Since WP144 (ADR-0073) a compose stack still on PostgreSQL 17 (`hoops_pgdata`) moves with
  `scripts/pg-major-move.sh` (`docs/runbooks/postgresql-major.md`), then the seeds as above.
- **IDR minor digits** (WP121, WP124; owner decision open): finance stores IDR with 2 minor digits (ISO 4217, the
  service's currency table), and the web shows whole amounts without decimals (`Rp150.000`, intl's default). The brief
  said "IDR has no decimals"; if the owner wants 0, the service's table (`currencies.go`) and the web's copy change
  together, before the first real IDR due (the currency is fixed by the first due).
- **Dependabot PR #22** (pub, two updates, 2026-11-23; its state after the eleventh round not re-checked by WP155,
  which read only workflow runs on GitHub; WP153 saw it passing its checks); the eighth round's #8, #9, #10, #12, #13 are closed and #11,
  #14–#18 merged. Review as usual; a pdf-service bump must pass `just test-rust` (Clippy pedantic, `cargo deny`).
- **Workflow-file pins by hand** (f96389a3): Trivy, Semgrep and the ZAP digest live in workflow files, which the weekly
  PR only lists (the Actions token cannot push workflow files); WP142 applied today's (Trivy 0.76.2, Semgrep 1.186.0,
  the ZAP digest) with `scripts/bump-pins.sh --apply`. The next ones again by hand, then `actionlint`. Optional: a
  fine-grained PAT (contents, pull requests, workflows) so the PR carries them and starts its own checks. Since WP153 a
  pull request that moves a pin under `.github/` also needs the owner's label (above); WP152 added the cosign and
  distroless pins to `scripts/bump_pins.py`, and `ci.yml`'s Trivy pin stays a hand bump under `--skip-workflows`.
  Outdated on 2026-11-29 (WP152's `--check`): otel-lgtm, Semgrep and gitleaks (and Maven 3.10.2 amd64 only, Flutter
  3.50.1); the weekly bump PR carries them.
- **The PostgreSQL 17 volume and its dump** (WP144, orchestrator at the merge, 2026-11-24): the owner's compose stack
  runs PostgreSQL 19.0 on the fresh volume `hoops_pgdata-19`; the old volume `hoops_pgdata` (17) and the dump in
  `~/hoops-backups/pg17` are kept as the way back (`docs/runbooks/postgresql-major.md`). Removing them is the owner's
  decision, once 19 has proven itself. Since WP154 (P-14, ADR-0078) `scripts/pg-major-move.sh --clean-up --out
  ~/hoops-backups/pg17` lists both with their age, and `--remove` removes them only when the owner types the words at a
  terminal (the hook asks too); the runbook's rule is 14 days after a move. Kept until the owner says otherwise
  (2026-11-29). `podman volume rm hoops_pgdata` deletes the way back, not the live database.
- **More vCPUs for the Podman VM** (WP146, ADR-0076): a fresh kind install beside a Maven build (VM load 50 or more)
  still misses helm's 15 minutes on the 2-vCPU VM that also runs the compose stack. `podman machine set --cpus` would
  help but stops the owner's stack: the owner's call. Until then: do not build while `up.sh --deploy` runs.
- **Real-browser checks nobody ran** (WP97, WP99, WP101, WP115, WP121, WP122, WP124): `superadmin@hoops-academy.com`
  (no academy membership, checked in the database: a pure super admin) should land on the application admin hub
  (decision 71; WP99 found no code path to the audit trail); the hub and the context switcher against the real stack
  (WP99's rewritten `journey_smoke_test.dart` platform step never ran); a calendar `.ics` imported into a calendar app
  (only a line validator, no real parser, WP97); the server-side roster and audit exports downloaded from the web
  (WP101); the avatar menu with language and theme, and the families' exercise catalogue (WP105, WP108); the WP107
  demo data in the screens it was made to look like. New this round, all tested with widget tests, goldens and the demo
  mock only: language and theme on the academy chooser (WP115); **the two PDF buttons** (a real download, the file
  name from `Content-Disposition` through the gateway, the PDF opening; WP122); **the whole Finance area** against the
  real finance-service: the admin's settings, fee plans, dues, payments, expenses, balance and both CSV exports
  (WP121, WP124), the coach's "Dues up to date" section on a team and the families' "Dues" tab (WP124); the season
  rollover wizard of WP141 (in the demo, create the next season first). The compose
  nginx does not serve the web app: start it locally (`./start.sh` or `flutter run`, README) to sign in.
- **Podman machine re-init path** (WP93): `just doctor`'s real write-and-restart branch for the drop-in ran only
  against stubs, and `podman machine init --playbook infra/podman/machine-playbook.yml` was never run (whether Podman
  runs the playbook as root or `core` is unobserved; the playbook works for both). The drop-in is present today. Try in
  a quiet window: remove the drop-in, `just doctor`, see it restored.
- **File the Envoy Gateway issue** from `docs/upstream/envoy-gateway-global-ratelimit-descriptor-collision.md`
  (decision 49); WP100 re-tested on v1.10.0 without the selector: still collides (first 429 at #6, not #11), so add
  v1.10.0 to the draft; drop the `path: /` selector once fixed (item under "Infra, CI, e2e").
- **Local chromedriver** (WP55): the hand-installed one is 156, CI pins Chrome for Testing + chromedriver
  157.0.8103.38; update it when the local Chrome moves.

### Product / contract decisions
- **Export follow-ups** (WP96, WP97, WP101): the browser exports do not apply the 10,000-row limit (the data is
  already loaded); the box score holds the opponent as one score line and no period scores; Excel offline on first use
  fails by design (message, CSV still works) and is cached only after the first online use.
- **PDF leftovers** (WP116, WP117, WP122, ADR-0048 amendments): core calls pdf-service inside the export's transaction
  (a database connection held up to the 5 s read time-out; revisit if pdf-service gets slow; TM-12 with the missing
  render timeout); core ignores
  pdf-service's own `Content-Disposition` (core names the file from the slug); a team over the sheet's limits (60
  players, 20 staff, 4 guardians per player) has no paged PDF, only the CSV; the match sheet button is hidden while a
  match has no roster; a match of a team core no longer knows answers 404; game prints "Hoops Academy" until the
  academy's name reaches its replica (`tenant.changed` or `just events-backfill force`), and always with
  `GAME_ROSTER_SOURCE=rest` and the consumer off; the drift check (`just events-drift`) does not compare game's new
  `tenant_ref.name` column. Not checked: the services expose only `ETag` and `Location` through CORS
  (`common-quarkus` `quarkus.http.cors.exposed-headers`), so a cross-origin run (the web on :5173, the API on :8080)
  probably cannot read the server's file name and saves under the fallback name; same-origin deployments are not
  affected.
- **Finance leftovers** (WP118, WP119, WP121, WP123, WP124; ADR-0056 and its amendments): the `currencyLocked`
  description in `finance.yaml` names only dues, though the first expense locks the currency too (docs-only, at the next
  contract bump; `finance.yaml` went to 1.1.0 in WP137 without it); re-check the web's balance, 404 and 422
  `EXPORT_TOO_LARGE` handling against the real service (the web was built against the mock while those operations
  answered 501); the coach's status section is not shown to a plain ADMIN (the service would allow it; the dues screens
  cover it) and is hidden when the team's staff list fails to load; the dues list has pages of 25 without "jump to page", its period filter offers the periods of active plans only, and
  dues of an archived plan are found only with "show archived" on; `financeLookupsProvider` asks for the teams of every
  season (one call each); the web's CSV buttons save under the shared file-name rule, not the server's name;
  `recordedBy.displayName` is empty for members without an event since V11 until a replay; choices recorded in ADR-0056
  that the owner may revisit (calendar quarters, a waived due is final, families see no reasons, notes or voided
  payments, a new plan amount applies to later dues only). Retention of finance records is undecided (joins P-02).
- **Contract wording and shared components** (WP126, WP137): `game.yaml` could say that the feed's `lastServerSeq`
  is "at or below" the page's last event (since WP126 it is read with the match before the page, so a batch committed
  in between makes a client re-fetch events it has; harmless, ids are stable); moving shared schemas into
  `common.yaml` (LIB-07) was skipped because it renames generated Dart types, for a later contract round.
- **Sign-up leftovers** (WP90, ADR-0044): the requester's name stays optional (contract and landing form; decide
  whether to require it); decided requests (personal data of non-members) are kept until the v2 purge job; a crash
  between claim and onboarding leaves an ACCEPTED request without an academy (runbook `onboard-tenant.md` "Requests",
  Recovery); no retry of a failed decision mail (`notifiedAt` stays empty).
- **Own name without names in `/me`** (WP106, WP108): `givenName` / `familyName` are optional in the core 3.6.0 schema
  (a 3.5-shaped response still parses); core always sends them, and where none arrive the web form starts empty (no
  display-name split any more).
- **Season history details** (WP80, WP76): game's `Match` and athlete's session responses carry no `seasonEnded` flag
  (the web derives it from core's team / season); the matches list without a selected past season still returns
  every season.
- **Stored audit row keeps the super admin's subject** (WP38, ADR-0029 amendment): only the academy read masks platform
  actors; the row itself keeps the `sub` for accountability (by design). The v2 purge job is its only clean-up.
- **`homeAway` of a match with events** (WP52): the contract does not say whether it may change; the edit dialog
  allows it and the server decides.

### Security (from `docs/security/review-2026-11.md`)
- **Threat-model findings left open by the eleventh round** (decisions 122, 128, 129; ratings on the ADR-0077 scale;
  status per model in `docs/security/threat-model.md`, `agentic-threat-model.md`, `privacy-threat-model.md`):
  - **TM-06 (Low)**: the Gateway's HTTP listener serves every route with TLS on (no redirect, no HSTS), and the cloud
    opens :80. Joins the cloud slice's "no HTTP-to-HTTPS redirect" (Infra).
  - **TM-09 (Low)**: Postgres admits every pod of the namespace; no client sets `sslmode` (TLS use to verify on kind).
  - **TM-10 (Low)**: the collector's logs pipeline skips `strip-ids`, and Grafana gives anonymous viewers edit
    (`GF_USERS_VIEWERS_CAN_EDIT=true`); the log content joins P-07.
  - **TM-12 (Low)**: pdf-service has no render timeout or queue bound, and core holds a DB transaction during the call
    (same as the "PDF leftovers" item under Product).
  - **TM-13 (Low)**: no `SECURITY.md` (private vulnerability reporting), CODEOWNERS or signed commits in a public
    repository (CODEOWNERS also below, with `guarded-paths`).
  - **TM-14 (Low, to verify)**: a client `X-Forwarded-For` may become the IP in Keycloak's events behind the Gateway;
    check on kind.
  - **AG-15 (Low)**: connectors unrelated to the build are loaded into build sessions (a project-level deny, reach to
    verify).
  - **AG-16 (Low, to verify)**: the orchestrator's persistent memory sits outside the repository (keep it to
    pointers, diff it at close-out).
  - **P-15 (Low)**: exception events on server spans keep the message (game's ids); the same as "Ids in exception
    messages on spans" below.
  - **TM-07 (Medium, accepted by decision 39; decision 128)**: no required second factor; revisit before real
    academies.
- **Residuals of the eleventh round's fixes** (handovers of WP151 to WP154):
  - **Deploy by digest and verify the signature before a deploy** (TM-08's chart half, decision 129): the `hoops-lib`
    image helper renders `repository:tag`; a `digest` value per image, and `deploy/cloud/install.sh` resolving the
    commit tag's digest and running `cosign verify` before `helm upgrade`.
  - **The SBOM referrers are unsigned** (`actions/attest` with `sbom-path`, or `cosign attest --type cyclonedx`).
  - **`guarded-paths` to `pull_request_target`** once it is on `main` (the base branch's copy judges; itself a
    guarded change) and **CODEOWNERS** with the owner's required review once agents have their own credential (AG-04,
    AG-05, decision 126).
  - **The label ask rule's gaps** (2026-11-29): `gh-guardrails-label` reads command text, so label flags in a variable
    (`gh pr edit 30 $FLAGS`) or through `xargs`, and a script do not ask. (`gh pr | issue create --label | -l` asks
    since the same day.)
  - **The gate log has no rotation** (`claude-gate.log` in the git common directory, one line per gated or asked
    command, never committed).
  - **AG-10's `WP:` commit trailer** and **AG-09's WebFetch allow-list and bot-PR review by diff**: not built.
  - **AG-02's hook half**: commits and ref moves the gate does not parse (`git commit-tree` + `git update-ref` on a
    branch other than `main`, `git merge` / `git rebase`, a commit inside a script) stay ungated; the ruleset and the
    pull request checks cover what reaches `main`.
  - **AG-08: `pages.yml` still publishes from the push** (documentation only).
  - **`images` and a re-run CI** (WP153): an images run for a commit whose `ci` was re-run to green fails its
    `wait-for-ci` and must itself be re-run; `wait-for-ci` holds a runner while it polls (free for a public
    repository).
  - **The hook narrows mistakes, not a determined bypass** (WP154, "What a determined bypass still looks like"): a
    destructive command inside a script or another interpreter, a program name built at run time, `GIT_CONFIG_*` in the
    environment, a command inside the Podman VM. Heredoc text that looks like a destructive command asks once; a
    commit message or PR body that mentions a push adds the role check (minutes, not a block).
  - **P-01..P-13 are not re-rated on the ADR-0077 scale** (WP150): a later revision of the privacy model may do it.
  - **WP148's "to verify" list**: a consumer's SCRAM login refused a produce on `core.*` on kind; whether the JSON
    Schema messages stored as the parked reason quote a value; whether kind's CNI and k3s enforce NetworkPolicy; whether
    a ghcr.io tag can be overwritten by a later run; Envoy's edge-span attributes; whether Postgres connections use TLS
    (TM-09); TM-14.
- **Privacy findings P-01..P-13** (WP112, `docs/security/privacy-threat-model.md`, LINDDUN per trust boundary; status
  after the eighth round in its "Status after the eighth round" section). Gate before real academies: P-01..P-05.
  - **P-01 (Medium, gate)**: no erasure, export or "about me" path for a person (GDPR 15/17/20); persons and players
    are never deleted, so no `.removed` reaches replicas or topics. Action: an ADR for pseudonymising erasure and a
    per-person export across core, game, athlete and finance, then a work package.
  - **P-02 (Medium, gate)**: no retention enforcement (withdrawn academies after `retain_until`, `core.audit_event`,
    decided academy requests; now also finance records, whose legal period is unknown). Action: the v2 purge job with a
    written period per store.
  - **P-03 (Low, gate)**: published `core.outbox` rows are never deleted (every historic person / player payload).
    Action: a core job deleting published rows older than the 7-day tombstone retention.
  - **P-04 (Low, gate)**: health writes and deletes (art. 9, minors) have no audit trail in athlete. Action: audit them;
    decide on logging reads.
  - **P-05 (Low, gate)**: no privacy notice, legal basis, consent record, DPIA or records of processing. Action: a
    notice page in es / en / id (landing, request form, app menu) and a DPIA note in `docs/security/`.
  - **P-06 (Low)**: the free-text reason of a planned absence (and attendance notes) is readable by every staff role
    and can carry health details. Action: limit it to ADMIN and the player's team staff, or a category plus a hint.
  - **P-07 (Low) — partly mitigated (WP120)**: logs and traces now expire after 24 h in the LGTM pod on kind and in
    compose, Grafana is an anonymous Viewer behind a ClusterIP Service, and kind's collector no longer prints log
    bodies. Still open: the cloud values keep the in-memory Jaeger (no Grafana on a public host), shipped `hoops.audit`
    / `hoops.security` lines still carry `sub` with each `tenantId`, and a real backend's retention and access are the
    environment's.
  - **P-08 (Info)**: `LOGIN_SHARED` / `EMAIL_TAKEN` tell an academy ADMIN about another academy's membership or an
    existing login. Action: record it as accepted in ADR-0025 (F-11 family).
  - **P-09 (Info)**: athlete's `CallerActor` falls back to `preferred_username` (the e-mail) as the author name shown to
    families. Action: a neutral fallback label.
  - **P-10 (Info) — mitigated for finance (WP119)**: finance's decoder never reads birth date or gender
    (`TestAPlayerEventDropsBirthDateAndGender`). Still open for game (and athlete), which store both for every player
    because core's roster contract requires them; check whether game needs them.
  - **P-11 (Low) — mitigated in code (WP111, WP116, WP117)**: pdf-service's Problems name the field and a code, never
    a value (tests `validation_failures_name_the_field_never_the_value` and siblings, `logs.rs`); core's and game's
    tests find no player, guardian or team name in any log line on success or failure. Residual by design: the printed
    roster carries guardians' names, e-mails and phones (as the CSV does, decision 83), and paper cannot be recalled.
  - **P-12 (Low) — partly mitigated (WP118, WP119, WP123)**: reasons and notes are kept out of audit metadata (ids,
    period, method, counts, field names only), logs and the CSV exports; families see no reasons (ADR-0056 choice); the
    dues and expenses exports are rate-limited at the gateway and in compose nginx. Still open: the coach sees which
    families are behind (by design, decision 96) and the retention of finance records (P-02).
  - **P-13 (Low)**: a guardian link is made by one ADMIN without notice to the player or other guardians, and grants
    health access (and, since WP119, the child's dues and payments). Action: show the links on the person's own
    profile; for real academies a second confirmation.
- **ASVS gaps left**: breached passwords (6.2.12; not now, decision 60), OTP only optional (6.3.3 Partial by decision
  39).
- **Security logging leftovers** (WP85, WP86, WP120): Keycloak's log and events are not exported over OTLP (Keycloak
  26.8 `opentelemetry-logs` + `telemetry-logs-*`), nor are Envoy's access log and metrics, Redpanda's, CNPG /
  Postgres', Envoy Gateway's or the operators' logs; the images are signed with keyless cosign and carry a provenance
  attestation since WP153 (ADR-0080), but the SBOM referrers are not signed (above); retention and integrity of shipped logs belong to the environment's
  backend (16.4.2; the dev LGTM pod keeps 24 h, WP120).
- **Edge headers on kind** (WP84, WP100): the chart's Keycloak `ResponseHeaderModifier` (SD-08) is now proven on kind
  (WP100: `Permissions-Policy`, COOP, CORP on discovery, auth and token); the chart pins `Host` only when
  `gateway.hostname` is set (kind accepts any host, local only); some Keycloak answers carry `X-Content-Type-Options:
  nosniff` twice (harmless).
- **Acceptances with an expiry** (ADR-0045): SD-03 Keycloak CORS reflection and the ZAP 40038 false positive until
  2027-05-07 (re-check SD-03 on every Keycloak upgrade); the Semgrep `@PermitAll` of the public academy request until
  2027-05-06; two dated Semgrep acceptances of the sixth round: the platform users nil-tenant bind (WP91, 744129f9) and
  the Excel on-demand check tool (WP97, 6d07a4e4); dependency-check suppressions until 2027-05-01 (Infra below).
  Eighth round, both until 2027-05-16: ZAP 40018 on `/platform/academy-requests` in `.zap/api-core.conf` (ef6cb697:
  the differential ZAP sees is the 429 of the compose nginx limit of WP115, as WP83's acceptance for `events:batch`;
  found in run 43740521836); ZAP 40018 on the two finance export paths (`:` and `%3A` forms) in
  `.zap/api-finance.conf`, pre-accepted by WP123 and **not yet seen in a scan**: drop the lines if the finance scan
  never raises them: the one finance scan so far (e2e 43815905637 on 3f964fb2) raised no SQL Injection alert, so they
  have not matched yet (core's 40018 on academy requests was intermittent too). Ninth round, without an expiry (by
  design): Semgrep's new rule `hoops-tenant-setting-rebound-by-hand` flags every call of core's
  `SessionSettingsRepository`, and its six call sites (ADR-0026, ADR-0028, ADR-0029) are accepted one by one again
  (2c47222f, after WP128 moved the `set_config` statements into that helper); the three paged-query builders' SQL
  acceptances became one on common's `PagedQuery` (WP137).
- **ZAP 40018 at its cause** (fix PR #27, 7e76fae3): the compose nginx export brake (10/min per client) answers 429 to
  part of ZAP's boolean SQL-injection probes on core's two audit exports, and ZAP reads the different answer as an
  injection. Accepted with two dated lines in `.zap/api-core.conf` (expire 2027-05-29). Lifting the brake for the ZAP
  step (or for the scan's client) would remove these acceptances, and the older ones on academy requests and the
  finance exports, at their cause.
- **The Envoy Gateway's own 429** may lack the security headers that the compose nginx's 429 now carries (fix PR #27):
  not verified on kind.
- **Ids in exception messages on spans** (P-15 since WP150; orchestrator's Tempo proof at the WP143 merge, 2026-11-24): three server
  spans of game-service carry an exception event whose message holds an id ("Match <uuid> not found", "Player <uuid>
  not found", `NotFoundException`). Pre-existing and outside the database spans (which carry no value). Open question
  for P-11 / ADR-0043: are ids in exception messages acceptable on spans, or do the messages lose the id? Also
  untested (WP143): a driver or server message that echoes refused input could reach a Java exception event.
- **ZAP API scan as a member** (WP83): the scan signs in as the super admin, who is in no academy, so tenant endpoints
  stop at 404/400; a member token with `X-Tenant-Id` (an e2e-created admin) would reach the academy logic.
- **SAST drift** (WP83): since WP152 the four Semgrep registry rulesets are fetched against pinned SHA-256
  (`.semgrep/registry-rules.txt`), so new rules arrive only with the weekly bump PR (Resolved); still open: Semgrep logs
  9 partial-parse warnings (workflow `run:` blocks, a Dart mock, a shell file), and the CodeQL bundle still changes
  under the weekly run.
- **Keycloak master realm CSP** (WP57): the master realm (admin console, local only with `HOOPS_EXPOSE_KC_ADMIN=true`)
  keeps Keycloak's default CSP, so a local ZAP run with the console exposed reports it.
- **Offline end-session** is skipped, not queued (SSO session lives until its 4 h idle timeout) — accepted, ADR-0019.

### Web app (`apps/web`)
- **No language or theme picker on the profile screen** (WP105, WP115): the profile sits outside the shell; the academy
  chooser got the two pickers in WP115 (Resolved), the profile screen did not (out of WP115's scope).
- **Jersey dialog leftovers** (WP101): after a 409 the holder's name comes from the re-read taken list, not the
  server's Problem text; the new rights live in `roster/application/roster_rights.dart`, not in `Capabilities`.
- **Possible golden flake** (WP92): the temporary-password golden (360×780 dark) failed once in a full run and passed on
  re-run; not reproduced.
- **Application admin leftovers** (WP99): the Users list shows memberships but offers no e-mail change or temporary
  password (wanted in the original item; on the academy page today); a cold start drops any deep link (the guard parks
  on `/splash`, then goes home), so an old `/platform` bookmark opened cold lands on the home, not the page; the wide
  switcher is a dialog panel aligned top-left, not an anchored popup; the user guide's super admin screens are written
  from the code, not a browser walk-through.
- **Recapture the landing screenshots** (WP95, WP97, WP99, WP101; owner's wish, not done in the seventh round by
  decision 75): `assets/landing/*` were not recaptured after the export icons, the new shell, the jersey cards, the
  avatar menu (WP105) and the families' catalogue chip (WP108), nor for the PDF icons (WP122) and the Finance area
  (WP121, WP124) (`flutter test test/golden/landing_screens_capture.dart`); the super admin views would need a login
  with and without academies.
- **Design-system kit follow-ups** (after WP95): training still has its own `fabClearance` in
  `training_labels.dart`, an `AlertDialog` picker in `plan_search.dart`, the team-assign search dialog and an inline
  time-zone note (`TimezoneNote` has no user yet); the chart card (`GrowthChart`) could become a `SectionCard`. Kit
  wishes from WP92: empty / error views that scroll in short areas (on phones the FAB covers the centred retry button),
  `runAction` snack bars that replace instead of queue, a business-code → message registry, a shared filter-chip row,
  a searchable multi-select / sectioned `PickerDialog` (would replace training's search dialogs), a marker slot on
  `ListRow`.
- **Demo mock limits** (WP47, WP53, WP76, WP92, WP101): members stay ADMIN-only (403); replay re-stamps `createdAt` /
  `now`-derived fields and re-draws temporary passwords; a log from an older mock build may replay differently (bump the
  `v1` key when seeds change); the logo and long logs share the browser quota; the reset reloads without a confirm
  dialog; roles per academy only by dart-define; plan completions and assignment progress filter by visible players,
  not by team; no suspended-tenant behaviour; no `/internal/usage`; templates are not localised by `Accept-Language`
  (Spanish only) and the catalogue holds only the mock's three templates' items plus the Cooper test; writes on the
  ended demo team do not answer 409 (the UI hides them). The academy-request mock (WP90) sends no mail. The mock's
  roster and audit CSVs have only a few columns, not the ADR-0048 layout, and `EXPORT_TOO_LARGE` cannot be provoked
  there (tests inject it in front of the mock, ADR-0070). Finance mock (WP121, WP124): its "today" is the real clock in
  Europe/Madrid and its seeded payment days are fixed in 2026; in the demo it answers after a real 150 ms (tests run it
  with zero latency since WP138); the PDF mock answers a tiny valid PDF (WP122). Found by WP138 and left: the athlete
  mock answers 403 when a PARENT or PLAYER reads a session's attendance (`athlete.yaml` allows the linked / own entries;
  the app does not ask in those roles); it computes the age at measurement from a fixed birthday (12 April of the birth
  year), not the player's birth date, so an age can be off by one; the platform mock answers 409 `ALREADY_ADMIN` (not
  in the contract) for an e-mail that is already an administrator; `FakeCore` / `FakeAthlete` keep their names as data
  bundles of the seed files (a rename touches 55 files).
- **Web helpers left as they are** (WP135, ADR-0067): the display styles of dates (ISO, `dd/MM/yyyy`, `yMMMd`) are not
  unified (visible text and goldens in three languages; owner's call); the teams selector and `SeasonBar` are not
  merged (different role visibility); `AssignPlayerDialog` stays a two-step dialog (`PickerDialog` would need a
  stateful search header); the folder moves to one `core/api/<svc>_api.dart` / `core/mock/mock_<svc>_api.dart` per
  service (about 60 imports) were skipped; only the 16 per-id provider families are `autoDispose`, the other 12 keep
  their lifetime; three test files keep their own `Harness` set-up. `exerciseSearchProvider` (quick-add picker) shows
  the first 50 matches of a typed search by design (WP129).
- **Landing contrast** (WP54, WP70): the app's fills are AA since WP72 (contrast test, ADR-0040); the landing's own
  palette is unverified by Lighthouse (no DOM text in the Flutter canvas) and its screenshots are light-theme captures
  in dark mode too.
- **PWA scripts not in CI** (WP54): `tool/lighthouse.sh` and `tool/offline_cold_start.sh` run locally only; the offline
  check runs against the in-process mock API, so the cached-read fallback is covered by unit tests only.
- **`synced_events` keyed by matchId** (WP54): the other cached reads are tenant + person scoped since F-07; this one
  relies on the wipe when another `sub` signs in.
- **Two-tab refresh soak** (WP56): no control run without `SerialRefresh` in a real browser (the unit test and the
  Keycloak test show the failure mode).
- **Web mutation leftovers** (WP88): equivalent mutants in `apps/web/lib` (`backoff.dart`, `game_clock.dart` clamp,
  the projector's dead initial values) could go with small refactors; the roster and training providers are not in the
  tool's manifest.
- **`curly_braces_in_flow_control_structures` lint disabled** (WP49): `dart format` puts `if (x) return y;` on two
  lines (87 infos); the rule is off in `apps/web/analysis_options.yaml` instead of adding braces. Re-enable it with a
  braces-only pass if wanted.
- **Fonts**: glyphs outside Roboto (CJK, emoji, the check / cross in "2 PT ✓" stat labels in Roboto-only captures,
  WP74) render as tofu; bundle a Noto subset if a language needs it.
- **Same-device two-tab clientSeq race** (WP13): accepted for now (second event is `CLIENT_SEQ_CONFLICT`, visible).
- **Dev login origin** (ADR-0022): `flutter run` on :5173 is another origin than Keycloak on :8080, so the address bar
  changes host during a local login (production keeps one origin). Optional: proxy the dev server through nginx on :8080.

### Backend
- **PMD / CPD leftovers** (WP113, ADR-0053): CPD runs per module, so copies between services (both `PatchBody`
  classes) are not found; `CreatePlayer` takes 12 collaborators (excluded with a reason; a split is the cleaner fix);
  the exclusion files have no expiry (review them each round, as SpotBugs'); PMD warns `Adding current platform
  jrt-fs.jar to auxClasspath` (harmless). `CLAUDE.md`'s Definition of Done does not name the gate yet.
- **pdf-service and finance-service tooling gaps** (WP111, WP118, WP119; ADR-0052, ADR-0055): no mutation testing for
  Rust (`cargo-mutants` candidate) or Go (`gremlins` candidate), so `docs/quality/mutation.md` covers Java and Dart
  only; no repository Semgrep rule for Rust; OWASP dependency-check has no Rust analyser (`cargo deny` and Trivy
  instead); CodeQL for Rust and Go runs in CI only; the `pdf.Containerfile` and `finance.Containerfile` base digests are
  `scripts/bump_pins.py` entries since fix PR #25 (2026-11-29); `just diagrams` covers core, game and athlete only (finance's model
  is in ADR-0056, no generated page).
- **finance replica housekeeping** (WP118, WP119, WP131): no replica lag metric (`hoops_roster_replica_lag_seconds`;
  the kind smoke uses the consumer group lag); `parked_event` has no retention in finance (no `inspected_at`, and the
  app role may not delete; ADR-0063). `applied_event` is pruned since WP131 (Resolved).
- **Replica and authz leftovers** (WP130, WP134; ADR-0062, ADR-0066): the `RosterSource` switch and resolver and the
  replicas' test builders (`CoreEvents`, `CoreTopics`, `ReplicaDb`; X-01 items 4 and 5, ATH-08) stay per service; no
  in-memory "seen tenants" set for the `replica_tenant` insert (GAME-06's optional refinement); the membership table
  runs against in-memory ports, not against each replica store on Postgres (the services' contract tests cover that
  through events); finance-service keeps its Go copy of the rule (ADR-0055), and a change of the rule must name it in
  the same PR. Deploy note: game V10 dropped `parked_event.id`, so saved operator queries `where id in (...)` must use
  the position; `GAME_ROSTER_REPLICA_MAX_ATTEMPTS` replaced `apply-attempts`.
- **Ninth-round findings left on purpose** (each with its reason in its handover): core CORE-02's batched
  `for update` reads in the rollover (high risk on the lock order, low gain), CORET-02 one Keycloak container for the
  Quarkus Keycloak groups too, CORET-08's `event(...)` wrappers and poll loop, the fixed sleeps that guard negative
  assertions (WP128); athlete ATH-14 (symmetry with game), ATH-16's `@WithTestResource` meta-annotation (unverified
  Quarkus support) (WP127); GAME-04's mapping of feed rows straight to wire JSON (WP126); finance FIN-04's skipping of
  generated windows, FIN-12, and the audit's lead that pgx can scan `[16]byte` uuids (WP131); pdf-service PDF-01
  (generic handler), PDF-07 (Containerfile and `images.yml` not its files), PDF-08 (not measurable, byte-level risk),
  PDF-09 (builders carry other sample values than the fixtures), PDF-10 (only with a third sheet) (WP132); common
  LIB-07 (above), LIB-13 (not worth it alone), X-10's WireMock resources, `TokenAudienceKeycloakTest` and
  `HealthEndpointsTest`, CORE-07's per-resource page records (one per contract schema) (WP137). The
  `kafka.sasl.jaas.config` line carries `password="${KAFKA_SASL_PASSWORD:}"` in all three services, which
  `NoBuiltInCredentialsContract` does not see (not a `*.password` key; PLAINTEXT needs none) (WP137).
- **Replica lag seen by the web** (WP98, ADR-0037): the journeys wait for the replicas after a roster change; the web
  app can show the old state for the 1–2 s of lag.
- **Model diagrams limits** (WP94): class relations are drawn only inside a group; port return types as declared;
  the Mermaid output is validated by a grammar subset, not rendered (no Mermaid CLI; GitHub renders it).
- **Replica housekeeping choices** (WP82, ADR-0037 amendment): `applied_event` retention has a floor of 7 days (the
  tombstone retention; startup refuses less); soft-removed rows are kept for ever (pruning those older than the
  tombstone retention is a possible later step); uninspected parked rows are never deleted (by design); a tenant
  removal is marked, not cascaded.
- **Outside PIT** (WP88): athlete `HealthAccess` / `TrainingAccess` / `PlanAccess`, core `RolloverSeason`,
  `EligibilityEngine`, `ManageTenantAdmins` (tested through `@QuarkusTest` only); candidates for pure unit tests.
- **`app.enable_tenant_rls(regclass)` keeps PUBLIC's `EXECUTE`** (WP144, seen, unchanged; as on 17): besides the
  explicit grants to the migrators; it runs with the caller's rights, so only a table owner can use it.
- **Keycloak ahead of the database** (WP22, as ADR-0013): a commit failure right after a successful login update leaves
  Keycloak with the new e-mail; no repair job detects `app_user.email` ≠ Keycloak e-mail yet.
- **Entitlement seam** has no test of a denial path (the noop implementation always allows).
- **Usage snapshots** are never pruned; the snapshot job aggregates tenants sequentially (fine for tens of tenants).
- **Unassigning an invalidated assignment** leaves its OPEN eligibility case open (resolve via the case API).
- **Backfill REJECTED** (WP2c): players rejected before core `V8` stay WITHDRAWN (pre-release data; accepted).
- **Fitness norms, remaining placeholders** (after WP62: 155 of 630 rows): T-test and vertical jump 8–11 (80; best lead
  Moreno-Gonzalez et al., BMC Pediatr 2026, doi:10.1186/s12887-026-07796-1, still behind a bot challenge), T-test 16–18
  and vertical jump girls 17–18 repeating the nearest cited age (45), sit-and-reach 8 and 18 (20), 20 m sprint 18 (10);
  the Cooper teenage table is not traced to a primary source; check the Catley PDF against the BMJ copy. Details:
  `docs/domain/norms.md`.
- **Dependency hygiene**: `dependency:analyze` lists Quarkus extensions as "unused" (false positives, runtime-only) and
  many transitive APIs as "used undeclared"; only `caffeine` in game/athlete was really unused (removed in WP20).

### Infra, CI, e2e
- **`e2e` in CI needed three attempts on d6539fc6** (2026-11-25, run 45445935916; neither cause is in the round's
  changes): (1) `just up` failed in `redpanda-topics.sh` with `lookup redpanda: i/o timeout` right after the
  container turned healthy: the script could retry `rpk` a few times. (2) ZAP's High 40018 on
  `/platform/audit-events:export`: resolved by fix PR #27 (accepted until 2027-05-29, the 429 carries the security
  headers; "ZAP 40018 at its cause" under Security). Still open: (1). (`podman logs hoops-nginx` in the failure step:
  resolved 2026-11-29, see Resolved.)
- **The push gate's online retry misses a resolver error** (2026-11-30, ad-hoc session, no work package):
  `maven_offline_first` in `scripts/hooks/_common.sh` runs `./mvnw -o ...` and retries online only when the log
  matches `offline mode|has not been downloaded from it before`. After PR #31 (`testcontainers-keycloak` 4.4.0 ->
  4.4.1) the push gate (`just db-role-check`, run by `.claude/hooks/tenancy-gate.sh` before `git push`) failed on
  every push: the offline run died in the Quarkus bootstrap resolver of the surefire fork with `Failed to resolve
  artifact com.github.dasniko:testcontainers-keycloak:jar:4.4.1`, which matches neither pattern, so no retry. The jar
  was in `~/.m2`, but its `_remote.repositories` named the repository id `central-8fac3ebd...` instead of `central`
  (likely another tool downloaded it; not proven). One manual online run of the gate's Maven command fixed it. Fix
  (not done): add `Failed to resolve artifact` to the retry pattern, with a case in `just test-hooks`;
  `scripts/hooks/**` is a guarded path, so the pull request needs the owner's `guardrails-approved` label. Until
  then: run the gate's Maven command once without `-o`.
- **PostgreSQL 19 leftovers** (WP144, ADR-0073): CloudNativePG 1.30.2 and Keycloak 26.8.2 do not list 19 yet and
  Flyway 12.0.0 warns ("newer than the version Flyway has been verified with"); none refuses it. When CloudNativePG
  1.31 (about 2026-12-01), a Keycloak or a Flyway release lists 19, update ADR-0073's table. The CloudNativePG path
  for a cluster that holds data (import into a new cluster) is described in `docs/runbooks/postgresql-major.md`, never
  run (no such cluster exists); `pg-major-move.sh --apply` past the dump and the way back ran against stubs only (the
  orchestrator's run on the owner's stack covered the forward path).
- **Cloud slice: unproven until the first apply** (WP104, ADR-0050; the apply itself is a Pending user action). Only
  written, every step marked NOT YET RUN in `docs/runbooks/cloud.md`: plan, apply, cloud-init, the kubeconfig fetch,
  `install.sh`, seed and smoke through `with-cloud.sh`, destroy; the `docker run` Trivy fallback in CI. To check at the
  apply: that `ecs.g7.large` is sold in Jakarta, that cloud-init reads user data with IMDSv2 only, that disk encryption
  needs no extra KMS setup, that ServiceLB keeps the client IP (the per-IP rate limits need it); costs unknown.
  Afterwards: narrow the deliberately broad RAM policy (`ecs:*` / `vpc:*` in the region) from ActionTrail. Limits of
  the slice: one node, no HA, no backups; a self-signed certificate (browser warning, no service worker, so no offline
  mode) and no HTTP-to-HTTPS redirect; SSH and the Kubernetes API open to `admin_cidrs`, SSH host key trusted on first
  use; dev users and Mailpit on a public host. Smaller: the Envoy Gateway chart pinned by version, not digest (as on
  kind; the CNPG manifest is checked against a SHA-256 since WP152); `seed-users.sh` and `smoke.sh` read `.env` only, not `ENV_FILE`; Trivy has no Alibaba Cloud
  checks (the security assertions live in `tofu test`), Checkov is optional and not in CI. Later slices: TLS
  certificates (cert-manager / Let's Encrypt), real SMTP, CloudNativePG backups to object storage, External Secrets
  against a real store, real users. Before real academies use a public deployment: minors' health data on the
  internet brings GDPR obligations that kind does not have.
- **Observability leftovers** (WP120, WP143; ADR-0046 amendments, ADR-0074): pdf-service and finance-service trace their own `/q/health` probes and `/q/metrics` scrapes (the
  dashboard filters them, Tempo still stores them) and have no request metrics of their own (only span metrics);
  once, under VM load 40, core's spans of one trace were stored twice (same span id, most likely an OTLP retry); the
  memory of the `lgtm` pod (working set 529-677 Mi, peak 1257 Mi) fits kind only with compose stopped. Alerting on
  `hoops_authz_denied_total` and the audit lines is not built. Since WP143 (database spans): the scheduled jobs start
  no trace (`quarkus.scheduler.tracing.enabled` would give the nightly jobs traces with their SQL; a separate
  decision), so a job's database spans have no parent and are dropped; the per-poll span count
  of core's outbox is not measured (a probe showed 0 database spans, cause not established);
  `quarkus.otel.traces.sampler` must stay `parentbased_traceidratio` while `DatabaseSpansNeedAParent` exists (the
  bean refuses to start otherwise).
- **Test Academy demo data** (WP107): the seeded live match (Tigres) stays LIVE for ever with the first run's start
  time; measurements and test results are found by "the player has any", so their dates stay those of the first run;
  the mock's names ("Academia Demo", the pictured players) are not representable on the `test*` logins (jersey
  mapping in `docs/runbooks/local-stack.md`); a full run takes 1.5–4 minutes (Keycloak logins, gateway rate limit). WP123's finance demo
  data (`ensure_finance`) ran on compose after 9bb4bdb2 (a `-0` day offset that BSD `date` rejects had failed it on
  macOS): created once, then idempotent.
- **Tenancy-gate hook, accepted false positives** (WP93, orchestrator ee5f64cc, WP154): an unquoted `echo git commit`
  and a heredoc with unbalanced quotes still run the isolation check (unsure cases gate, by choice); a commit message
  or PR body that mentions a push adds the role check, and heredoc text that looks like a destructive command asks
  once. The hook that runs is the main checkout's copy, as configured at the session's start. A `git commit` inside a
  helper script is still not seen (WP128). Under load the isolation check's Testcontainers start can time out: the
  eleventh round's gate log has three `isolation-check failed` blocks, each followed by a pass at the same commit;
  WP153 names a Postgres Testcontainer timeout under load, WP151's two are not explained (to verify).
- **Chart 0.16.0 leftovers** (WP151, ADR-0079): the migrations' init containers and the egress policies are proven
  only by fresh `up.sh --deploy --from-host` installs on kind (smoke 68 checks) and the chart tests; **not run**:
  `up.sh --deploy --eso`, Tilt, the cloud install, and an upgrade from chart 0.15.0 (it rolls the four services, and
  Keycloak and pdf-service once). On kind only the database was probed as an allowed egress target: core's own calls to
  game / athlete usage, pdf-service and SMTP and Keycloak's to Mailpit are rendered and chart-tested, not exercised. The
  cloud render keeps Kubernetes' 600 s progress deadline (kind has 900 s); a fresh node can need longer. `just
  db-role-check` does not look at the chart's serving pods: `deploy/helm/tests/run.sh`'s "no serving container names a
  migrator credential" could join that gate (`scripts/hooks`, a guarded path). `finance-service migrate` logs nothing
  while it waits and says "database not reachable" also for a refused password (one line per failed attempt with the
  error class). A real SMTP relay, platform collector or managed database needs an `egress.extra` rule
  (`docs/runbooks/release.md`). A fresh kind install takes about 11 minutes on this network (images pulled one at a
  time).
- **Chart leftovers** (WP100, WP111, WP118, WP120, WP136, WP139, WP144, WP146): chart 0.15.0 (library chart `hoops-lib`)
  was proven on kind only with `smoke.sh` (57 checks: WP139; WP144 on PostgreSQL 19.0; WP146 on a quiet VM after
  its probe changes); WP136's own proof never reached a Ready stack on the loaded VM; `up.sh --eso` not run since.
  `tilt ci` last ran on chart 0.9.0; not re-run on 0.10.0 to 0.15.0,
  so the Tilt resources `pdf-service`, `finance-service` and `lgtm` (port 3000, replacing `jaeger`) are unproven;
  the e2e journey did not run on kind this round (the round's kind proofs are `smoke.sh` runs: WP111 on 0.11.0, WP118
  on 0.12.0, WP120 on 0.13.0, the last with images built before WP119 and WP123 merged, so the dues, expenses and
  exports never ran on kind); ESO and Reloader were not re-proven with the two new services' Secrets; ESO has no
  `hoops-smtp` entry by default (core sends without a password unless `.env` sets `SMTP_PASSWORD`); the Gateway showed
  `Programmed=False` once after a proxy readiness flap under load; services are liveness-killed at VM load 13-66 (seen
  again at load 40 in WP120).
- **e2e and ZAP for the new services** (WP123): the finance ZAP scan has run only in CI (first through the gate on
  3f964fb2, run 43815905637); whether the pre-accepted export lines of `.zap/api-finance.conf` ever match is unknown
  (drop them if not); the `e2e` job now builds the Rust and Go images too (timeout raised to 130 min); finance behind
  the compose nginx needs `HOOPS_FINANCE_BIND=0.0.0.0` on Linux (3f964fb2; macOS works with the default 127.0.0.1). The journey's first real core -> pdf-service and game
  -> pdf-service calls ran on compose on 2026-11-16 (the orchestrator's `just e2e` after the WP123 merge: 38 tests, 0
  failures, `JourneyTest` 32 steps, none skipped).
- **kind install under VM load** (WP139, WP146, ADR-0076): Keycloak's deadline and the probes are fixed for kind
  (Resolved), but a fresh `up.sh --deploy` beside a Maven build on the 2-vCPU VM still fails: in WP146's run 1 on the
  CNPG webhook (fixed since), in runs 2 (load 85-123) and 3 (all fixes, load 32-63) with services InProgress after
  helm's 15 minutes (run 3: core, game, athlete killed by their probes, the kube-apiserver restarted; WP146 sums it up
  as "a VM load of 50 to 60"); the same cluster passed `up.sh`, seed and smoke (57) once the build had ended. Raising helm's timeout
  would only hide it; more vCPUs is a Pending user action. otel-collector and lgtm also restart under load (5-6
  times); their probes are unchanged (not app workloads).
- **kind smoke's outbox wait has no test** (WP144, WP146): `deploy/kind/smoke.sh` waits for core's published counter
  to grow by academy B's two events before reading finance (WP144's race fix, 5b71693c); the two failing smoke runs
  were its only red, and no committed test covers the wait.
- **Timing-sensitive tests under load**: core's `TenantUsageResourceTest.aPeerSlowerThanTheTimeoutCountsAsUnavailable`
  (a wall-clock bound, 3583 ms > 3400 ms) failed once in WP143's run while the commit hook's Keycloak check ran beside
  it, and once in WP146's runs (orchestrator's note; WP146's handover does not name it); core's
  `PlatformEventBackfillTest.withoutATenantEveryAcademyIsBackfilled` failed once with a 30 s `SocketTimeoutException`
  during WP146's first kind run (WP146 open point 3). Both green alone and in the fresh runs; not investigated.
- **A Keycloak admin login 401 in `just seed-users`** (orchestrator, WP142 merge): the first e2e attempt stopped on
  the script's second admin login (401); the retry passed and it did not recur. Cause not established.
- **Maven's resolver prefix filter** (WP144, WP145, orchestrator 4ed1a1e4): even with `-o`, Maven fetched
  `prefixes.txt` from repository.jboss.org and hung on its socket while that host answered 503 (2026-11-24). The hooks
  now run Maven offline first (`scripts/hooks/_common.sh`, `maven_offline_first`, tested since WP146) but do not set
  `-Daether.remoteRepositoryFilter.prefixes=false`; a plain `./mvnw -o` and `build-images.sh --from-host` need it
  while jboss is down.
- **`env.sh` with no JDK 25 anywhere** (WP146): it keeps a wrong-major `JAVA_HOME` (with a warning); unchanged and
  untested, because macOS always finds one through `java_home`.
- **Infra findings left** (WP139, WP136, WP144): the Keycloak realm retrofit in `infra/keycloak/seed-users.sh` (INF-07)
  is no longer needed by the owner's stack, whose Keycloak database was created fresh from the current realm file at
  the WP144 merge (2026-11-24); deleting it (with `test_local_stack.py`'s
  `test_the_retrofit_reads_the_realm_file_with_one_helper`) is a candidate, unless other stacks with old realms remain; the realm JSON keeps its
  per-client audience mappers, only guarded by `test_local_stack.py` (INF-08: worth it only with a fourth client); the
  tofu outputs and rules were not merged (INF-11: merging renames resources through `moved` blocks for no behaviour
  change); MailHog has no release after v1.0.1 (2020, amd64 only), kind already uses Mailpit, and moving compose to
  Mailpit needs the e2e `MailSink` (it speaks both) and the docs; the Containerfiles' pom-first layer split and the
  `web` stage reorder (DEP-05, DEP-06), labels by `--label` (DEP-11), the nginx step (DEP-10) and the ad-hoc renders of
  `run.sh` (DEP-12) were left; `shellcheck` reports 237 findings in the kind scripts and `run.sh`, unchanged by WP136.
- **CI findings left** (WP133, ADR-0065): CodeQL keeps its own build and `trivy-fs` its own Maven resolve (CI-01 part
  a); no cache or image hand-over between `e2e` and `images` (CI-06: medium risk, cannot be tried without a run); the
  passive ZAP baseline stays in `ci.yml` (CI-08, ADR-0045); the `podman build` lines of `images.yml` and
  `scripts/build-images.sh` differ (tags, build args) and web / pdf / finance are not one matrix; the `bump-pins` PR
  still lists the Trivy tag of `ci.yml` as a hand bump (workflow file).
- **Supply-chain residuals** (WP152, ADR-0068 amendment, TM-04, TM-05): `apk upgrade` and the nginx.org package in
  `web.Containerfile` fetch signed packages at build time (the pinned base still carries fixable HIGH CVEs, so the
  Trivy gate needs them); the Envoy Gateway and ESO charts are pinned by version only (Envoy's would need a digest form
  in `platform.sh` and a chart kind in the bump; ESO is in `deploy/kind/up.sh`); Maven's `-C` does not re-verify
  artifacts already in a local repository; generated Dart client packages have no lock file (`gen-api.sh`); the Trivy
  pin in `ci.yml` is bumped by hand; `setup-flutter` downloads the 1.5 GB Flutter archive per job (no SDK cache); a
  Semgrep ruleset that changes upstream stops `semgrep` on every pull request until the weekly bump PR (by design);
  `cirruslabs/flutter`'s last tag is older than `pubspec.lock` needs, so `WEB_SOURCE=flutter` cannot build the app.
- **`infra/compose/README.md` gives the volume reset unmarked** (WP154 open point): line 43 shows `podman volume rm
  hoops_pgdata-19` without saying it is the owner's step, unlike the runbooks that WP154's test keeps marked.
- **Transient CI failures of the eleventh round**: `ci` on c5459555 (run 46224081171) needed a re-run: Maven Central
  answered HTTP 403 for the SpotBugs plugin pom before any test ran (not caused by the `-C` checksum policy,
  orchestrator's note). Not transient, and a lesson: ZAP 40018 on core's audit export failed a check before PR #25
  was merged; the orchestrator called it a flake and merged on a green re-run, and it recurred on `main` (`e2e`
  46191161436 on ecadda31, step "ZAP API scans"; cause and fix: PR #27). A red security check is investigated before a
  re-run counts.
- **Transient CI failures of the ninth round** (no code involved, green on the next push): Maven Central download
  failures in `ci` `backend` on 498519fb (spotbugs-maven-plugin pom, run 45229849934), `images` athlete on beaaffaf
  (quarkus-bom, 45249223638), `ci` `trivy-fs` on 2195fa03 (quarkus-bom, 45308886563), `ci` `zap-baseline` on fe792e33
  (45297467783) and `e2e` "Build the services once" on 35e685d8 (surefire plugin, 45190316386); `ci` `trivy-fs` on
  393b5676 (45274489084) resolved the `dependency:` prefix to `org.codehaus.mojo:dependency-maven-plugin:1.0` ("Could
  not find goal 'go-offline'"), most likely after a failed metadata download; full plugin coordinates in `ci.yml` would
  avoid the prefix lookup. The `e2e` ZAP step failed on 312cf764 (45273120302, the game scan) and 0c1ac2ae (45289864232,
  the core scan): ZAP's daemon could not start its proxy ("BindException Address already in use"), terminated, and the
  scan script gave up after 600 s; the other scans of the same runs passed, and so did the next runs. Probably a port
  still held by the previous scan's container; not investigated.
- **dependency-check flakes on the NVD API** (eighth round): the `ci` job `dependency-check (aggregate)` failed on
  54e7a2da (run 43741030041), on 2f51edb3 (run 43813211248) and on the first attempt of 7f7d4284 (run 43811663987)
  with "NVD API request failures" (an NVD 503, third-party outage) and passed on the next push or re-run. A re-run is the fix; no finding was involved.
- **Distroless images have no shell** (WP114, ADR-0054 "What is lost"): debugging uses `kubectl debug` with an
  ephemeral container, `kubectl port-forward` or the `debug-nonroot` tag; any JVM flag goes in `JDK_JAVA_OPTIONS`.
- **Test academy re-seed** (WP103): the slug stays taken after a withdraw and the Keycloak logins survive it, so a
  re-seed after a withdraw needs another slug.
- **Envoy Gateway tracing `backendRefs`** (WP86): a Gateway turns `Accepted=False` when a tracing `backendRefs` Service
  has no ready endpoint; the chart uses the collector's DNS name instead. Worth an upstream issue / a note for clusters
  with their own `EnvoyProxy`.
- **Redpanda outside kind** (WP66): the default (non-kind) sizing is unproven; the bootstrap Job never deletes ACLs or
  changes partition counts.
- **dependency-check suppressions** (WP64): check in a `dependency-check` report that keycloak-admin-client
  CVE-2026-0871 and opentelemetry-api CVE-2026-54285 show as suppressed (else adjust the packageUrl regex); they expire
  2027-05-01.
- **Per-IP limits** (WP40, ADR-0033, accepted): they can be dodged by rotating addresses (an IPv6 /64). The
  minute-boundary doubling is closed by the per-second caps (WP46).
- **Wrong Redis login fails open silently** (WP46): limits stop applying and only `WRONGPASS` / `NOPERM` in the
  `envoy-ratelimit` logs show it; no alert. The Reloader rotation of `RATELIMIT_REDIS_PASSWORD` is proven on kind
  (WP100: `WRONGPASS` for about 7 s until both pods rolled).
- **Envoy Gateway descriptor collision** (WP46, WP100): v1.9.3 and v1.10.0 build the `sourceCIDR` descriptor without
  the rule index, so a per-minute and a per-second rule on the same route collapse into one; worked around with an
  always-true `path: {type: PathPrefix, value: /}` selector on the per-second rules (ADR-0033 amendments). Filing the
  drafted issue is the owner's action (above); drop the selector once fixed.
- **No gateway body-size limit** (WP36; accepted, decision 18): Envoy streams bodies; the services reject bodies above
  2 MB with a 413 Problem. A gateway limit needs `BackendTrafficPolicy.requestBuffer`, which buffers every request.
- **Port 18080 while Tilt runs** (WP42): Tilt's Keycloak port-forward holds 18080, so the runbook's 18080 forward for
  the journey on kind only works after `tilt ci` / `tilt up` has exited (use another local port, e.g. 18081). In the
  Tilt UI `mailhog` and the services' NetworkPolicies are still "uncategorized" (pre-existing, cosmetic).
- **json-schema-validator 3.x** (WP43): blocked while `swagger-request-validator` (`openapi-request-validator-core`
  3.0.0, ADR-0027) is built on networknt 2.x (same class names, one classpath). When it moves to networknt 3.x: drop the
  maven `ignore` entry in `.github/dependabot.yml` and apply the migration recorded in the WP43 handover (pass JSON
  text instead of a Jackson 2 tree in `MatchEventJsonSchemaTest`, `MatchEventDecoder`, `EventSchema`; one version in
  the root pom). `MatchEventDecoderTest.schemaViolationMessagesKeepTheirWording` turns red if the wording changes.
  The replica decoders of WP68/WP69 use the same 2.0.8.
- **Guava pin**: drop it from the root pom once the Quarkus BOM ships ≥ 33.7.2 (WP30); the 3.40.1.2 BOM still manages
  33.6.0-jre (c8ae9580).
- **Optimised Keycloak image** (read-only root FS; KSV-0014 accepted until 2027-03-31; not now, decision 63).

### v2 (by decision)
- **[v2] Fail-stop consumer and health** (WP68, ADR-0037 §5): a consumer that exhausts its retries turns liveness and
  readiness DOWN, so a long database outage restarts game/athlete pods also in `rest` mode (the consumer runs in both
  modes); revisit if it bites.
- **[v2] Billing module** on the existing seams (`billing.*`, `EntitlementService`, outbox events); stays in core, in
  Java (ADR-0051: not one of the Go / Rust services).
- **[v2] Purge job** for withdrawn tenants after the retention period; also the only clean-up of old
  `core.audit_event` rows (decision 8: no separate retention job) and of decided academy requests (WP90).
- **[v2]** Push notifications, native images, Pact broker.

## Resolved
Guardrail follow-ups after the eleventh round (the owner's decisions of 2026-11-29; branch
`chore-guardrail-follow-ups`, ADR-0078 amendment; each line names the open item it closed):
- **`.env` deny lines for `.claude/settings.json`** (AG-06, decision 127): `Read(//**/.env)` and
  `Read(~/hoops-backups/**)`, checked by `test_agent_guardrails.py`; WP154's other proposed lines rejected (ADR-0078
  amendment). AG-06 is partly: the shell path (`cat .env`) and the OS sandbox stay open (Pending user actions).
- **Audit finding 18**: `clean-code` no longer lets the agent grant itself a test-first exception; it stops and asks
  the owner (checksum and local-edit note in `.claude/skills/THIRD_PARTY_SKILLS.md`).
- **An ask rule for the label** (WP153 open point): `gh-guardrails-label` in `.claude/hooks/tenancy-gate.sh` asks before
  `gh pr | issue edit --add-label` and `gh pr | issue create --label | -l` with `guardrails-approved` (or a label
  expanded at run time) and `gh label create | edit | clone`; the `gh api` forms were already `gh-api-write`. Hook
  tests 261/261. Not seen: flags in a variable or through `xargs`, a script.
- **The label step in `wp-round`**: Mechanics 4.6 names the owner's label as the last step before the merge and the
  ruleset's refusal of a merge before the 21 required checks are green (never `--admin`).
- **`podman logs hoops-nginx` in e2e's "Service logs on failure"** (half of "`e2e` needed three attempts on
  d6539fc6"): a group with the proxy's last 200 lines.

Eleventh round (WP148–WP154 and two fixes, 2026-11-28 and 2026-11-29; decisions 119–130; each line names the finding
or open item it closed):
- WP148, WP149, WP150 (decisions 119–121): **the threat models brought up to date**: the STRIDE model covers the system
  as built (boundaries 7–11, ratings, four attack chains, TM-01..14); a MAESTRO model of the agent-driven build system
  (`docs/security/agentic-threat-model.md`, AG-01..16); ADR-0077 (method: STRIDE, LINDDUN, MAESTRO, PASTA's rating and
  chains, VAST's keep-current rule in the Definition of Done and the round close-out); the privacy model's §9 and §10
  rewritten as built (P-14, P-15).
- WP151 (decision 122): **TM-01** serving pods held their schema's migrator password: now an init container `migrate`
  alone reads it (ADR-0079); **TM-02** no egress policy for core, game, athlete and Keycloak: now DNS plus a list per
  service. Chart 0.16.0; kind smoke 68 checks.
- WP152 (decision 122): **TM-04** floating images, tools and installs; **TM-05** wrapper, Maven checksums, pub lock
  file, Semgrep rules; **AG-12** pre-commit revs, docs requirements: digests, checksums and `--enforce-lockfile`, each a
  `scripts/bump_pins.py` entry (ADR-0068 amendment). Also the "SAST drift" item's registry part (rulesets pinned by
  SHA-256). Residuals under "Infra, CI, e2e".
- WP154 (decisions 125–127): **AG-01** (hook half) and the open item "Tenancy-gate hook checks the session's checkout,
  not the commit's worktree" (eighth to tenth rounds): the hook gates the checkout the git command acts on and blocks
  one it cannot tell; **AG-14** no `jq` blocks; **AG-07** destructive commands ask the owner (`ASK_RULES`); **AG-10**
  gate log `claude-gate.log` (partly: no `WP:` trailer); **AG-03 = TM-11** gitleaks without the `docs/` and
  `.claude/skills/` path allow-list; **AG-11** checksums of the vendored skills; **AG-09** (partly) "Tool output is
  data" in `work-package`; **AG-13** pull request flow in `wp-round` (with the ruleset of 2026-11-29); **P-14** `pg-major-move.sh --clean-up` (ADR-0078). AG-05's runbook written (the token is the
  owner's), AG-06's settings lines proposed.
- WP153 (decisions 122, 125, 129): **AG-01** (CI half) job `keycloak-it`; **AG-02 / AG-08 / TM-03** (CI half)
  `images.yml` waits in `wait-for-ci` for green `ci`, `codeql`, `semgrep`; **TM-08** (signature half) keyless cosign and
  SLSA provenance for every pushed digest; **AG-04** (tripwire) workflow `guarded-paths` with the owner's label
  (ADR-0080). The FOLLOW-UPS item "no signed SBOM attestation" is half done (images signed, SBOMs not).
- Fix PR #25 (ecadda31): **distroless digests after CVE-2026-124851** (libzstd1 HIGH made `images` job `pdf` red on
  da844937, run 46183076135): java25, cc and static digests moved; `bump_pins.py` now tracks `cc-debian13` and
  `static-debian13` too.
- Fix PR #27 (7e76fae3): **"ZAP 40018 on core's audit export, seen once"** (ninth round) and half of "`e2e` needed
  three attempts on d6539fc6": the cause is the compose nginx export brake answering 429 to part of ZAP's boolean
  probes; two dated 40018 acceptances in `.zap/api-core.conf` (expire 2027-05-29), and nginx's own 429 now carries the
  deny pages' security headers (it had none: ZAP 10038, 10063).

Tenth round (WP142–WP146, 2026-11-24 and 2026-11-25; decisions 114–118; each line names the open item it closed):
- WP144 (decisions 114, 115): **PostgreSQL 19** (owner's wish of 2026-11-24): PostgreSQL 19.0 everywhere
  (`postgres:19.0-trixie` in compose, the test harnesses and `images.yml`; CloudNativePG `19.0-minimal-trixie` in the
  chart), one minor pinned in all five places and bumped only when both registries publish it; a compose volume per
  major (`hoops_pgdata-19`); `scripts/pg-major-move.sh` dumps and recreates a compose stack; a CloudNativePG cluster
  with data moves by import (runbook `postgresql-major.md`) (ADR-0073). No dependency refused 19, so the 18.7
  fall-back was not taken. Leftovers under "Infra, CI, e2e" (PostgreSQL 19 leftovers).
- WP144, orchestrator at the merge (decision 115): **database bootstrap from the one role list on a fresh compose
  volume** (WP139, INF-03): `scripts/pg-major-move.sh --out ~/hoops-backups/pg17 --apply` on the owner's stack
  (2026-11-24): dump made, stack on PostgreSQL 19.0 on the fresh volume `hoops_pgdata-19`; then `just seed-users`,
  `just services-up`, `just seed-academy`, `just finance-up`, `just events-backfill force` (60 events appended, 0
  failed), `just events-drift` ("the replicas equal core"), the eight app and migrator roles present, e2e 38/38,
  isolation check 6 + 4 passed. The old volume and the dump are kept (Pending user actions).
- WP145 (decision 116): **trigram index for the item search** (WP78, ADR-0041): not built, by measurement. Decision 116
  asked for the index; WP145 measured on PostgreSQL 19.0 that under RLS the app role's non-leakproof `lower(…) like`
  is never an index condition, so a GIN trigram index leaves the plans unchanged, and the searches take under 1 ms
  through the RLS owner index (ADR-0075, amends ADR-0041 §5). A decision changed by evidence; revisit only if an
  academy's own exercises or items reach tens of thousands.
- WP143 (decision 116): **no database spans in any service** (Observability leftovers): core, game and athlete report
  their SQL through `quarkus.datasource.jdbc.telemetry=true` in common-quarkus, finance through its own pgx
  `QueryTracer`; `db.statement` is the parameterised text, the `set_config` span is kept, a database span without a
  parent is dropped (ADR-0074, amends ADR-0046). Orchestrator's Tempo proof on the owner's compose stack at the merge
  (the e2e journey with `QUARKUS_OTEL_SDK_DISABLED=false QUARKUS_OTEL_TRACES_SAMPLER_ARG=1.0
  HOOPS_OTEL_SDK_DISABLED=false` and `just observability-up`): e2e 38/38; 189 traces with database spans, 1,660
  database spans (core 770, athlete 409, game 397, finance 84), no database span as a trace root, no e-mail address
  and no quoted literal in any `db.statement`. Found on the way: ids in game's exception events (Security).
- WP146 (decision 116): **the shell tests outside CI**: `env-jdk.test.sh` and `tenancy-gate.test.sh` were test
  assumptions that failed on Linux (a stub JDK 25 on `PATH`; globs instead of byte cuts), and the `ci` job `scripts`
  now runs every tracked `*.test.sh` (`ShellTestsRunInCi` in `test_workflows.py`), with `events-drift.test.sh` and the
  new `kind-cnpg-patch.test.sh`. Proven in an `ubuntu:24.04` container and on GitHub's runner (`ci` 45445935990 on
  d6539fc6, every step of the `scripts` job green).
- WP146 (decision 116): **Keycloak's start on kind under load** (WP139, kind install under VM load): on kind only,
  Keycloak, the five services and the CloudNativePG operator get 5 s probe answers, a kill after a minute and 5
  minutes to start; Keycloak's progress deadline equals helm's 15 minutes; `up.sh` waits for the operator before
  helm (ADR-0076). Keycloak survived twice WP139's load; the install beside a build still misses 15 minutes
  (Infra, CI, e2e).
- WP142 (decision 116): **the outdated pins and the stale bump-pins PR #21**: the 12 outdated pins applied with
  `scripts/bump-pins.sh --apply`, workflow files included (distroless java25 digest, Redis 8.12.0, Redpanda v26.3.1,
  Mailpit v1.34.0, otel-lgtm 0.41.1, Trivy 0.76.2, Semgrep 1.186.0, oras v1.4.0, the ZAP digest, CloudNativePG
  1.30.2, Reloader chart 2.2.21); the bump script tracks PostgreSQL. The owner's Redpanda volume moved to v26.3.1 in
  place at the merge (one way: the release notes name no downgrade path). CI on c9daa73e ran Trivy 0.76.2, Semgrep
  1.186.0 and the ZAP API scans with the new digest green (`ci` 45389069608, `semgrep` 45389069425, `e2e`
  45389069367).
- WP147: the docs that named PostgreSQL 17 as current; `docs/runbooks/release.md` §6 lists the PostgreSQL pin and
  `docs/security/sast-dast.md` reads the Semgrep image from `semgrep.yml` (WP142 open point 2).
- Orchestrator (no work package): **4ed1a1e4 `fix(hooks)`**: repository.jboss.org answered 503 for hours on
  2026-11-24 and Maven waited on it although nothing needed downloading, so the commit and push hooks timed out;
  `scripts/hooks/_common.sh` runs Maven offline first and goes online only when the local repository lacks an
  artifact (tests added by WP146).

Ninth round (WP126–WP139, 2026-11-23 and 2026-11-24; from the audit of 2026-11-23, decisions 104–113; each work
package's handover ends with an ID-by-ID table of its findings):
- WP129 (decision 105): **the family tab lists the first 50 dues** (Finance leftovers): `playerDues` reads every page
  through `fetchAll`; the 20 first-page-only reads of the web do too, the four pagers are one kit `Pager` (ADR-0061);
  the live match stops polling when left (WEB-01).
- WP138 part 4: **the demo mock answers 409 `CURRENCY_NOT_SET` for the season balance without a currency** (Finance
  leftovers): it answers 404 like finance-service (red test first, `mock_finance_reads_test`). How the balance screen
  shows that 404 against the real service is still to check (Finance leftovers).
- WP138 (decision 108): **two imitations of the services in the web tests** (WEB-02): every widget and provider test
  runs the real repositories on the demo mock, seeded per test; the repository fakes went (3,565 lines to 0), 18
  mock/fake differences were decided against the contracts, `MockAuthService` and the mock are kept out of a release
  build (`tool/verify_no_mock.dart`) (ADR-0070).
- WP131: **no retention job for finance's `applied_event`** (finance replica housekeeping): pruned daily after 7 days,
  per academy in batches of 1000 under the lock `finance.replica-retention` (ADR-0063); the contract guard of the Go
  tests no longer lets 501 or an undeclared status pass (FIN-15); one test Postgres per `just test-go`.
- WP137: **finance.yaml declares no 413 / 415** (WP131 open point): `finance.yaml` 1.1.0; one copy of the projection
  vectors (ADR-0014 amendment); the shared settings, Problem plumbing, paging, `PagedQuery`, language, clock and the
  pdf client in common-quarkus (ADR-0069).
- WP126 (decision 109): `game.sync_receipt` dropped (V9); the feed cursor race (a batch committed while a page was read
  was skipped) and a record parked twice (V8 unique position) fixed (ADR-0030, ADR-0037 amendments).
- WP127: athlete's tenant zone from the caller's context, not a stale registry row; the per-request roster memo and
  `teamsOf` (ADR-0059); the 90 % domain gate for athlete, which had none; the Monday-dependent `ScheduleApiTest`.
- WP128: core's guardian-link N+1, the outbox sent per batch (ADR-0060), the measured eligibility-case index (V21),
  Quarkus boots of core's tests 6 → 4, `TemporaryPasswordSweepTriggerTest` independent of load.
- WP130, WP134 (decisions 106, 107): the replica pipeline and the membership rule once in common-quarkus (ADR-0062,
  ADR-0066); game's 500 on a replica team without a season end fixed.
- WP132 (decision 112): pdf-service's token leeway 0 s and its Problem slugs as common-quarkus' (ADR-0064); WP131 the
  same leeway for finance (ADR-0063).
- WP133: concurrency groups, each gate once, composite actions, `gen-api.sh` reads the generator version from the pom
  (ADR-0065).
- WP135: one home for web dates, validators, error words, states and server exports (ADR-0067); a measurement shown
  with 0, 1 or 2 decimals depending on the widget fixed.
- WP136: the library chart `hoops-lib`, one pins file for kind and the cloud, delta snapshots (ADR-0068); `up.sh
  --deploy` without `--from-host` under macOS bash 3.2 fixed; four core routes Tilt left "uncategorized" grouped.
- WP139 (decision 110): **`localhost:8180` and the several names of the realm URL** retired (`OIDC_AUTH_SERVER_URL`,
  `KEYCLOAK_ADMIN_URL`, ADR-0071); one sourced PKCE helper for four scripts (two sent the password unencoded); the
  database roles from one list (ADR-0006, ADR-0055 amendments); MailHog pinned by digest in compose; `dependabot.yml`
  names where the pins live.
- Orchestrator, at merge time (no work package):
  - 2c47222f: after WP128 moved core's `set_config` calls into `SessionSettingsRepository`, Semgrep saw one place
    instead of each cross-tenant path (`semgrep` red on 4317662a, 745f40f7, 498519fb): a new rule flags every call of
    the helper and the six call sites are accepted again; core's model page regenerated (`model-diagrams` red on
    745f40f7 and 498519fb).
  - bf586552: the chart test read the OTel build keys from the services, which WP137 had moved into common-quarkus
    (`ci` `helm-chart-tests` red on 2195fa03 and 21af40a0).
  - b8443244: `e2e/bin/services-up.sh` builds the images in their own compose call (the `docker-compose` v2.15.1 that
    `podman compose` uses on the owner's Mac refuses `up --no-deps --build`); then `just e2e` on compose after the
    WP139 merge: 38 tests green. The owner's `.env` was checked for WP139's renames and needed no change.
  - The `ci` `backend` red on 7f2a75a7 was the Monday-dependent athlete test (fixed by WP127).

- **Season rollover wizard** (WP141, ADR-0072; found by WP138 part 2): the wizard sent the opened season as both
  the path's target and `fromSeasonId`, which core refuses (`ROLLOVER_SAME_SEASON`). The opened season is now the
  source and the wizard asks for a target among the seasons that start later (the next one by default; without
  one the run button is off); a target that already has teams has its own message (es / en / id). The demo mock
  follows core: path = target, body = source, the same refusals, no season created. Web 1958 tests (WP141's run).
  Not checked in a browser. Left in the mock: it ignores `cloneStaff` / `clonePlayers`, and its eligibility case
  points at the source team where core's points at the copy.

Eighth round (WP111–WP124, 2026-11-15 and 2026-11-16; each line names the open item it closed):
- WP114 (decision 87): **`images` red on `main`** (14 HIGH `krb5-libs` in the UBI runtime): the three Java services
  run on `gcr.io/distroless/java25-debian13:nonroot` pinned by index digest, no shell, uid 65532 (ADR-0054); Trivy 0
  findings locally. First green `images` run since 2026-11-10: 43739804752 on d31dfd05 (the WP114 merge), so also the
  first amd64 build of the new base.
- WP111, WP116, WP117, WP122 (decisions 89, 90): **PDF renderer in Rust (`pdf-service`)** and **"PDF later" of
  decision 67**: a stateless Rust service (`pdf.yaml` 1.0.0, ADR-0052, toolchain through `just`, CI, images, chart
  0.11.0 sub-chart without a route, Tilt) renders the team roster and the match sheet in es / en / id; core prints the
  roster through it (`Accept: application/pdf` on `roster:export`, core 3.7.0, audited with `format` `pdf`) and game
  the match sheet (`box-score:pdf`, game 2.4.0); the web has two PDF buttons. Leftovers under "Product / contract
  decisions" (PDF leftovers).
- WP118, WP119, WP123, WP121, WP124 (decisions 92–99): **Academy finance in Go (`finance-service`)**: settings and one
  currency per academy, fee plans (monthly, quarterly, once per season), dues by hand and by a daily job, one full
  payment per due with void, waivers and amount changes with a reason, expenses in six fixed categories, the season
  balance, CSV exports of dues and expenses (`finance.yaml` 1.0.0, 26 operations, none 501; ADR-0055, ADR-0056 and two
  amendments; chart 0.12.0); the tenancy harness rebuilt in Go and wired into `just isolation-check` /
  `just db-role-check`; the web's Finance area for ADMIN, the coach's status view and the families' dues tab. Leftovers
  under "Product / contract decisions" (Finance leftovers) and "Backend".
- WP113 (decision 101): **PMD maintainability gate in `verify`**: PMD 7.29.0 and CPD bound to `verify` in every Java
  module, thresholds from the code of 2026-11-15, five PMD and one CPD exclusion with reasons (ADR-0053,
  `docs/quality/pmd.md`).
- WP112 (decision 102): **LINDDUN privacy threat model**: `docs/security/privacy-threat-model.md`, findings P-01..P-13
  now listed under "Security".
- WP120 (decision 91): **Observability backend**: one Grafana LGTM pod (`grafana/otel-lgtm` 0.41.0 by digest) behind
  the collector on kind and as a compose profile (`just observability-up`), metrics through the collector, three
  dashboards, 24 h retention, anonymous Viewer; the in-memory Jaeger stays only in the cloud values (ADR-0046
  amendment, chart 0.13.0). Leftovers under "Infra, CI, e2e".
- WP115 (decision 100): **No avatar menu on the academy chooser** (language and theme cards on the chooser; the
  profile screen still has none, under "Web app"); **compose nginx `limit_req` for the CSV exports and the public
  academy request** (10/min + 2/s per IP, as the gateway) and so that part of the **Sign-up leftovers**; **Audit event
  wording** of `team.roster_exported` ("the team's current coach").
- WP116 (decision 100): **the audit `team` target shows the type without a name** (Export follow-ups): the academy
  trail and its CSV name the team (`AuditTarget.displayName`, core 3.7.0); the platform trail keeps team ids (ADR-0029).
- WP117 (decision 100): **game on `replica` without its consumer**: game refuses to start on that pair, as athlete
  does; `ReplicaRosterSourceTest` runs with a consumer.
- Orchestrator, at merge time (no work package):
  - 4d10d7cf: the compose nginx limit of WP115 counted the super admin's `GET /platform/academy-requests` too and broke
    the journey (`e2e` red on 5af6b6ea, 97b10331, d31dfd05, 4d10d7cf); it now limits only the public POST. ef6cb697:
    the dated ZAP acceptance for 40018 on that path, raised on the 4d10d7cf run (under "Acceptances with an expiry");
    every `e2e` run on `main` green from 54e7a2da on.
  - 54e7a2da: `tenant_timezone_test.dart` failed late on Sundays in UTC (the `ci` job `flutter` red on 97b10331,
    d31dfd05, 4d10d7cf on 2026-11-15, a Sunday); the test now takes its day from the academy zone's week.
  - dd54179d: the realm's `pdf-service` audience mappers on the `core-service` and `game-service` clients (WP111 could
    not touch Java; ADR-0034 amendment by WP116). fe0a1e9a: the web client's `finance-service` audience line in core's
    `RealmTokenPolicyTest` (WP118's realm change made exactly that test red).
  - 0c9309aa: the `images` job's finance check may not fail on its container cleanup (`images` red on 53df1e6e, run
    43792899975); a9649e02: Go is installed before CodeQL's init so the Go build is traced (`codeql` red on 53df1e6e and
    0c9309aa).
  - The owner's `.env` in the main checkout got the three finance keys (copied from WP118's worktree), and the
    orchestrator ran `just e2e` on compose with WP123 merged (38 tests, 0 failures, 32 journey steps): the first real
    PDF calls.
  - After the docs pass was cut: 9bb4bdb2 (the seed's finance phase failed on macOS on a `-0` day offset, HTTP 400
    after the dues; then the backfill and two seed runs on compose), 031e1155 (`services-up.sh` starts pdf and finance
    with `--no-deps`; CI compose had recreated Postgres, Redpanda and Keycloak under the running jars, e2e
    43813211365), 3f964fb2 (`HOOPS_FINANCE_BIND` for Linux, e2e 43814612481: 502 on `/api/finance`). On 3f964fb2
    `ci`, `e2e` (32 journey steps, four ZAP scans), `codeql` and `semgrep` green.
  - Interruptions: a network outage stopped wave 2 for about five hours (the watchdog resumed the agents); a usage
    limit stopped wave 4 once (resumed after the reset).

After the seventh round (2026-11-15, with the owner; no work package):
- **Upgrade to JDK 25** (WP109, decision 81; pull request #7): `main` merged into `jdk-25` (conflicts in ADR-0003,
  `conformance.md` and this file only), verified there on JDK 25 and merged into `main`. On the branch before the
  merge: `./mvnw -B -ntp -T 1C verify` 3,388 tests, 0 failures, 26 skipped, gates met; the 26 journey steps green on
  compose against the three services running on JDK 25; PIT at every baseline with the survivors of
  `docs/quality/mutation.md` only (common 337/338, core 925/926, game 525/527, athlete 690/690); the three ZAP API
  scans pass their gate (game's one High alert is the accepted false positive of `.zap/api-game.conf`); `flutter
  test` 1500; chart, script, hook and diagram checks green. Not run locally: CodeQL, Semgrep, the `images` workflow.
- **Web defects found by the owner** (2026-11-15): a debug run showed a weeks-old app (the unstamped service worker
  cached for good; 5388db1c), the profile had no way back (fd02ff65), the match list kept the score it loaded once
  (0d3f3a02), the Keycloak sign-in page ignored the look chosen in the app (a94e1605, ADR-0022 amendment).
- **Web mutation scope**: `sync_worker.dart` added to the manifest; 25 of its 67 mutants survived the first run,
  twelve new tests and three listed equivalents bring it to 64/64 (7c13ce38). The full run then found the baseline
  broken since WP105 (493/494: `locale_controller.dart`, the test of a language choice had moved to a file the manifest
  does not run); a test in `locale_test` restores 100 %. The monthly `mutation` workflow would have caught it.

Seventh round (WP104–WP109, 2026-11-14; each line names the open item it closed):
- WP104 (decisions 76–78): **Cloud deployment, first slice**, as code only: an OpenTofu module for one k3s VM on
  Alibaba Cloud, Jakarta (VPC, security group, key pair, `ecs.g7.large`, EIP with an sslip.io name, encrypted local
  state), cloud values for the chart and `deploy/cloud` scripts, `just tofu-check` with 25 `tofu test` runs against a
  mocked provider, CI job `tofu-check` (ADR-0050). Nothing applied; what stays unproven is under "Infra, CI, e2e".
- WP105 (decision 79): **Theme switch: light / dark / system** (default system, remembered in the browser); language
  and theme moved from the profile screen to the menu behind the avatar, the landing header got a theme button.
- WP106, WP108 (decision 83): **Roster export for a former coach**: the roster CSV is for ADMIN and the team's current
  coach only; a former coach of an ended season gets 403 and no button (ADR-0048 amendment).
- WP106, WP108 (decision 84): **Own name: given and family name in `/me`** (core 3.6.0); the "Your name" form no longer
  splits the display name.
- WP107 (decision 80): **Demo data in the database that looks like the landing screenshots**: the demo phase of
  `just seed-academy` (second team, assistant coach, schedules, sessions with attendance, plans, matches finished /
  live / scheduled, injuries, measurements and tests). Leftovers under "Infra, CI, e2e".
- WP108 (decision 82): **Exercise catalogue for PARENT and PLAYER**: read-only `/training/exercises` behind an
  "Exercises" chip in Training.
- **Upgrade to JDK 25** (WP109, decision 81): closed on 2026-11-15 with the merge of `jdk-25` into `main`, see
  "After the seventh round" above.

Sixth round (WP91–WP103, 2026-11-10; each line names the open item it closed):
- WP91, WP99 (decisions 71, 73): **Super admin console: a proper admin menu**: an application admin context with a hub
  at `/app-admin` (Academies, Users, Pending approvals with a badge, Audit trail, Billing placeholder), a context
  switcher between the academies of a login and the application admin, landing on the hub (ADR-0049); `GET
  /platform/users` (core 3.4.0, V18, ADR-0029 amendment). The audit-trail landing was not reproduced (WP99 step 1).
  **Self-service name edit**: `PATCH /me` with `givenName` / `familyName` and `tenantId`; Profile → "Your name".
  Leftovers under "Web app" and "Product / contract decisions".
- WP91, WP100: **Events-off producer warnings in core**: `hoops.outbox.enabled` / `CORE_OUTBOX_ENABLED=false` keeps the
  producer from being created; the chart's `core.events.offEnv` sets it (0 Kafka lines in 5 min 40 s on kind).
  **Core test containers outside `ContainerStarts`** (WP91).
- WP92 (decisions 54, 72): **Exercise catalogue**: global (template items plus the Cooper test, es/en/id) and academy
  exercises in one table, templates reference them, quick-add from the catalogue (athlete 3.0.0, V10, ADR-0047);
  **Quick-add** in the new-session dialog and `copyItemsToPlan` in the plan editor.
- WP93: **bump-pins `Exec format error`** (skopeo pinned to the multi-arch index, an online pin test); **Claude
  commit/push hook: false positive on quoted text** (a command parser, `just test-hooks`, the result line; hardened by
  the orchestrator in ee5f64cc and 778ea6ab); **Podman machine drop-in: playbook + doctor check** (the real re-init
  path is a pending user action).
- WP94: **Entity and class diagrams per service**: generated ER and class diagrams in `docs/domain/*-model.md`,
  `just diagrams`, drift-checked in CI.
- WP95: **Design-system kit follow-ups** (ADR-0040 amendment; the rest under "Web app"), **Indonesian bottom
  navigation** ("Laga"), the `tenant.request_accepted` audit label of the **Sign-up leftovers** (and
  `tenant.events_backfilled`), **PWA precache of the landing screenshots** (English only; the capture script did not
  fail on a clean tree).
- WP96, WP97, WP101 (decisions 67–70): **Jersey number across teams: preferred number and carry-over** (core 3.5.0,
  V19; rollover already kept numbers) and **Export**: one CSV spec, the roster and audit trails as audited,
  rate-limited `:export` operations of core, player stats, box score and team calendar (CSV, deferred XLSX, ICS) built
  in the browser (ADR-0048); the web dialogs and buttons (WP101).
- WP98, WP100 (decision 66): **[v2] Events, default flip**: `replica` by default in game and athlete without the shadow
  period, `just events-drift [--kind]`, `rest` as the fallback (ADR-0037 amendment); chart 0.10.0 renders `replica`
  wherever events are on. **Duplicated test and job code** (`ReplicaRetention` and `RosterBrokerResource` in
  common-quarkus; the job stays per service), **Decoders on a missing contracts jar** (`IllegalStateException` naming
  the resource again), **Replica lag in the e2e tenant test** (the journeys wait for the replicas).
- WP100: **Chart SMTP settings for core**, **Chart version after WP84/WP85** (chart 0.10.0, keycloak 0.6.0),
  **Core restart on a fresh install can go** (`up.sh` no longer restarts core; the recovery proven by a forced SASL
  failure), **Envoy Gateway v1.10.0** (matrix checked, kind proof, ADR-0031 amendment), the kind proof of SD-08's
  Keycloak headers and of the `RATELIMIT_REDIS_PASSWORD` rotation.
- WP103 (decision 74): a seeded **test academy** through the real API (`just seed-academy`).
- Owner, 2026-11-07: **Podman API without the idle timeout** (the `--time=0` drop-in) and **NVD key for Dependabot
  PRs** (repository and Dependabot secret).

Fifth round (WP72–WP90 without WP79, 2026-11-06/07; each line names the open item it closed):
- WP72, WP73, WP74, WP75, WP77 (decisions 52, 57): **App UI redesign to the landing-page look**: design tokens
  (`HoopsColors` light/dark, spacing, radii, type, motion), a token-mapped Material 3 theme and a shared kit
  (`core/ui/kit.dart`) with a contrast test (ADR-0040, WP72); training, plans, sessions, health and roster (WP73), live
  match, match list and statistics (WP74), admin, platform, audit, profile and shell (WP75) moved onto it with their
  goldens re-recorded. **Landing page language switch and screenshots** (WP77): the language menu sits in the header,
  and the device mock-ups are twelve PNGs captured per locale (es/en/id) from the redesigned app, pinned by a manifest
  test. Kit leftovers are under "Web app".
- WP78 (decision 53, 54): **Training plans in a session without pre-assignment**: a session references any readable
  plan or template directly; **Exercises as first-class, searchable items**, this round's part: `q` finds plans by an
  item title (`matchedItems`, "cooper" finds it) and quick-add copies one or several items into a plan or the
  session's own plan (ADR-0041, athlete 2.3.0). The catalogue entity stays open (decision 54).
- WP80 (decision 62): **Ended seasons** history: past seasons' teams, matches, attendance and health records are
  readable by the former staff (`historicStaffTeamIds`) and admins, every write answers 409 `SEASON_ENDED`
  (ADR-0042; core 3.2.0, game 2.3.0, athlete 2.4.0); WP76 added the "past seasons" selector in the web lists.
- WP76 (decision 61): **Account console link** (profile entry "Account and security" opens `<issuer>/account`),
  **Template language switch** (explicit `Accept-Language`, plan notifiers refetch on a locale change), **Match edit
  entry** (edit from the list tile), **Member edits** (the member dialog keeps the e-mail of a member with a login
  before the request; the name part moved to "Self-service name edit"), **Guardian first login from the member page**
  (`member-issue-password` for a PARENT without login and with an e-mail) and the **sit-and-reach unit hint** (Catley,
  20 cm = toes) in the result list and both dialogs.
- WP81 (decision 59): **core producer never recovers after a failed first SASL login**: the publisher replaces its
  `KafkaProducer` after consecutive failed sends (`ProducerRecoveryTest`, `hoops_outbox_producer_resets_total`;
  ADR-0008 amendment); **Fresh Helm installs need a core restart** is therefore no longer needed (removing the restart
  from `up.sh` stays open). **Deletions publish nothing**: person, player, team, team-player and tenant gain
  `.removed` events (contracts, `CoreEventSchemasTest` 84). The **core backfill** (`POST /platform/events/backfill`,
  `just events-backfill`, core 3.1.0) and the first shadow evidence (416 events on compose, replicas equal core,
  parked 0, lag under 1 s, `just e2e` 23/23 with `replica` in both services) are recorded in ADR-0037.
- WP82 (decision 59): **[v2] Replica housekeeping**: every `.removed` applied as a soft removal in game and athlete
  (state nulled, reads treat it as absent; tenant removal marked, not cascaded), retention jobs for `applied_event`
  (7 days, the floor) and `parked_event` (30 days after an explicit inspection mark), counter
  `hoops_roster_replica_pruned_total` (ADR-0037 amendment; game V6, athlete V9).
- WP87, WP82 (decision 63): **Athlete Testcontainers flake under load**: root cause found (the Podman API service
  closes keep-alive connections idle for 10 s, docker-java never validates pooled connections and Apache HttpClient
  does not re-send a POST); containment `ContainerStarts` (ping, retry on a closed connection) for the test-jar
  resources (WP87) and Kafka Dev Services off in tests with one pinned broker resource per service (WP82); the
  root-cause fix `--time=0` is a pending user action. Also the two weekday-dependent athlete schedule tests (WP78
  710b18f, orchestrator b520476).
- WP87 (decision 63): **Broker Secret rotation restarts by hand**, **Rotation rollout with ESO** and **Rate-limit
  Redis password rotation**: `global.reloader.enabled` (chart 0.8.0) annotates every workload that reads a Secret and
  `deploy/kind/up.sh` installs a pinned, namespaced Stakater Reloader (ADR-0012 amendment); proven on kind by WP86
  for the database and broker passwords (Reloader rolled game-service in the second the Secret changed; CNPG role
  Secrets labelled `cnpg.io/reload`). **Load-sensitive rate-limit checks**: `deploy/kind/load-guard.sh` (2 per CPU)
  makes `ratelimit-check.sh` end INCOMPLETE on a busy machine and gives `smoke.sh` more time.
- WP86 (decision 60, 63): the **kind proofs not run** since WP65/WP71 (WP87's six, run as WP86 step 0 on chart 0.9.0):
  `up.sh --eso --deploy --from-host` complete, `--eso` with the events, the rotation, the game replica flip,
  `events.enabled=false`, `tilt ci -- --eso --from-host` (4 min 32 s). **Log shipping / OTel collector** (ASVS
  16.4.3): chart 0.9.0 `global.observability.enabled` renders an OpenTelemetry collector (traces and logs over OTLP,
  ids stripped from spans), Envoy's edge span and Jaeger in memory on kind (ADR-0046); one trace from Envoy through
  core to game and athlete proven.
- WP85 (decision 60): **Keycloak login events** (16.3.1: realm events and admin events, 30 days, jboss-logging) and
  **authorization-failure logging** (16.3.2: one structured `hoops.security` event per denial,
  `hoops_authz_denied_total{kind}`; `tenant_mismatch` 404 instead of a 500), **SBOM** (a validated CycloneDX SBOM per
  image, workflow artifact, attached as OCI referrers; the ghcr.io attach proven on 054b629, `images` run
  42354136394, after the orchestrator's ORAS fix) (ADR-0043).
- WP83, WP84 (decision 55): **SAST and DAST, next round**: SpotBugs + find-sec-bugs in `verify`, CodeQL
  `security-extended`, Semgrep with repository rules, ZAP API scans per service after the e2e journeys, a ZAP full
  scan by hand, gates with expiring acceptances (ADR-0045, WP83); findings SD-01..SD-08: 7 fixed, SD-03 accepted until
  2027-05-07 (WP84). **Double Referrer-Policy on `/auth/`**: gone with SD-08 (WP84, 5078d40): the Keycloak location
  sets its own headers, so only Keycloak's `no-referrer` remains.
- WP88 (decision 56): **Mutation scope** and **Mutation testing, next round**: pure rules extracted (`ExclusiveLocks`,
  `ProblemMapping`, `BackfillPlan`, `EndedSeasons`, `EventAdmission`, `SeasonClose`), scopes widened, survivors
  killed, baselines = the scores rounded down (common 99, core 99, game 99, athlete 100); a Dart mutation tool for the
  web rule code (`apps/web/tool/mutation`, 430/430, baseline 100, monthly in `mutation.yml`). Found and fixed a 500 in
  athlete's `Accept-Language` parsing. After WP84: common 312/313, core 777/778, game 548/550, athlete 687/687.
- WP89 (decision 63): **Image pins** auto-bump: `scripts/bump-pins.sh` (12 pins: UBI runtime, nginx, redis,
  redpanda, mailpit, Trivy, Semgrep, ZAP, Envoy Gateway, CNPG, ESO, Reloader) and the weekly `bump-pins.yml` PR
  (`runbooks/release.md` §6). The guava pin and the GitHub settings stay open.
- WP90 (decisions 51, 58): **Invitation-only sign-up**: public `POST /platform/academy-requests` (202 whatever
  happened, honeypot, rate-limited at the gateway), a super admin workbench (accept = create the academy with the
  requester as first ADMIN and a temporary password; reject with a reason, e-mailed), decision mails in the request's
  language (ADR-0044, core 3.3.0, V17; e2e steps 70–71). The leftovers are under "Product / contract decisions".
- Orchestrator fixes during the round: Semgrep acceptances for WP81's backfill helpers and WP89's bump tool
  (483d595, 94b755b), the SpotBugs exclusion for the CDI `KafkaEventBroker` (7cdded2), the offline cold-start marker
  after WP72's switcher (599d38a, WP74's open point), the SBOM attach on the rootless runner (054b629), the
  weekday-dependent schedule tests (WP78 710b18f, b520476). Every red run on `main` during the round is listed in
  `docs/HANDOVER.md` "State".
- Already resolved in the fourth round, re-checked: F-07, F-08, F-14 (`security/review-2026-11.md`).

Fourth round (WP52–WP71, 2026-11-06; each line names the open item it closed):
- WP52 (decision 34): **`clear` lists the app does not send yet** (WP44), **Jersey cannot be removed in the app** (WP44)
  and **No match edit UI** (WP45): the web app has a match edit dialog (opponent, home/away, date and time in the
  academy zone, clearable venue, periods while SCHEDULED), a jersey dialog whose empty value sends
  `clear: [jerseyNumber]`, a member personal-data dialog and the academy contact e-mail / website, all clearable.
- WP53 (decision 35): **Demo mock limits** (WP47), the main part: core reads are filtered per role (404 not visible),
  the demo user's staff row is seeded on every academy's home team (`staffTeamIds` follows it), `HOOPS_MOCK_ROLES`
  applies to both academies, successful writes persist in the browser per academy and roles (`hoops.mock.v1.*`) and
  the profile menu resets the demo data. Residual limits stay under "Web app".
- WP54 (decision 36): **Browser-level tests**, the Lighthouse and airplane-mode part: `tool/lighthouse.sh` (Lighthouse
  11.7.1 in a Podman pod) gives PWA score 1 with every installability audit passing; `tool/offline_cold_start.sh`
  reloads the app offline from `sw.js` and opens a live match with the offline banner. **F-07 residual (apps/web)**:
  cached roster, match JSON and own events are keyed by tenant (+ person) (drift schema v2) and the DB is wiped when
  another `sub` signs in (`MatchStore.bindOwner`). Also the missing platform counter labels in es/en/id.
- WP55 (decision 37): **Browser-level tests**, the CI part, and **Browser login round trip in CI**: `ci` job
  `web-browser` runs `web_smoke.sh` in mock mode on pinned Chrome for Testing + chromedriver 157; the `e2e` job runs
  "Browser login round trip (first sign-in, temporary password)" (`tool/ci_login_check.sh`); both green on `main`
  (e.g. runs 42234657432 and 42234657458 on cbb19d3).
- WP56 (decision 38): **F-08 residual (realm)** and **F-14 token audience**: realm audience mappers per client (least
  privilege) with `quarkus.oidc.token.audience` per service, refresh-token rotation with reuse detection, web tabs
  refreshing one at a time (`SerialRefresh`); ADR-0034, common 1.1.1. `offline_access` stays an optional realm scope
  that the web client does not request.
- WP57 (decision 39): **Keycloak CSP hardening** and the ASVS 6.2.4 / 6.3.3 part of **ASVS gaps**: realm
  `browserSecurityHeaders` with a CSP defining every directive (ZAP acceptances for `/auth/realms/` removed but the
  session-iframe one; residual `script-src 'unsafe-inline'` accepted, F-24), a 10,000-entry password blocklist, OTP
  optional for every login (ADR-0038).
- WP58 (decision 40): **No-op PATCH writes an empty audit row** (no row and no write when nothing changes),
  **`staffTeamIds` / `playerTeamIds`** (teams of ended seasons dropped in the academy's time zone) and **Parents via
  the guardian flow** (`createGuardian` gives a guardian with an e-mail a login and temporary password; core 2.8.0,
  ADR-0024 amendment).
- WP59 (decision 41): **Remove `resendTenantAdminInvitation`**: core 3.0.0 drops the alias (ADR-0035); the demo mock
  dropped its path too (99926fd).
- WP60 (decision 42): **Feed filter in SQL**: one statement per page for filtered viewers (recursive CTE over VOID
  chains), checked against `EventVisibility` on 60 random matches; 4 statements per page for every caller (ADR-0030
  amendment).
- WP61 (decision 43): **Template i18n**: the 10 global templates carry es/en/id texts (`name_key` + `i18n` jsonb on the
  existing tables), resolved from `Accept-Language` (header wins, `en` fallback); plans expose `nameKey` (athlete
  2.2.0).
- WP62 (decision 44): **Fitness norms, remaining placeholders**, second pass: 370 → 475 of 630 rows cited (Balague 1982
  Cooper 8–12, Lesinski 2020 T-test 12–13, Leone 2025 vertical jump 12–17); placeholders 260 → 155 (open item
  rewritten).
- WP63 (decision 45): **Not re-run after WP46**: on chart 0.4.0 `ratelimit-check.sh` passed with 1 and 2 Envoy replicas
  (incl. `acl` and `redis-down`), `tilt ci` was green on a fresh cluster, the controller-restart branch of `up.sh`
  restarted on a changed config and not otherwise, the journey ran 21/21 on kind. No code change.
- WP64 (decision 46): **dependency-check NVD cache**: "Save NVD data" runs `if: success()`; the findings below the gate
  were reviewed once (3 hits, 2 CVEs, all CPE false positives, suppressed until 2027-05-01;
  `docs/security/review-2026-11.md`).
- WP65 (decision 47): **External Secrets Operator manifests**: chart 0.5.0 renders 14 `ExternalSecret`s behind
  `externalSecrets.enabled`, `up.sh --eso` installs ESO v2.14.0 with a Kubernetes-provider store; 14/14 synced and a
  rotation proven on kind (ADR-0012 amendment).
- WP66–WP69, WP71 (decision 48): **[v2] Events**, built behind the default `rest`: Redpanda in compose, chart (0.6.0)
  and Dev Services with SASL/SCRAM per service and ACLs (ADR-0036); core's outbox publisher and the seven event
  schemas (ADR-0008 amendment); game and athlete roster replicas behind `RosterPort` with `hoops.roster.source`
  (ADR-0037); the chart wires the services to the broker behind `events.enabled` + `global.events.enabled` (0.7.0) and
  the kind smoke proves publish → apply end to end, with the athlete replica flip. The default flip and housekeeping
  stay under "v2". The game/athlete "Unrecognized configuration key quarkus.kafka.devservices.*" warnings (WP67) went
  away with their Kafka extension (WP68, WP69).
- WP70 (decision 50): public landing page at the anonymous root (`/`, `/welcome`) with the es/en/id copy of
  `docs/marketing/landing-copy.md` and the invitation form as a placeholder (decision 51 stays open).
- Decision 49: the Envoy Gateway descriptor collision issue text is drafted (7b21a48); filing it is the owner's action
  (open item kept).

Earlier rounds:
- WP44 / WP45 (decision 26): ADR-0032 everywhere. Core 2.7.0 carries `clear` on five update requests (tenant profile,
  member, age category, team, team player; `MergePatch` replaced by `PatchBody`, `CLEAR_CONFLICT` for value + clear)
  and game 2.2.0 on `UpdateMatchRequest` (`venue`); the web team, age-category and jersey edits and the demo mocks
  honour it; `UpdateRequestClearListContractTest` lists athlete, core and game as adopted.
- WP46 (decision 27): `ratelimit-redis` has an ACL (`default` off; only user `ratelimit`, `PING`/`INCRBY`/`EXPIRE` on
  the rate-limit keys, password from `.env` `RATELIMIT_REDIS_PASSWORD`) and every limited route a per-second burst cap
  next to its per-minute limit (10/s token + login form, 20/s `events:batch`), so a minute-boundary burst can no longer
  double the limit; `ratelimit-check.sh` incl. the `acl` mode passed on kind (ADR-0033 amendment, chart 0.4.0).
- WP48 (decision 29): injury edit dialog in the health screen (body part, severity, dates, description, expected and
  actual return; emptied fields named in `clear`), for ADMIN, staff and linked PARENT. The edit cannot reopen a
  recovered injury (status stays with the "Mark recovered" action, by contract).
- WP49 (decision 30): `apps/web` (not the generated packages) is formatted with default `dart format` (80 columns);
  `just web-format` / `just web-format-check`, the check runs in the CI flutter job before `flutter analyze`.
- WP50 (decision 31): the 31 `uses:` refs in `ci.yml`, `e2e.yml`, `images.yml` and `mutation.yml` are pinned to commit
  SHAs with the tag as a comment; Dependabot bumps SHA and comment together (`runbooks/release.md`, ASVS V15).
- WP47 (decision 28): the demo mocks share one roster per academy (core owns it; athlete and game read it, ids match),
  filter by role per the authz matrix (`lib/core/mock/mock_authz.dart`: 404 not visible, 403 visible but not allowed)
  and Club Norte has its own core, athlete and game data. Remaining limits under "Web app".
- WP51 (decision 33): the round procedure (interview, briefs, waves, models, merge protocol, traps, docs pass) is the
  skill `.claude/skills/wp-round` with a brief template; CLAUDE.md points to it; HANDOVER keeps state and environment
  facts only.
- WP43 / Dependabot #3 (decision 24): `json-schema-validator` stays on 2.0.8 (3.x cannot share a classpath with the
  strict validator's networknt 2.x); Dependabot ignores its semver-major updates; PR #3 closed on 2026-11-06 with that
  reason. Re-apply the recorded migration later (open item under "Infra, CI, e2e").
- WP38 (decision 16): audit rows with free text: academy ADMINs keep reading the super admin's `reason`, and platform
  actors are masked on the academy path ("Platform administrator", no subject / person / name); the super admin's view
  is unchanged (ADR-0029 amendment, core 2.6.0). Core `ApprovalPayload.empty()` (dead code found by WP37) deleted.
- WP39 (decision 17): update requests can clear a field: athlete's nine `Update*Request` bodies carry a `clear` list
  (absent or null = unchanged, `CLEAR_CONFLICT` for value + clear) and the web edit forms send it (ADR-0032, athlete 2.1.0).
- WP39 (decision 20): test types: a custom type's `code` can be changed (409 `TEST_TYPE_CODE_EXISTS`) and the type
  deleted unless results reference it (409 `TEST_TYPE_HAS_RESULTS`); web edit and delete with confirmation.
- WP40 (decision 18): gateway rate limits are global (Envoy Gateway's rate limit service + Redis `ratelimit-redis`,
  shared by every Envoy replica, fail open); `ratelimit-check.sh` passed on kind with 1 and 2 replicas and with Redis
  down (ADR-0033, chart 0.3.0; ADR-0031 decision 4 replaced).
- WP41 (decision 19): the academy time zone comes from `/me` (`authz.timezone` of the current membership); no tenant
  profile call, device zone as fallback.
- WP41 (decision 21): demo mock serves `/platform/*` and `/api/athlete/*` (every screen reachable; the demo user is a
  super admin unless `HOOPS_MOCK_SUPER_ADMIN=false`); the browser smoke walks training and the platform console.
- WP42 (decision 22): e2e mail checks on kind: `MailSink` detects MailHog v2 or Mailpit v1 and the checks are no longer
  skipped; the journey ran 21/21 on kind with the mail checks (and 25/25 incl. `MailSinkTest` on compose).
- WP42 (decision 22): `tilt ci` on the Gateway API chart with core-service: "All workloads are healthy" on a fresh kind
  cluster in 5 min 55 s; Tiltfile and `values-kind.yaml` needed no change.
- Dependabot (2026-11-06, 625a5f9): weekly grouped version updates for Maven (Quarkus on its own), pub and GitHub
  Actions; automated security fixes enabled in the repository settings. Repository description, topics and the
  AGPL-3.0 license (20f1921) set the same day.
- Podman VM clock drift (decision 23, 2026-11-06): `scripts/hooks/_common.sh` steps the VM clock to the host's when
  they differ by more than 30 s, before the isolation and role checks (`just isolation-check` / `just db-role-check`
  and the Claude hook); verified with a forced 120 s drift. The manual command stays in `docs/runbooks/kind.md`.
- `ci` red on 3b59360, trivy-fs KSV-0014 on WP36's new snapshot `umbrella-tls.yaml` (run 42112940234): the TLS
  snapshot added to the accepted KSV-0014 paths in `.trivyignore.yaml` on 2026-11-06 (same Keycloak finding, accepted
  until 2027-03-31; `trivy fs --scanners misconfig` from the repo root clean on every snapshot).
- WP37 (decision of 2026-11-05): mutation testing with PIT on demand (`just mutation [module]`, never in `verify`) and in
  `.github/workflows/mutation.yml` (manual + monthly; first manual run 42112955113 on 3b59360 green for all four modules). Scores after the killing tests: common-quarkus 99.1 %, core
  99.6 %, game 99.5 %, athlete 100 %; baselines 95 / 95 / 95 / 100; equivalent survivors listed in
  `docs/quality/mutation.md`. No production defect found.
- WP36 (decision 10): Helm chart 0.2.0 on Gateway API with Envoy Gateway v1.9.3 (Gateway API v1.6.1) instead of
  ingress-nginx: HTTPRoutes per prefix, deny routes, per-IP local rate limits, HSTS on HTTPS, kind NodePort on :8090
  (ADR-0031). The e2e journey is **green on kind** for the first time (21 tests, 159 s); `ratelimit-check.sh` passed.
  Remaining gateway items are listed under "Infra, CI, e2e".
- Production prefixes vs `NETWORK_ONLY_PREFIXES` in `web/sw.js` (re-check after WP36, 2026-11-06): the chart routes
  `/api/core`, `/platform`, `/api/game`, `/api/athlete`, `/auth` and the `/internal` deny route all fall under
  `/api/`, `/auth/`, `/platform/`, `/internal/`; re-check if a route prefix changes.
- Date-dependent week-calendar golden (found in WP26): "today" comes from `nowProvider` and is pinned in the golden
  (commit 7e13cec).
- WP30: `e2e/bin/services-up.sh` waits for `"status":"UP"`; the Tiltfile runs `scripts/sync-chart-files.sh` before
  `helm(...)`; `ubi9/openjdk-21-runtime:1.24` pinned by digest; guava pin kept (the BOM still resolves 33.6.0).
- WP28: a PLAYER sees their own line in the live box score; `PlayerStatus.REJECTED` has its own label in es/en/id.
- WP35 (decision 14): not-a-member-yet state, academy time zone in calendars/pickers (`timezone` package, zone from the
  tenant profile), usage trend chart, session edit + plan picker, editable measurements/results/test types/absences,
  availability badge in rosters and match setup.
- WP34 (decision 8): audit trail read API (`GET /api/core/audit-events` for ADMIN under RLS, `GET /platform/audit-events`
  for super_admin through a platform read policy), filters by date range and action, `AuditAction` enum kept equal to
  the contract and `docs/domain/audit-events.md` by a test, `member.invitation_accepted` recorded, Activity screens in
  the admin hub and the platform console (ADR-0029, core 2.5.0). No retention (v2 purge job).
- WP29: contracts without `allOf` composition (plain objects + `x-extends`), no muted validation anywhere, e2e validates
  requests and the match-event feed (ADR-0027; core 2.3.1, game 2.0.1, athlete 2.0.1).
- WP33 (decision 5, F-01): the match event feed applies the box-score visibility rule server-side (team-level events
  for every member, player events only for own or linked players, voids follow their event); parents and players
  take the score from the server box score (ADR-0030, game 2.1.0). Follow-up: the filter walks all events in memory
  for non-staff callers; move it into SQL if feeds grow large.
- WP32 (decision 4, F-23): unused temporary passwords expire after 3 days; swept in the background on issuance and
  first sign-in under a cluster lock, the Keycloak login disabled with an es/en/id message, re-issue re-enables
  (ADR-0028, core 2.4.0 `temporaryPasswordStatus`). Known: expiry happens at the first sweep after the 3 days.
- WP27 (decision 11): 370 of 630 norm rows cited (FitBack 2023 beep test 8–18, Catley & Tomkinson 2013 sit-and-reach
  9–17, Cossio-Bolaños 2026 sprint 8–17, Mascherini 2022 T-test and vertical jump 14–15); remaining gaps tracked above.
- WP31 (decision 7): a shared login's e-mail moved by the super admin reaches every academy that uses it, in the
  same transaction (ADR-0026); 409 `EMAIL_TAKEN` when another member of such an academy already uses the address.
- nginx `/platform/**` → core (WP2b handover) — fixed in commit 3418100.
- Keycloak `core-service` service account lacked realm-management `manage-users`/`view-users` — fixed in commit 85e3ca0.
- `Problem.code` alignment between contracts and common — done in WP2a.
- WP2c: AuthzContext enrichment — core `/internal/authz` and `/me` carry `timezone` and `playerTeamIds`; `ownPlayerId`
  is the own player id.
- WP2c: 503 `ServiceUnavailable` on every game/athlete operation; 502 `UpstreamIdentityProvider` on `createTenant` /
  `inviteMember`.
- WP2c: optimistic-lock → 409, `UnauthorizedException` → 401, `UpstreamUnavailableException` → 503 mappers in common.
- WP2c: `openapi-request-validator-restassured` 3.0.0 (relocated name) in the root pom and the three services.
- WP2c: RosterPort REST code moved to `com.hoopsacademy.common.client`; game/athlete keep thin adapters.
- WP2c: `TenantScope.runExclusive` for core's sweep and snapshot and athlete's materialisation.
- WP2c: `/internal/usage/{tenantId}` → 200 with zero counters for an unknown tenant in every service.
- WP2c: allOf / additionalProperties validator quirk, combinator side effects and colon paths documented in
  `libs/contracts/README.md`.
- WP2c: `hoops.tenancy.exempt-paths` replaces core's `MePathRewriteFilter`.
- WP2c: plan `:archive` / `:unarchive` and assignment progress in the contract and wired.
- WP2c: `nullableTenantTables()` RLS hook for shared global+tenant tables.
- WP2c: game contract — fixed `type` per variant, `EVENT_ID_REUSED`, `MATCH_NOT_STARTED` (reserved), `StatLine` foul
  counters, `BoxScore.opponentFouls` removed (ADR-0016).
- WP2c: nginx passes `events:batch` (and `%3A`) through unchanged.
- WP2c: athlete availability operation + `bandStatus` + nullable `ageAtMeasurement` in the contract.
- WP2c: core `PlayerStatus.REJECTED`, usage history endpoint, required reject note, counter keys documented.
- WP2c: Problem `instance` double slash in game 503 responses.
- WP10b: norms research — beep test 9–17 sourced (Zhang 2020), sit-and-reach anchored on FITNESSGRAM HFZ; remaining
  placeholders tracked above.
- WP14: super_admin with memberships reaches the Platform console from Profile.
- WP14: caching service worker `web/sw.js` for the offline cold start (ADR-0018; browser check tracked above).
- WP14b: "new version available, reload" prompt (SKIP_WAITING).
- WP14b: F-03 sign-out, F-08 `offline_access` dropped, F-09 no CDN, F-10 sqlite3.wasm sha256, F-19 network-only prefixes,
  F-20 release-build guards; security review statuses updated in WP20.
- WP17: onboarding crash window — `RepairOnboarding` + `OnboardingRepairJob` (ADR-0017).
- WP17: uploads > 2 MB → 413 Problem `REQUEST_TOO_LARGE` for every service.
- WP17: player login for ADMIN add + approval (core contract 2.1.0).
- WP17: members list hides persons of PENDING_APPROVAL / REJECTED players.
- WP17: measurement-per-day race → 409 `MEASUREMENT_EXISTS_FOR_DATE`.
- WP17: `quarkus-smallrye-health` in game and athlete; TCP probe overrides dropped.
- WP17: Keycloak `web` client 5173 URIs + web origin; CORS allow-list; `basic` scope on every client (tokens carry
  `sub`; sub-less JWTs → 401).
- WP17: rate limiting (nginx `limit_req`, ingress-nginx `limit-rpm`).
- WP17: chart symlinks replaced by copies + `scripts/sync-chart-files.sh` (drift check in the chart tests).
- WP17: mail in kind (mailpit as Service `mailhog`); `no-cache` for the app shell files; ingress forwards `events:batch`.
- WP18: kind deploy of core-service + `smoke.sh core game athlete` + superadmin `/api/core/me` through the ingress.
- WP18b: realm re-imported on compose; `HOOPS_EXPOSE_KC_ADMIN=true` for the e2e Admin API; **journey 20/20 green on
  compose** (three consecutive runs).
- apps/web after WP2c: Dart packages regenerated (core 2.1.0, game/athlete 2.0.0) and the app adapted.
- WP20: `CoreReachabilityCheck` moved to common-quarkus (core disables it with `hoops.core.reachability-check.enabled=false`).
- WP20: flaky job-lock tests (`NightlyEligibilityJobTest`, `UsageSnapshotJobTest`, `NightlyMaterialisationTest`) release
  the other replica's session lock explicitly instead of relying on connection close.
- WP20: runbooks, apps/web README, PLAN implementation notes, security review statuses reconciled; ADR-0018…0021.
- WP22: member e-mail changes are synced to Keycloak (username = e-mail, realm `registrationEmailAsUsername`) and
  `core.app_user`; academy admins get 409 `LOGIN_SHARED` for a login used in another academy (ADR-0023). The super admin
  manages each academy's administrators via `/platform/tenants/{id}/admins` (console screens: WP23).
- WP23: platform console lists, adds, edits and removes academy administrators.
- WP24/WP25: a server-generated temporary password replaces the setup and verification e-mails (ADR-0024); the console
  shows it once; re-issue for pending admins and members.
- CI workflows (`ci`, `e2e`, `images`) first ran on GitHub on 2026-11-02 and are green on `origin/main` since 5ab1f71
  (2026-11-02); last checked on 2026-11-06: `ci`, `e2e` and `images` green on bb68194 (WP39) and 33441be (WP41), `ci` and
  `e2e` on ba4e948 (WP42) and 625a5f9 (Dependabot); third round: `ci`, `e2e` and `images` green on 71e459a (WP50, the
  first run with SHA-pinned actions), a99c211 (WP44), fbb71ef (WP47) and b2ef8d5 (WP49, first run of the format
  check). Runner-only fixes
  landed on 2026-11-02 (`git log --grep ci`). Notes kept: the e2e workflow's throw-away `.env` must set
  `HOOPS_EXPOSE_KC_ADMIN=true`; dependency-check needs `secrets.NVD_API_KEY`.
- NVD key activation: `NVD_API_KEY` is valid since 2026-11-02 (commit 929d1df); dependency-check green with the cached
  NVD data (run 41447129375, 2 min).
- Decision 9 (2026-11-05): **make the ghcr.io packages public (or configure a pull secret)** — the four packages
  (core-service, game-service, athlete-service, web) are public; the product owner checked them in GitHub and an
  anonymous registry token gets 200 on `/v2/davidbejar/hoops-academy/<name>/tags/list` (verified 2026-11-05).
- Decision 2 (2026-11-05): **F-11** invite of an existing Keycloak account (links without consent, reveals the account)
  — accepted by design, ADR-0025.
- Decision 3 (2026-11-05): **pre-account hijacking without e-mail verification** (WP24, ADR-0024, security review F-22)
  — accepted by design, ADR-0025.
- Decision 6 (2026-11-05): **withdrawn / suspended academy logins** stay enabled (they may belong to other academies);
  the up-to-30 s membership cache in game/athlete is accepted; no cache invalidation call — ADR-0025.
