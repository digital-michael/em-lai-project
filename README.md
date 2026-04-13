# EM LAI Project

Engineering Manager — AI Agents quarterly implementation project.

## Quick links

| | |
|---|---|
| **Quarterly Roadmap** | [Quarterly Intuitive Roadmap](https://github.com/users/digital-michael/projects/4/views/1?filterQuery=label%3Atype%3Aepic) |
| **Milestones** | [github.com/digital-michael/em-lai-project/milestones](https://github.com/digital-michael/em-lai-project/milestones) |
| **Issues** | [github.com/digital-michael/em-lai-project/issues](https://github.com/digital-michael/em-lai-project/issues) |
| **Implementation Plan** | [docs/implementation-plan.md](docs/implementation-plan.md) |
| **Assignment Brief** | [docs/wip/assignment-agent.md](docs/wip/assignment-agent.md) |

## Project structure

```
docs/
  implementation-plan.md    Quarterly plan — epics, stories, sprints, KPIs
  wip/
    assignment.md           Assignment details and scope
    assignment-agent.md     Active work instructions for the AI agent
    todo.md                 Open work items
  library/
    company/                Company-level policies and standards
    technology/             Technology-specific best practices
    team/                   Team process and workflow guides
    project/                Project-specific lessons learned
  history/
    changelog.md            Commit-by-commit change history
scripts/
  mcp.json                  Index of all local automation scripts (read before writing new tooling)
  _env.py                   Shared env loader — reads .env for credentials
  _gh_setup.py              Bootstrap labels, milestones, and story issues (run order 1)
  _gh_project.py            Create Projects v2, Sprint and Size fields, add issues (run order 2)
  _fix_iteration.py         Create/fix Sprint iteration field and assign issues (run order 3)
  _gh_epics.py              Create epic issues and link stories as sub-issues (run order 4)
  _gh_epic_dates.py         Compute epic schedules and set Planned Start/End (run order 5)
```

## Setup

```bash
cp .env.example .env
# edit .env — fill in GH_OWNER, GH_REPO, GH_REPO_FULL, GH_PROJECT_ID, GH_PROJECT_NUMBER

# Ensure gh CLI is authenticated with project scope
gh auth refresh -s project

# Run scripts in order (each is idempotent)
cd scripts
python3 _gh_setup.py
python3 _gh_project.py
python3 _gh_epics.py
python3 _gh_epic_dates.py
```

## Quarter at a glance

| | |
|---|---|
| **Team** | 5 engineers |
| **Quarter start** | 2026-04-26 |
| **Quarter end** | 2026-07-18 |
| **Sprints** | 6 × 2 weeks |
| **Milestones** | M1 May 9 · M2 Jun 6 · M3 Jul 4 · M4 Jul 18 |
| **Epics** | 8 (E1–E8) |
| **Stories** | 39 |
| **Capacity** | 270h net / sprint · 1,620h / quarter |

## For AI agents

See [README-agent.md](README-agent.md) — the LLM agent entry point covering file map, precedence rules, and recommended reading sequence. Read [scripts/mcp.json](scripts/mcp.json) before writing any new tooling.
