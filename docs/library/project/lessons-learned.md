# Lessons Learned — em-lai-project

Project discoveries, defects, solutions, and workarounds. Consult this before changing behavior to avoid repeating known issues.

---

## GitHub Projects v2 — API

### L1 — Projects are user-scoped by default
- `createProjectV2` creates at `github.com/users/<owner>/projects/<n>` — NOT under the repo
- **Fix:** Always follow with `linkProjectV2ToRepository(input:{projectId, repositoryId})` immediately after creation
- Repo node ID: query `repository(owner, name){id}` first

### L2 — View layout mutations don't exist in GQL API
- `createProjectV2View` and `updateProjectV2View` do not exist on the Mutation type
- Roadmap layout, filter, grouping, and date field binding must be set **in the GitHub UI only**
- Workaround: document the exact UI steps (Settings → Date fields → Planned Start / Planned End)

### L3 — Iteration field creation: correct GQL input shape
- `startDay` is NOT a valid field on `ProjectV2IterationFieldConfigurationInput` — causes GQL error
- `startDate: Date!` IS required on the outer `iterationConfiguration`
- Each iteration in the `iterations` list also needs its own `startDate` and `duration`
- Return field is `projectV2Field`, NOT `field`
- Working shape:
  ```graphql
  createProjectV2Field(input:{
    projectId: "..."
    dataType: ITERATION
    name: "Sprint"
    iterationConfiguration: {
      startDate: "2026-04-26"
      duration: 14
      iterations: [{startDate:"2026-04-26", duration:14, title:"Sprint 1"}, ...]
    }
  }) { projectV2Field { ... on ProjectV2IterationField { id name configuration { iterations { id title startDate } } } } }
  ```

### L4 — Sub-issue API requires database ID, not issue number
- `POST /repos/{owner}/{repo}/issues/{parent}/sub_issues` body field: `sub_issue_id`
- `sub_issue_id` must be the large integer **database ID** (`iss["id"]`) from the REST API response, NOT the issue number (`iss["number"]`)
- Always fetch both when building story maps: `result[story_id] = (iss["number"], iss["id"])`

### L5 — Issue creation with milestone: use REST API with integer ID
- `gh issue create --milestone` accepts the milestone **title string**, not the number
- For scripted bulk creation, use `gh api repos/.../issues -X POST --input -` with JSON body `{"milestone": <integer_number>}`
- Milestone numbers come from `GET /repos/{owner}/{repo}/milestones`

### L6 — GQL heredocs stall in terminal for complex payloads
- Complex multi-line JSON in bash heredocs causes terminal hangs
- **Fix:** Always use Python `subprocess.run(["gh","api","graphql","--input","-"], input=json.dumps(payload))` for any non-trivial GQL

### L7 — Multiple project deletions can be batched in one GQL mutation
- Use aliases: `mutation { a: deleteProjectV2(input:{projectId:"..."}) {...} b: deleteProjectV2(...) {...} }`

### L8 — Milestone field in Projects v2 is read-only
- The `Milestone` field auto-populates from the repo issue milestone — cannot be set via `updateProjectV2ItemFieldValue`
- Issues need milestone assigned at the issue level (REST API), not the project item level

---

## Epic / Roadmap Design

### L9 — Epic Planned Start ≠ first story sprint when it's a scoping story
- All epics had a Sprint 1 scoping story → all got Apr 26 as Planned Start → roadmap bars looked equal length
- **Rule:** If the only Sprint 1 work is a scoping/definition story (≤S size), set Planned Start to the sprint where real build work begins
- E3–E7 corrected from Apr 26 → May 10 (Sprint 2, after M1 gate)

### L10 — Stories inherit parent epic dates in roadmap view
- When story items have no Planned Start/End, the roadmap view shows parent epic's date range on the story rows
- This looks like all stories are the same duration as the epic
- **Fix:** Filter the roadmap view to `label:type:epic` to show only epic bars, or set individual story dates

### L11 — Epic issues are not a native GitHub type
- GitHub has no built-in "Epic" issue type
- Pattern used: create parent issues with `[E1]` title prefix + `type:epic` label, link stories as sub-issues
- `type:epic` label must be created first; it doesn't exist by default

---

## Scripting Conventions

### L12 — Check field return type name before using in mutation response
- GitHub GQL mutations return different wrapper types for different field types
- Always query fields before mutating to confirm node type (`ProjectV2Field` vs `ProjectV2SingleSelectField` vs `ProjectV2IterationField`)

### L13 — Project `gh auth` scope requirement
- Project GQL mutations require `project` OAuth scope
- Command: `gh auth refresh -s project`
- User must complete device flow in browser if token was previously issued without this scope

### L14 — Credentials must never be hardcoded in scripts
- Use `scripts/_env.py` to load from `.env`; `.env` is gitignored
- `.env.example` provides the key template and is safe to commit
