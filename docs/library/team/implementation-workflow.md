# Implementation Workflow

Mandatory workflow for all implementation work in this repository. The LLM Agent must read and follow this file at the start of every session.

---

## Definitions

| Term | Meaning |
|---|---|
| **Step** | A small, atomic unit of work — typically a single feature, fix, or change within a Phase. |
| **Phase** | A larger unit of work composed of multiple Steps, aligned to an epic or sprint milestone. |

---

## Requirements

Before any implementation work begins, read and adhere to all applicable files in `./docs/library/`:

- `./docs/library/company/` — company-level policies and standards
- `./docs/library/technology/` — technology-specific best practices
- `./docs/library/team/` — team process and workflow guides
- `./docs/decisions.md` — architectural decisions and constraints
- `./docs/library/project/lessons-learned.md` — known issues and workarounds

Read at least once per session. Re-read any section relevant to the current work before executing.

---

## Restrictions

- `git push` is a developer/engineer-only operation. The LLM Agent must never execute `git push` unless the developer grants explicit, temporary permission in the current session.
- Permission to `git push` is not implied by any other instruction, workflow step, or phase closure task. It must be stated directly by the developer.
- If permission is granted, it applies to that single push operation only and does not carry forward to subsequent work.

---

## Implementation Workflow (All Work)

Execute the following for every Step and Phase:

1. Read and understand the scope of the current Phase or Step within this repository and the work already executed.
2. Execute instructions one step at a time — do not batch multiple steps without confirming each.
3. Before creating any new file: confirm it does not already exist and understand the expected structure at that path.
4. Verify every new or modified file is syntactically and logically correct before proceeding.
5. Write unit tests for all new code.
6. Write unit tests for any defects found in prior code.
7. Confirm successful compilation of source and test code, if applicable.
8. Run all tests and resolve failing tests by fixing source code — do not modify tests to force passage.
9. Verify that source code and tests align with the practices in `./docs/library/`.

---

## Step Closure

After completing a Step (atomic unit of work):

1. Run unit and integration tests for this Step's changes.
2. Run auto source code formatters.
3. Request developer review of changed files; refine as requested.
4. Update `./docs/decisions.md` if a decision was made or changed.
5. Update `./docs/library/project/lessons-learned.md` if a new discovery or workaround was found.
6. Perform a terse, focused `git commit`.
7. Update `./docs/features.md` if a new feature or capability was added.

---

## Phase Closure

After completing a Phase (milestone-level unit of work):

1. Run auto source code formatters across all changed files.
2. Run linters across all changed files.
3. Run a source code security scan.
4. Run a dependency (BOM) security check — verify all libraries are current and free of known vulnerabilities.
5. Run the full suite of unit and integration tests for the entire project.
6. Request developer review of all changed files; refine as requested.
7. Update `./docs/decisions.md` for any decisions made or changed during the Phase.
8. Update `./docs/library/project/lessons-learned.md` with all discoveries from the Phase.
9. Update `./docs/history/changelog.md` with a commit-level summary.
10. Update `./docs/features.md` for all features delivered.
11. Prepare context and loop back to the start of the next Phase or Step.

---

## Failure Handling

- If any workflow step fails, stop and diagnose before proceeding.
- Do not skip verification steps to progress faster.
- If a test cannot be made to pass, document the blocker in `./docs/library/project/lessons-learned.md` and escalate to the developer.
- Do not commit code with failing tests.