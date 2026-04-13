# Repository Regulation and File Map

This document tells an LLM agent where to look first, what each file is for, and how to apply rules when files overlap. The rule is: **start broad, then let more specific files override earlier guidance**.

## Priority order

1. `./README-agent.md`
2. `./docs/library/company/`
3. `./docs/library/technology/`
4. `./docs/library/team/`

Within that structure, more specific documents override more general ones. In practice, team guidance can override technology guidance, which can override company guidance, which can override the root agent README when needed.

## File map

| Location | Purpose | Notes for the agent |
|---|---|---|
| `./README-agent.md` | Root operating guide for this repository. | Read first. Treat as the default source of truth unless overridden later. |
| `./docs/library/company/` | Company-level policies, standards, and constraints. | Use for organization-wide rules that apply across projects and teams. |
| `./docs/library/technology/` | Technology-specific standards and conventions. | Use when rules depend on a tool, framework, language, or platform. |
| `./docs/library/team/` | Team-specific process, workflows, and execution rules. | Use for implementation workflow, handoffs, and team operating procedures. |
| `./docs/library/team/implementation-workflow.md` | Required workflow for implementing work in this project. | Follow this when planning, executing, reviewing, and closing work. |
| `./docs/library/project/lessons-learned.md` | Project discoveries, defects, solutions, and workarounds. | Consult this before changing behavior to avoid repeating known issues. |
| `./docs/history/changelog.md` | Commit-by-commit change history. | Updated on every git commit; use for recent changes and traceability. |
| `./docs/decisions.md` | Architecture and project decisions with impact. | Use to understand why a direction was chosen and what constraints it created. |
| `./docs/features.md` | Feature history with datetime and commit references. | Use to identify what exists, when it was added, and related commits. |
| `./docs/wip/assignment-agent.md` | Active work instructions for the assignment agent. | Follow for in-progress operational guidance while work is underway. |
| `./docs/wip/assignment.md` | Current assignment details and scope. | Use to understand the active task, boundaries, and expected outcome. |
| `./scripts/mcp.json` | Machine-readable index of all local Python tooling scripts. | **Read at session start.** Describes each script's purpose, inputs, outputs, idempotency, dependencies, and recommended run order. Use before writing new tooling to avoid duplication. |

## How to apply precedence

- Start with `README-agent.md` for global behavior.
- Apply company rules next.
- Apply technology rules on top of company rules.
- Apply team rules last when they are more specific.
- If two documents conflict, the more specific document wins.
- If a WIP file conflicts with a stable policy file, treat the stable policy as the default unless the WIP file is clearly the current working instruction for the active assignment.

## Recommended reading sequence

1. `./README-agent.md`
2. `./scripts/mcp.json` — learn what local tooling already exists before writing new scripts
3. Relevant files under `./docs/library/company/`
4. Relevant files under `./docs/library/technology/`
5. Relevant files under `./docs/library/team/`
6. `./docs/library/team/implementation-workflow.md`
7. `./docs/decisions.md`
8. `./docs/features.md`
9. `./docs/history/changelog.md`
10. `./docs/library/project/lessons-learned.md`
11. `./docs/wip/assignment.md`
12. `./docs/wip/assignment-agent.md`

## Agent behavior rules

- Treat documentation as executable guidance for behavior, not background reading.
- Prefer the most specific applicable rule.
- Preserve traceability by checking changelog, decisions, and features before making changes.
- Check lessons learned before reintroducing or modifying risky patterns.
- Use WIP files only for the current task context.
- Do not invent rules when the documentation is silent; escalate to the nearest applicable standard.

## Operating intent

This repository is governed by layered documentation. The agent should first understand general policy, then narrow into company, technology, and team requirements, and finally consult project history and WIP instructions to execute the current assignment correctly.

If you want, I can turn this into a shorter `README-agent.md`-style version or a more formal policy document.
