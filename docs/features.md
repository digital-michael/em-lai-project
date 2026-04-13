# Feature History

Feature history with datetime and commit references. Use to identify what exists, when it was added, and related commits.

---

## F-007 — Credentials extracted to .env; scripts credential-free
**Added:** 2026-04-13 | **Commit:** `1016b5a`
- `scripts/_env.py` stdlib loader reads `.env` from repo root; exports `OWNER`, `REPO`, `REPO_FULL`, `PROJECT_ID`, `PROJECT_NUMBER`
- All 5 automation scripts updated to import from `_env` — zero hardcoded credentials in source
- `.env.example` added as safe-to-commit template; `.gitignore` excludes `.env` and `__pycache__`

## F-006 — GitHub project repo linkage and sprint/date field population
**Added:** 2026-04-13 | **Commit:** `1016b5a`
- Project linked to repo via `linkProjectV2ToRepository` (was user-scoped only)
- Sprint iteration field created with 6 named sprints (Apr 26 – Jul 18)
- 39/39 story issues assigned to sprint iterations
- `Planned Start` and `Planned End` date fields created; set on all 8 epic items
- E3–E7 Planned Start corrected to May 10 (real build start, post-M1 gate)
- Stale projects #3 and #5 deleted; only #4 "Quarterly Intuitive Roadmap" remains

## F-005 — Epic issues with sub-issue hierarchy
**Added:** 2026-04-13 | **Commit:** `1016b5a`
- 8 Epic issues (#40–#47) created with `[E1]`–`[E8]` title prefix and `type:epic` label
- All 39 story issues linked as GitHub sub-issues under their parent epic
- All 8 epics added to the GitHub Project

## F-004 — GitHub project automation scripts
**Added:** 2026-04-13 | **Commit:** `1016b5a`
- `scripts/mcp.json` — machine-readable tooling index (name, purpose, inputs, outputs, run order)
- `scripts/_gh_setup.py` — labels, milestones, story issues (idempotent, run order 1)
- `scripts/_gh_project.py` — Projects v2, Sprint + Size fields, issue population (run order 2)
- `scripts/_fix_iteration.py` — Sprint iteration field fix and sprint assignment (run order 3)
- `scripts/_gh_epics.py` — epic issues and sub-issue linking (run order 4)
- `scripts/_gh_epic_dates.py` — epic schedule computation and Planned Start/End (run order 5)

## F-003 — GitHub repo population (labels, milestones, issues, project)
**Added:** 2026-04-12–13 | **Commits:** `f0aa91a`, `1016b5a`
- 18 labels created: `epic:E1`–`epic:E8`, `size:XS`–`size:XL`, delivery types, operational
- 4 milestones: M1 May 9, M2 Jun 6, M3 Jul 4, M4 Jul 18
- 39 story issues (#1–#39) with labels, milestone assignments, and structured bodies
- GitHub Project "Quarterly Intuitive Roadmap" (#4) linked to repo

## F-002 — Quarterly implementation plan
**Added:** 2026-04-12 | **Commit:** `f0aa91a`
- `docs/implementation-plan.md` — 8 epics, 39 stories, 6 sprints, 4 milestones, KPI model, capacity table
- `docs/wip/assignment-agent.md` — AI agent operating brief refined from assignment
- `docs/wip/assignment.md` — assignment scope and boundaries
- `docs/wip/technologies.md` — technology stack (Python 3.14.4, FastAPI, K8s v1.35, LLM, RAG, Temporal)

## F-001 — Repository structure and library
**Added:** 2026-04-12 | **Commit:** `606f1c6`
- `README-agent.md` — LLM agent entry point: file map, precedence rules, reading sequence
- `docs/library/company/` — Engineering Best Practices, PMI standards
- `docs/library/technology/` — K8s v1.35, Python v3.14.4, Python Security best practices
- `docs/library/team/` — Python Isolated Environment Policy, Testing Best Practices
- `docs/history/changelog.md`, `docs/features.md`, `docs/library/project/lessons-learned.md` — scaffolded
