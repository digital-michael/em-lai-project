#!/usr/bin/env python3
"""
Creates 8 Epic-level issues and links the 39 story issues as sub-issues.
Also adds the Epic issues to project 'Quarterly Intuitive' (number 4).

Run after _gh_setup.py (which created the story issues).
"""

import subprocess, json, sys
from _env import OWNER, REPO, PROJECT_ID

EPICS = [
    {
        "id": "E1",
        "title": "[E1] Product Discovery And Quarter Charter",
        "label": "epic:E1-discovery",
        "goal": "Establish product priorities, define MVP commitments, identify stakeholders, and create a quarter charter that governs delivery.",
        "stories": ["E1-S1","E1-S2","E1-S3","E1-S4"],
    },
    {
        "id": "E2",
        "title": "[E2] Technical Prototyping And Architecture Validation",
        "label": "epic:E2-prototyping",
        "goal": "Reduce the biggest technical risks before full build commitment.",
        "stories": ["E2-S1","E2-S2","E2-S3","E2-S4"],
    },
    {
        "id": "E3",
        "title": "[E3] Chatbot MVP Delivery",
        "label": "epic:E3-chatbot",
        "goal": "Deliver the first production-oriented AI chatbot surface.",
        "stories": ["E3-S1","E3-S2","E3-S3","E3-S4","E3-S5","E3-S6"],
    },
    {
        "id": "E4",
        "title": "[E4] Multi-Step Agent Workflow MVP",
        "label": "epic:E4-agent-workflow",
        "goal": "Deliver one real multi-step agent workflow that proves orchestration value.",
        "stories": ["E4-S1","E4-S2","E4-S3","E4-S4","E4-S5"],
    },
    {
        "id": "E5",
        "title": "[E5] Observability, Log Management, Metrics, And Dashboarding",
        "label": "epic:E5-observability",
        "goal": "Make the MVP observable enough to demo, operate, and measure.",
        "stories": ["E5-S1","E5-S2","E5-S3","E5-S4","E5-S5"],
    },
    {
        "id": "E6",
        "title": "[E6] AI Backlog And Roadmap Management Automation",
        "label": "epic:E6-backlog-automation",
        "goal": "Deliver a practical AI tool that helps the team create, refine, prioritize, and maintain backlog items.",
        "stories": ["E6-S1","E6-S2","E6-S3","E6-S4","E6-S5","E6-S6"],
    },
    {
        "id": "E7",
        "title": "[E7] Quality, Defect Management, And Release Readiness",
        "label": "epic:E7-quality",
        "goal": "Keep MVP quality visible and manageable while preventing late-quarter instability.",
        "stories": ["E7-S1","E7-S2","E7-S3","E7-S4"],
    },
    {
        "id": "E8",
        "title": "[E8] Program Tracking, Delivery Governance, And Tech Debt",
        "label": "epic:E8-governance",
        "goal": "Maintain delivery predictability and keep technical debt visible instead of hidden.",
        "stories": ["E8-S1","E8-S2","E8-S3","E8-S4","E8-S5"],
    },
]

# ── helpers ───────────────────────────────────────────────────────────────────

def api_get(path):
    r = subprocess.run(
        ["gh", "api", f"repos/{OWNER}/{REPO}/{path}"],
        capture_output=True, text=True
    )
    if r.returncode != 0:
        print(f"  ERR: {r.stderr.strip()[:200]}", file=sys.stderr)
        return None
    return json.loads(r.stdout)

def api_post(path, body):
    r = subprocess.run(
        ["gh", "api", f"repos/{OWNER}/{REPO}/{path}", "-X", "POST",
         "-H", "Accept: application/vnd.github+json",
         "--input", "-"],
        capture_output=True, text=True, input=json.dumps(body)
    )
    if r.returncode != 0:
        print(f"  ERR: {r.stderr.strip()[:300]}", file=sys.stderr)
        return None
    return json.loads(r.stdout)

def gql(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    r = subprocess.run(
        ["gh", "api", "graphql", "--input", "-"],
        capture_output=True, text=True, input=json.dumps(payload)
    )
    if r.returncode != 0:
        print(f"  GQL ERR: {r.stderr.strip()[:200]}", file=sys.stderr)
        return None
    data = json.loads(r.stdout)
    if "errors" in data:
        print(f"  GQL ERR: {json.dumps(data['errors'])[:200]}", file=sys.stderr)
        return None
    return data.get("data")

def ok(msg):   print(f"  ✓ {msg}")
def info(msg): print(f"  · {msg}")
def fail(msg): print(f"  ✗ {msg}", file=sys.stderr)


# ── fetch existing story issues ───────────────────────────────────────────────

def fetch_story_map():
    """Return dict: story_id → (issue_number, database_id)"""
    print("\n── Fetch story issues ──────────────────────────────────────────")
    result = {}
    page = 1
    while True:
        issues = api_get(f"issues?state=open&per_page=100&page={page}")
        if not issues:
            break
        for iss in issues:
            title = iss["title"]
            if title.startswith("[") and "]" in title:
                story_id = title[1:title.index("]")]
                # Only story-level (not epic-level) — epics have 2 chars like E1
                if story_id.startswith("E") and "-S" in story_id:
                    result[story_id] = (iss["number"], iss["id"])
        if len(issues) < 100:
            break
        page += 1
    info(f"found {len(result)} story issues")
    return result


# ── create or find epic issue ─────────────────────────────────────────────────

def find_existing_epics():
    """Return dict: epic_id → issue_number for already-created epics."""
    result = {}
    page = 1
    while True:
        issues = api_get(f"issues?state=open&per_page=100&page={page}")
        if not issues:
            break
        for iss in issues:
            title = iss["title"]
            if title.startswith("[E") and "]" in title:
                epic_id = title[1:title.index("]")]
                if epic_id in {e["id"] for e in EPICS}:
                    result[epic_id] = iss["number"]
        if len(issues) < 100:
            break
        page += 1
    return result


def create_epic_issue(epic, story_map):
    stories_md = "\n".join(
        f"- #{story_map[s][0]}  `{s}`" if s in story_map else f"- `{s}` (missing)"
        for s in epic["stories"]
    )
    body = f"""## Goal
{epic["goal"]}

## Stories ({len(epic["stories"])})
{stories_md}

---
*This is an Epic tracking issue. Child stories are linked as sub-issues below.*
"""
    data = api_post("issues", {
        "title": epic["title"],
        "body": body,
        "labels": [epic["label"], "type:epic"],
    })
    if data:
        ok(f"created {epic['title']}  #{data['number']}")
        return data["number"]
    return None


# ── link sub-issues ───────────────────────────────────────────────────────────

def link_sub_issue(parent_number, child_number, story_id):
    r = subprocess.run(
        ["gh", "api",
         f"repos/{OWNER}/{REPO}/issues/{parent_number}/sub_issues",
         "-X", "POST",
         "-H", "Accept: application/vnd.github+json",
         "--input", "-"],
        capture_output=True, text=True,
        input=json.dumps({"sub_issue_id": child_number})
    )
    if r.returncode != 0:
        stderr = r.stderr.strip()
        # Already linked is not an error
        if "already" in stderr.lower() or "409" in stderr:
            info(f"  {story_id} already linked")
            return True
        print(f"  ERR linking {story_id}: {stderr[:200]}", file=sys.stderr)
        return False
    return True


# ── add epic to project ───────────────────────────────────────────────────────

def add_to_project(issue_node_id):
    data = gql("""
    mutation($pid:ID!, $cid:ID!) {
      addProjectV2ItemById(input:{projectId:$pid, contentId:$cid}) {
        item { id }
      }
    }
    """, {"pid": PROJECT_ID, "cid": issue_node_id})
    return data["addProjectV2ItemById"]["item"]["id"] if data else None


def get_issue_node_id(issue_number):
    data = gql("""
    query($owner:String!, $repo:String!, $num:Int!) {
      repository(owner:$owner, name:$repo) {
        issue(number:$num) { id }
      }
    }
    """, {"owner": OWNER, "repo": REPO, "num": issue_number})
    if data:
        return data["repository"]["issue"]["id"]
    return None


# ── ensure type:epic label exists ─────────────────────────────────────────────

def ensure_epic_label():
    r = subprocess.run(
        ["gh", "api", f"repos/{OWNER}/{REPO}/labels/type%3Aepic"],
        capture_output=True, text=True
    )
    if r.returncode == 0:
        info("label 'type:epic' exists")
        return
    api_post("labels", {"name": "type:epic", "color": "6e40c9",
                         "description": "Epic tracking issue"})
    ok("created label 'type:epic'")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    ensure_epic_label()
    story_map = fetch_story_map()

    print("\n── Epic issues ─────────────────────────────────────────────────")
    existing_epics = find_existing_epics()
    info(f"{len(existing_epics)} epics already exist: {list(existing_epics.keys()) or 'none'}")

    epic_numbers = {}
    for epic in EPICS:
        if epic["id"] in existing_epics:
            n = existing_epics[epic["id"]]
            info(f"skip {epic['id']} already exists  #{n}")
            epic_numbers[epic["id"]] = n
        else:
            n = create_epic_issue(epic, story_map)
            if n:
                epic_numbers[epic["id"]] = n

    print("\n── Link sub-issues ─────────────────────────────────────────────")
    total = linked = 0
    for epic in EPICS:
        parent_num = epic_numbers.get(epic["id"])
        if not parent_num:
            fail(f"no epic issue for {epic['id']} — skipping sub-issue links")
            continue
        print(f"  {epic['id']}  #{parent_num}")
        for story_id in epic["stories"]:
            entry = story_map.get(story_id)
            if not entry:
                fail(f"    {story_id}: issue not found in story map")
                total += 1
                continue
            child_num, child_db_id = entry
            total += 1
            if link_sub_issue(parent_num, child_db_id, story_id):
                linked += 1
                print(f"    ✓ {story_id}  #{child_num} (db:{child_db_id}) → #{parent_num}")
            else:
                fail(f"    {story_id}  #{child_num} failed")

    ok(f"sub-issues linked: {linked}/{total}")

    print("\n── Add epic issues to project ──────────────────────────────────")
    for epic in EPICS:
        n = epic_numbers.get(epic["id"])
        if not n:
            continue
        node_id = get_issue_node_id(n)
        if not node_id:
            fail(f"{epic['id']}: could not resolve node ID")
            continue
        item_id = add_to_project(node_id)
        if item_id:
            ok(f"{epic['id']}  #{n} added to project")
        else:
            info(f"{epic['id']}  #{n} may already be in project")

    print("\n── Done ─────────────────────────────────────────────────────────")


if __name__ == "__main__":
    main()
