#!/usr/bin/env python3
"""
Creates the "Quarterly Intuitive" GitHub Projects v2 project,
configures a Sprint iteration field and a Size single-select field,
then adds all 39 issues with their sprint and size values.

Run AFTER _gh_setup.py and after: gh auth refresh -s project
"""

import subprocess, json, sys
from _env import OWNER, REPO_FULL as REPO

PROJECT = "Quarterly Intuitive"

# Sprint start: 2026-04-26 (two weeks from 2026-04-12)
SPRINT_STARTS = [
    "2026-04-26",  # S1
    "2026-05-10",  # S2
    "2026-05-24",  # S3
    "2026-06-07",  # S4
    "2026-06-21",  # S5
    "2026-07-05",  # S6
]

# Map story-id → sprint number (1-based)
SPRINT_MAP = {
    # Sprint 1 (M1 work)
    "E1-S1":1,"E1-S2":1,"E1-S3":1,"E1-S4":1,
    "E2-S1":1,"E2-S2":1,"E2-S3":1,"E2-S4":1,
    "E3-S1":1,"E4-S1":1,
    "E5-S1":1,"E6-S1":1,"E7-S1":1,"E8-S1":1,"E8-S2":1,
    # Sprint 2
    "E3-S2":2,"E4-S2":2,"E4-S3":2,"E4-S4":2,
    "E5-S2":2,"E5-S3":2,"E6-S2":2,"E6-S3":2,
    "E7-S2":2,"E7-S3":2,"E8-S3":2,"E8-S4":2,
    # Sprint 3 (M2 demo end)
    "E3-S3":3,"E3-S4":3,
    # Sprint 4
    "E3-S5":4,"E4-S5":4,"E5-S4":4,"E6-S4":4,
    # Sprint 5 (M3 demo end)
    "E3-S6":5,"E5-S5":5,"E6-S5":5,"E6-S6":5,"E7-S4":5,  # E7-S4 targets M4 but executes sprint 5
    # Sprint 6 (M4)
    "E7-S4":6,"E8-S5":6,
}

# Human size per story-id
SIZE_MAP = {
    "E1-S1":"M","E1-S2":"L","E1-S3":"S","E1-S4":"M",
    "E2-S1":"M","E2-S2":"L","E2-S3":"M","E2-S4":"M",
    "E3-S1":"M","E3-S2":"L","E3-S3":"M","E3-S4":"L","E3-S5":"M","E3-S6":"M",
    "E4-S1":"M","E4-S2":"L","E4-S3":"L","E4-S4":"M","E4-S5":"M",
    "E5-S1":"S","E5-S2":"M","E5-S3":"M","E5-S4":"M","E5-S5":"M",
    "E6-S1":"M","E6-S2":"M","E6-S3":"M","E6-S4":"M","E6-S5":"M","E6-S6":"S",
    "E7-S1":"S","E7-S2":"M","E7-S3":"S","E7-S4":"M",
    "E8-S1":"S","E8-S2":"S","E8-S3":"M","E8-S4":"S","E8-S5":"M",
}

# ── helpers ───────────────────────────────────────────────────────────────────

def gql(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    cmd = ["gh", "api", "graphql", "--input", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True,
                       input=json.dumps(payload))
    if r.returncode != 0:
        print(f"  GQL ERR: {r.stderr.strip()[:200]}", file=sys.stderr)
        return None
    data = json.loads(r.stdout)
    if "errors" in data:
        print(f"  GQL ERR: {json.dumps(data['errors'])[:200]}", file=sys.stderr)
        return None
    return data.get("data")


def ok(msg):  print(f"  ✓ {msg}")
def skip(msg): print(f"  · {msg}")
def fail(msg): print(f"  ✗ {msg}", file=sys.stderr)


# ── owner id ──────────────────────────────────────────────────────────────────

def get_owner_id():
    data = gql('{ user(login: "%s") { id } }' % OWNER)
    return data["user"]["id"] if data else None


# ── project ───────────────────────────────────────────────────────────────────

def find_or_create_project(owner_id):
    print("\n── Project ─────────────────────────────────────────────────────")
    # Check existing
    data = gql("""
    query($login:String!) {
      user(login:$login) {
        projectsV2(first:20) {
          nodes { id title }
        }
      }
    }
    """, {"login": OWNER})
    if data:
        for p in data["user"]["projectsV2"]["nodes"]:
            if p["title"] == PROJECT:
                skip(f"project exists: {p['title']}  id={p['id']}")
                return p["id"]

    data = gql("""
    mutation($ownerId:ID!, $title:String!) {
      createProjectV2(input:{ownerId:$ownerId, title:$title}) {
        projectV2 { id title url }
      }
    }
    """, {"ownerId": owner_id, "title": PROJECT})
    if data:
        p = data["createProjectV2"]["projectV2"]
        ok(f"created project: {p['title']}  {p['url']}")
        return p["id"]
    return None


# ── fields ────────────────────────────────────────────────────────────────────

def get_fields(project_id):
    data = gql("""
    query($pid:ID!) {
      node(id:$pid) {
        ... on ProjectV2 {
          fields(first:30) {
            nodes {
              ... on ProjectV2Field { id name dataType }
              ... on ProjectV2SingleSelectField { id name options { id name } }
              ... on ProjectV2IterationField { id name configuration { iterations { id title startDate duration } } }
            }
          }
        }
      }
    }
    """, {"pid": project_id})
    if not data:
        return {}
    fields = {}
    for f in data["node"]["fields"]["nodes"]:
        fields[f.get("name")] = f
    return fields


def create_iteration_field(project_id):
    # GitHub creates a default iteration field when you create the project.
    # We update its iterations by adding 6 sprints via the updateProjectV2IterationField mutation.
    fields = get_fields(project_id)
    iter_field = next((f for f in fields.values() if f.get("dataType") == "ITERATION"), None)
    if iter_field:
        existing = {it["title"] for it in iter_field.get("configuration", {}).get("iterations", [])}
        if len(existing) >= 6:
            skip("iteration field already has 6 sprints")
            return iter_field["id"], iter_field.get("configuration", {}).get("iterations", [])

    # Create a fresh iteration field if none exists
    if not iter_field:
        data = gql("""
        mutation($pid:ID!) {
          addProjectV2IterationField: createProjectV2Field(
            input:{
              projectId:$pid
              dataType:ITERATION
              name:"Sprint"
              iterationConfiguration:{
                duration:14
                startDay:1
              }
            }
          ) { projectV2Field { ... on ProjectV2IterationField { id name configuration { iterations { id title startDate duration } } } } }
        }
        """, {"pid": project_id})
        if data:
            iter_field = data["addProjectV2IterationField"]["projectV2Field"]
            ok(f"created iteration field: {iter_field['name']}")
        else:
            # Fall back to existing field even without exact name
            fields = get_fields(project_id)
            iter_field = next((f for f in fields.values() if f.get("dataType") == "ITERATION"), None)

    if iter_field:
        return iter_field["id"], iter_field.get("configuration", {}).get("iterations", [])
    return None, []


def create_size_field(project_id):
    fields = get_fields(project_id)
    if "Size" in fields:
        skip("Size field exists")
        f = fields["Size"]
        opts = {o["name"]: o["id"] for o in f.get("options", [])}
        return f["id"], opts

    data = gql("""
    mutation($pid:ID!) {
      createProjectV2Field(input:{
        projectId:$pid
        dataType:SINGLE_SELECT
        name:"Size"
        singleSelectOptions:[
          {name:"XS", color:GRAY,  description:"Trivial, bounded"},
          {name:"S",  color:GREEN, description:"Clear, sprint-ready"},
          {name:"M",  color:YELLOW,description:"Moderate coordination"},
          {name:"L",  color:ORANGE,description:"Cross-team or arch-dependent"},
          {name:"XL", color:RED,   description:"Must be split before build"}
        ]
      }) {
        projectV2Field {
          ... on ProjectV2SingleSelectField { id name options { id name } }
        }
      }
    }
    """, {"pid": project_id})
    if data:
        f = data["createProjectV2Field"]["projectV2Field"]
        opts = {o["name"]: o["id"] for o in f.get("options", [])}
        ok(f"created Size field with {len(opts)} options")
        return f["id"], opts
    return None, {}


# ── add issues ────────────────────────────────────────────────────────────────

def fetch_issue_node_ids():
    """Return list of (story_id, node_id) for all open issues in the repo."""
    cmd = ["gh", "api", "graphql", "--input", "-"]
    query = """
    query($owner:String!, $repo:String!) {
      repository(owner:$owner, name:$repo) {
        issues(first:100, states:OPEN) {
          nodes { id title number }
        }
      }
    }
    """
    r = subprocess.run(cmd, capture_output=True, text=True,
                       input=json.dumps({"query": query,
                                         "variables": {"owner": OWNER, "repo": REPO.split("/")[-1] if "/" in REPO else REPO}}))   
    if r.returncode != 0:
        return []
    data = json.loads(r.stdout).get("data", {})
    results = []
    for iss in data.get("repository", {}).get("issues", {}).get("nodes", []):
        title = iss["title"]
        # Extract story ID from "[E1-S1] ..." pattern
        if title.startswith("[") and "]" in title:
            story_id = title[1:title.index("]")]
            results.append((story_id, iss["id"], iss["number"]))
    return results


def add_issue_to_project(project_id, issue_node_id):
    data = gql("""
    mutation($pid:ID!, $cid:ID!) {
      addProjectV2ItemById(input:{projectId:$pid, contentId:$cid}) {
        item { id }
      }
    }
    """, {"pid": project_id, "cid": issue_node_id})
    if data:
        return data["addProjectV2ItemById"]["item"]["id"]
    return None


def set_iteration(project_id, item_id, field_id, iteration_id):
    gql("""
    mutation($pid:ID!, $iid:ID!, $fid:ID!, $vid:String!) {
      updateProjectV2ItemFieldValue(input:{
        projectId:$pid itemId:$iid fieldId:$fid
        value:{iterationId:$vid}
      }) { projectV2Item { id } }
    }
    """, {"pid": project_id, "iid": item_id, "fid": field_id, "vid": iteration_id})


def set_size(project_id, item_id, field_id, option_id):
    gql("""
    mutation($pid:ID!, $iid:ID!, $fid:ID!, $vid:String!) {
      updateProjectV2ItemFieldValue(input:{
        projectId:$pid itemId:$iid fieldId:$fid
        value:{singleSelectOptionId:$vid}
      }) { projectV2Item { id } }
    }
    """, {"pid": project_id, "iid": item_id, "fid": field_id, "vid": option_id})


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    owner_id = get_owner_id()
    if not owner_id:
        print("Could not resolve owner ID — aborting.", file=sys.stderr)
        sys.exit(1)

    project_id = find_or_create_project(owner_id)
    if not project_id:
        sys.exit(1)

    print("\n── Fields ──────────────────────────────────────────────────────")
    iter_field_id, existing_iterations = create_iteration_field(project_id)
    size_field_id, size_opts = create_size_field(project_id)

    # Build sprint-number → iteration-id map from whatever iterations exist
    sprint_to_iter = {}
    for i, it in enumerate(existing_iterations, 1):
        sprint_to_iter[i] = it["id"]

    if iter_field_id and existing_iterations:
        ok(f"iteration field ready  ({len(existing_iterations)} sprints found)")
        for i, it in enumerate(existing_iterations, 1):
            print(f"    S{i}: {it['title']}  start={it.get('startDate','')}  id={it['id']}")

    print("\n── Adding issues to project ─────────────────────────────────────")
    issues = fetch_issue_node_ids()
    if not issues:
        print("  No issues found.", file=sys.stderr)
        return

    added = 0
    for story_id, node_id, number in issues:
        item_id = add_issue_to_project(project_id, node_id)
        if not item_id:
            fail(f"#{number} {story_id}: could not add to project")
            continue

        sprint_num = SPRINT_MAP.get(story_id)
        iter_id    = sprint_to_iter.get(sprint_num) if sprint_num else None
        size_name  = SIZE_MAP.get(story_id)
        size_id    = size_opts.get(size_name) if size_name else None

        if iter_field_id and iter_id:
            set_iteration(project_id, item_id, iter_field_id, iter_id)
        if size_field_id and size_id:
            set_size(project_id, item_id, size_field_id, size_id)

        sprint_label = f"S{sprint_num}" if sprint_num else "—"
        ok(f"#{number} {story_id}  sprint={sprint_label}  size={size_name or '?'}")
        added += 1

    print(f"\n── Done ── {added}/{len(issues)} issues added to project.")
    print(f"\nView project: https://github.com/users/{OWNER}/projects/")


if __name__ == "__main__":
    main()
