# WIP Todo

## Open

- [ ] Convert GitHub `gh` Python scripts from project-specific to reusable scripts
  - `scripts/_gh_setup.py` — label/milestone/issue bootstrap
  - `scripts/_gh_project.py` — Projects v2 creation and field setup
  - `scripts/_fix_iteration.py` — Sprint iteration field creation and assignment
  - `scripts/_gh_epics.py` — Epic issue creation and sub-issue linking
  - `scripts/_gh_epic_dates.py` — Epic date computation and Planned Start/End assignment
  - Goal: parameterise owner, repo, project name, sprint config, story/size maps so scripts work for any project without code changes

- [ ] Add `./scripts/mcp.json` — machine-readable description of all local Python tooling scripts (name, purpose, inputs, outputs, idempotency, dependencies, run order)

- [ ] Add requirement in `README-agent.md` to read `./scripts/mcp.json` at session start to learn about available local tooling
