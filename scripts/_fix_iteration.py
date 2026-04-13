#!/usr/bin/env python3
"""
Fix: create the Sprint iteration field on project 'Quarterly Intuitive' (number 4)
and assign sprint values to all 39 project items.

Prerequisite: gh auth refresh -s project  (already done)
"""

import subprocess, json, sys
from _env import OWNER, REPO as REPO_NAME, PROJECT_ID

SPRINTS = [
    {"title": "Sprint 1", "startDate": "2026-04-26", "duration": 14},
    {"title": "Sprint 2", "startDate": "2026-05-10", "duration": 14},
    {"title": "Sprint 3", "startDate": "2026-05-24", "duration": 14},
    {"title": "Sprint 4", "startDate": "2026-06-07", "duration": 14},
    {"title": "Sprint 5", "startDate": "2026-06-21", "duration": 14},
    {"title": "Sprint 6", "startDate": "2026-07-05", "duration": 14},
]

# story-id → sprint number (1-based)
SPRINT_MAP = {
    "E1-S1":1,"E1-S2":1,"E1-S3":1,"E1-S4":1,
    "E2-S1":1,"E2-S2":1,"E2-S3":1,"E2-S4":1,
    "E3-S1":1,"E4-S1":1,
    "E5-S1":1,"E6-S1":1,"E7-S1":1,"E8-S1":1,"E8-S2":1,
    "E3-S2":2,"E4-S2":2,"E4-S3":2,"E4-S4":2,
    "E5-S2":2,"E5-S3":2,"E6-S2":2,"E6-S3":2,
    "E7-S2":2,"E7-S3":2,"E8-S3":2,"E8-S4":2,
    "E3-S3":3,"E3-S4":3,
    "E3-S5":4,"E4-S5":4,"E5-S4":4,"E6-S4":4,
    "E3-S6":5,"E5-S5":5,"E6-S5":5,"E6-S6":5,"E7-S4":5,
    "E8-S5":6,
}

# ── helpers ───────────────────────────────────────────────────────────────────

def gql(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    r = subprocess.run(
        ["gh", "api", "graphql", "--input", "-"],
        capture_output=True, text=True, input=json.dumps(payload)
    )
    if r.returncode != 0:
        print(f"  ERR stderr: {r.stderr.strip()[:300]}", file=sys.stderr)
        return None
    data = json.loads(r.stdout)
    if "errors" in data:
        print(f"  ERR gql: {json.dumps(data['errors'])[:300]}", file=sys.stderr)
        return None
    return data.get("data")


def ok(msg):   print(f"  ✓ {msg}")
def info(msg): print(f"  · {msg}")
def fail(msg): print(f"  ✗ {msg}", file=sys.stderr)


# ── step 1: check/create iteration field ─────────────────────────────────────

def get_iteration_field():
    data = gql("""
    query($pid: ID!) {
      node(id: $pid) {
        ... on ProjectV2 {
          fields(first: 30) {
            nodes {
              ... on ProjectV2IterationField {
                id name
                configuration {
                  iterations { id title startDate duration }
                }
              }
            }
          }
        }
      }
    }
    """, {"pid": PROJECT_ID})
    if not data:
        return None
    for node in data["node"]["fields"]["nodes"]:
        if node.get("id") and "configuration" in node:
            return node
    return None


def create_iteration_field():
    print("\n── Sprint iteration field ──────────────────────────────────────")
    existing = get_iteration_field()
    if existing:
        iters = existing.get("configuration", {}).get("iterations", [])
        if len(iters) >= 6:
            info(f"field '{existing['name']}' already has {len(iters)} iterations — skipping")
            return existing["id"], iters
        info(f"field '{existing['name']}' exists but only {len(iters)} iterations; will recreate")
        # Delete and recreate
        d = gql("""
        mutation($pid:ID!, $fid:ID!) {
          deleteProjectV2Field(input:{projectId:$pid fieldId:$fid}) { projectV2Field { id } }
        }
        """, {"pid": PROJECT_ID, "fid": existing["id"]})
        if d:
            ok("deleted old iteration field")
        else:
            fail("could not delete — trying to create anyway")

    # Build the iterationConfiguration with explicit iterations list.
    # GitHub GQL requires startDate: Date! on the outer config AND on each iteration.
    # We inline the variables since the types are complex.
    iterations_literal = ", ".join(
        '{title:"%s", startDate:"%s", duration:%d}' % (s["title"], s["startDate"], s["duration"])
        for s in SPRINTS
    )
    mutation = """
    mutation {
      createProjectV2Field(input: {
        projectId: "%s"
        dataType: ITERATION
        name: "Sprint"
        iterationConfiguration: {
          startDate: "2026-04-26"
          duration: 14
          iterations: [%s]
        }
      }) {
        projectV2Field {
          ... on ProjectV2IterationField {
            id name
            configuration { iterations { id title startDate duration } }
          }
        }
      }
    }
    """ % (PROJECT_ID, iterations_literal)

    data = gql(mutation)
    if not data:
        fail("could not create iteration field")
        return None, []

    field = data["createProjectV2Field"]["projectV2Field"]
    iters = field["configuration"]["iterations"]
    ok(f"created Sprint field  id={field['id']}  iterations={len(iters)}")
    for it in iters:
        info(f"  {it['title']} — {it['startDate']} ({it['duration']}d)  id={it['id']}")
    return field["id"], iters


# ── step 2: fetch all project items ──────────────────────────────────────────

def fetch_project_items():
    print("\n── Fetch project items ─────────────────────────────────────────")
    items = []
    cursor = None
    while True:
        after = f', after:"{cursor}"' if cursor else ""
        data = gql("""
        query($pid: ID!) {
          node(id: $pid) {
            ... on ProjectV2 {
              items(first: 50%s) {
                pageInfo { hasNextPage endCursor }
                nodes {
                  id
                  content {
                    ... on Issue { title number }
                  }
                }
              }
            }
          }
        }
        """ % after, {"pid": PROJECT_ID})
        if not data:
            break
        page = data["node"]["items"]
        items.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    info(f"fetched {len(items)} project items")
    return items


# ── step 3: assign sprints ────────────────────────────────────────────────────

def assign_sprints(iter_field_id, iterations, project_items):
    print("\n── Assign sprint iterations ────────────────────────────────────")
    # Build sprint-number → iteration-id
    sprint_to_iter = {}
    for i, it in enumerate(iterations, 1):
        sprint_to_iter[i] = it["id"]
        info(f"Sprint {i} id={it['id']}")

    assigned = skipped = 0
    for item in project_items:
        content = item.get("content") or {}
        title = content.get("title", "")
        if not (title.startswith("[") and "]" in title):
            skipped += 1
            continue
        story_id = title[1:title.index("]")]
        sprint_num = SPRINT_MAP.get(story_id)
        if sprint_num is None:
            info(f"  no sprint mapping for {story_id}")
            skipped += 1
            continue
        iter_id = sprint_to_iter.get(sprint_num)
        if not iter_id:
            fail(f"  no iteration ID for sprint {sprint_num} ({story_id})")
            skipped += 1
            continue

        result = gql("""
        mutation($pid:ID!, $iid:ID!, $fid:ID!, $vid:String!) {
          updateProjectV2ItemFieldValue(input:{
            projectId:$pid itemId:$iid fieldId:$fid
            value:{iterationId:$vid}
          }) { projectV2Item { id } }
        }
        """, {"pid": PROJECT_ID, "iid": item["id"], "fid": iter_field_id, "vid": iter_id})

        if result:
            assigned += 1
            print(f"    ✓ {story_id} → Sprint {sprint_num}")
        else:
            skipped += 1
            fail(f"  failed to set sprint for {story_id}")

    ok(f"sprint assigned: {assigned}  skipped/failed: {skipped}")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    iter_field_id, iterations = create_iteration_field()
    if not iter_field_id:
        sys.exit(1)

    project_items = fetch_project_items()
    if not project_items:
        fail("no project items found")
        sys.exit(1)

    assign_sprints(iter_field_id, iterations, project_items)
    print("\n── Done ─────────────────────────────────────────────────────────")


if __name__ == "__main__":
    main()
