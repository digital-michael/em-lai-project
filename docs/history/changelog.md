# Changelog

Commit-by-commit change history. Updated on every git commit. Use for recent changes and traceability.

---

## 2026-04-13 — `1016b5a` — chore: add GH automation scripts, env config, and project docs

**Author:** Digital-Michael
**Files changed:** 13 (+2,129 / -12)

### Added
- `scripts/_gh_setup.py` — idempotent bootstrap: 18 labels, 4 milestones, 39 story issues
- `scripts/_gh_project.py` — GitHub Projects v2 creation, Sprint + Size fields, issue population
- `scripts/_gh_epics.py` — 8 epic issues created and 39 story issues linked as sub-issues
- `scripts/_gh_epic_dates.py` — epic schedule computation (team of 5), Planned Start/End fields
- `scripts/_fix_iteration.py` — targeted fix for Sprint iteration field creation and sprint assignment
- `scripts/_env.py` — stdlib env loader; reads `.env` from repo root; no credentials in source
- `scripts/mcp.json` — machine-readable tooling index for agent session discovery
- `.env.example` — credential key template; safe to commit
- `.gitignore` — excludes `.env` and `__pycache__`
- `docs/wip/todo.md` — open work items (script reusability, mcp tooling)

### Modified
- `README.md` — rewritten: quick links, project structure, setup guide, quarter-at-a-glance table
- `README-agent.md` — added `scripts/mcp.json` to file map and reading sequence (position 2)

### Removed
- `READMD.md` — typo-named duplicate of README.md

---

## 2026-04-12 — `f0aa91a` — second pass: AI transcripts and wip assignment docs

**Author:** Digital-Michael
**Files changed:** 11 (+3,600)

### Added
- `docs/implementation-plan.md` — full quarterly plan: 8 epics, 39 stories, 6 sprints, 4 milestones, KPIs, capacity model
- `docs/library/technology/Python Security Best Practices.md`
- `docs/wip/assignment-agent.md` — refined assignment brief and AI agent operating instructions
- `docs/wip/assignment.md` — assignment scope and boundaries
- `docs/wip/technologies.md` — technology stack (Python 3.14.4, FastAPI, K8s, LLM, RAG, etc.)
- `docs/wip/AI Transcripts/` — 6 reference transcripts from ChatGPT and Perplexity sessions used to shape the plan

---

## 2026-04-12 — `606f1c6` — initial structural checkin

**Author:** Digital-Michael
**Files changed:** 14 (+795)

### Added
- `README-agent.md` — LLM agent entry point: file map, precedence rules, reading sequence
- `README.md` — initial stub
- `docs/history/changelog.md` — created (empty)
- `docs/features.md` — created (empty)
- `docs/library/project/lessons-learned.md` — created (empty)
- `docs/library/company/Engineering Best Practices.md`
- `docs/library/company/PMI.md`
- `docs/library/team/Python Isolated Environment Policy for an LLM Agent.md`
- `docs/library/team/Testing Best Practices.md`
- `docs/library/technology/Best practices for kubernetes v1.35.md`
- `docs/library/technology/best practices for Python v3.14.4.md`
- `docs/wip/assignment-agent.md` — created (empty)
- `docs/wip/assignment.md` — created (empty)
