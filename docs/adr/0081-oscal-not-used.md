# ADR-0081: OSCAL is not used: the security documents have no machine reader

- Status: Accepted
- Date: 2026-11-30
- Related: the owner's decision of 2026-11-30 (ad-hoc session, no work package), ADR-0077 (threat modelling methods),
  [`asvs-checklist.md`](../security/asvs-checklist.md), [`threat-model.md`](../security/threat-model.md),
  [`privacy-threat-model.md`](../security/privacy-threat-model.md),
  [`agentic-threat-model.md`](../security/agentic-threat-model.md), [`review-2026-11.md`](../security/review-2026-11.md)

## Context
The owner asked whether the project should use OSCAL (NIST's Open Security Controls Assessment Language). OSCAL is a
set of machine-readable formats (JSON, XML, YAML) for control catalogs, profiles, component definitions, system
security plans, assessment plans and results, and plans of action and milestones. Its purpose is to hand control data
to another party's tools: an assessor, a governance platform, an authorisation process.

What the project has that OSCAL could carry:
- `docs/security/asvs-checklist.md`: ASVS 5.0 Level 2 controls with a status and evidence per row (143 lines).
- The findings of the review and the three threat models (`F-`, `P-`, `TM-`, `AG-`), as a plan of action.

What it could not carry: the threat models themselves. OSCAL is not a threat-modelling format; the STRIDE, LINDDUN and
MAESTRO tables of ADR-0077 would stay Markdown.

Checked on 2026-11-30:
- `docs/roadmap.md`, `docs/wp/FOLLOW-UPS.md` and `docs/HANDOVER.md` plan no external assessment, certification or
  second control framework. The only mention is the checklist's own note to verify requirement ids "before an external
  assessment".
- OWASP publishes ASVS 5.0 as PDF, Word and CSV. A web search found no OSCAL catalog for it, so the project would have
  to write and maintain the catalog before recording one status.
- Nothing in the repository is OSCAL today.

## Decision
1. **OSCAL is not used.** The ASVS checklist, the security review and the three threat models stay Markdown in
   `docs/security`, read by the owner and the agents and published with the documentation site (ADR-0057).
2. **Revisit** when there is a reader for machine-readable control data: a real external assessment, or a second
   control framework that must be mapped to the same controls.
3. **If it is taken up later, one source.** The OSCAL file is the source and the Markdown table is generated from it,
   with a schema check in `just test` and tooling that needs no Node. Not an OSCAL file kept by hand beside the
   Markdown.

## Consequences
- No new files, tools or gates.
- The checklist keeps its hand-kept evidence column; its accuracy is checked as before, by the round's docs pass.

## Alternatives considered
- **OSCAL beside the Markdown checklist**: two copies of the same statuses. ADR-0077 rejected Trike for the same
  reason: a second matrix only drifts from the one in use.
- **The small slice now, for learning** (the checklist only, OSCAL as the source, Markdown generated): possible, and
  the shape in Decision 3; the owner passed, because nobody would read the output.
- **OSCAL for the threat models**: not what the format models.
