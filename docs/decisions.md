# Decisions

Architecture and project decisions with impact. Use to understand why a direction was chosen and what constraints it created.

---

## D-001 — Use GitHub Projects v2 as the quarterly roadmap surface

**Date:** 2026-04-12
**Status:** Accepted

**Decision:** Use GitHub Projects v2 (user-scoped, linked to repo) as the single project tracking surface. Epic and story issues live in the repo; the project board provides views (table, roadmap, board).

**Rationale:** Native GitHub integration — no separate tool, milestones and labels sync automatically, sub-issue hierarchy is supported, and the roadmap view handles the Planned Start/End date bars.

**Constraints:**
- View layout (roadmap, filter, grouping, date field binding) cannot be configured via API — requires GitHub UI setup
- Project is user-scoped at creation; must be explicitly linked to repo via `linkProjectV2ToRepository`

---

## D-002 — Represent Epics as parent issues with sub-issue linking

**Date:** 2026-04-13
**Status:** Accepted

**Decision:** Epics are GitHub issues with `[E1]–[E8]` title prefix and `type:epic` label. Story issues are linked as sub-issues using the REST sub-issues API.

**Rationale:** GitHub has no native Epic type. Parent issue + sub-issue is the closest native hierarchy. The `Sub-issues progress` field on project items shows completion rollup automatically.

**Constraints:**
- Sub-issue linking requires the issue database ID (`iss["id"]`), not the issue number
- `type:epic` label must be created before epic issue creation

---

## D-003 — Credentials in .env; scripts load via _env.py

**Date:** 2026-04-13
**Status:** Accepted

**Decision:** All project-specific credentials (`GH_OWNER`, `GH_REPO`, `GH_REPO_FULL`, `GH_PROJECT_ID`, `GH_PROJECT_NUMBER`) are stored in `.env`. Scripts import from `scripts/_env.py`, which loads `.env` using stdlib only.

**Rationale:** Prevents credentials from being committed. Keeps scripts portable — changing `.env` is sufficient to retarget to a different project/owner.

**Constraints:**
- `.env` must exist before any script is run; `.env.example` serves as the template
- Scripts must be run from the repo root or `scripts/` directory for the path resolution in `_env.py` to work

---

## D-004 — Planned Start reflects real build start, not first scoping story

**Date:** 2026-04-13
**Status:** Accepted

**Decision:** Epic `Planned Start` is set to the sprint where substantive build work begins, not the sprint of the first scoping/definition story.

**Rationale:** All epics had at least one Sprint 1 scoping story, causing all Planned Start dates to be Apr 26 and all roadmap bars to appear the same width. E3–E7 real build starts Sprint 2 (May 10) after the M1 gate (E1+E2 close). Setting Apr 26 misrepresented the dependency flow visually.

**Constraints:**
- E1, E2, E8 legitimately start Apr 26 (substantive work is Sprint 1)
- E3–E7 Planned Start = May 10; single Sprint 1 scoping story is not sufficient to anchor the epic start

---

## D-005 — PMI + Agile delivery model for the quarter

**Date:** 2026-04-12
**Status:** Accepted

**Decision:** Use a PMI-informed Agile approach: PMI process groups (Initiating → Planning → Executing → Monitoring → Closing) mapped to rolling-wave sprint delivery with formal milestone gates.

**Rationale:** Assignment requirement. Also appropriate for a new team delivering a first-generation AI platform — structured gates reduce risk of over-committing before prototyping is complete.

**Constraints:**
- M1 (end Sprint 1) is a hard gate: E1 and E2 must close before E3/E4 full build commitment
- Tech debt and defect work are planned every sprint (not deferred)
- AI support is used for backlog creation and refinement but all approvals remain human-gated
