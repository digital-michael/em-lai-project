#!/usr/bin/env python3
"""
Compute epic duration estimates (team of 5), set Planned Start / Planned End
date fields on the 8 Epic project items, and print a text Gantt.

Sizing rule  (human story hours):
  XS=4  S=8  M=16  L=32  XL=64
Team capacity: 5 engineers × 6h/day productive × 10 days = 300h gross / 270h net per sprint
Full-team-day = 5 × 6 = 30h
"""

import subprocess, json, sys
from datetime import date, timedelta
from _env import OWNER, REPO, PROJECT_ID

# Sprint windows (inclusive start → inclusive end)
SPRINT_WINDOWS = [
    (date(2026, 4, 26), date(2026, 5,  9)),   # S1
    (date(2026, 5, 10), date(2026, 5, 23)),   # S2
    (date(2026, 5, 24), date(2026, 6,  6)),   # S3
    (date(2026, 6,  7), date(2026, 6, 20)),   # S4
    (date(2026, 6, 21), date(2026, 7,  4)),   # S5
    (date(2026, 7,  5), date(2026, 7, 18)),   # S6
]

SIZE_H = {"XS": 4, "S": 8, "M": 16, "L": 32, "XL": 64}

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

# story-id → sprint index (0-based)
SPRINT_MAP = {
    "E1-S1":0,"E1-S2":0,"E1-S3":0,"E1-S4":0,
    "E2-S1":0,"E2-S2":0,"E2-S3":0,"E2-S4":0,
    "E3-S1":0,"E4-S1":0,
    "E5-S1":0,"E6-S1":0,"E7-S1":0,"E8-S1":0,"E8-S2":0,
    "E3-S2":1,"E4-S2":1,"E4-S3":1,"E4-S4":1,
    "E5-S2":1,"E5-S3":1,"E6-S2":1,"E6-S3":1,
    "E7-S2":1,"E7-S3":1,"E8-S3":1,"E8-S4":1,
    "E3-S3":2,"E3-S4":2,
    "E3-S5":3,"E4-S5":3,"E5-S4":3,"E6-S4":3,
    "E3-S6":4,"E5-S5":4,"E6-S5":4,"E6-S6":4,"E7-S4":4,
    "E8-S5":5,
}

EPICS = [
    {"id":"E1","num":40,"name":"Product Discovery And Quarter Charter",
     "stories":["E1-S1","E1-S2","E1-S3","E1-S4"],
     "depends_on":[]},
    {"id":"E2","num":41,"name":"Technical Prototyping And Architecture Validation",
     "stories":["E2-S1","E2-S2","E2-S3","E2-S4"],
     "depends_on":[]},
    {"id":"E3","num":42,"name":"Chatbot MVP Delivery",
     "stories":["E3-S1","E3-S2","E3-S3","E3-S4","E3-S5","E3-S6"],
     "depends_on":["E1 (scope)","E2 (arch)"]},
    {"id":"E4","num":43,"name":"Multi-Step Agent Workflow MVP",
     "stories":["E4-S1","E4-S2","E4-S3","E4-S4","E4-S5"],
     "depends_on":["E1 (scope)","E2 (arch)"]},
    {"id":"E5","num":44,"name":"Observability, Log Management, Metrics",
     "stories":["E5-S1","E5-S2","E5-S3","E5-S4","E5-S5"],
     "depends_on":[]},
    {"id":"E6","num":45,"name":"AI Backlog And Roadmap Management Automation",
     "stories":["E6-S1","E6-S2","E6-S3","E6-S4","E6-S5","E6-S6"],
     "depends_on":[]},
    {"id":"E7","num":46,"name":"Quality, Defect Management, Release Readiness",
     "stories":["E7-S1","E7-S2","E7-S3","E7-S4"],
     "depends_on":[]},
    {"id":"E8","num":47,"name":"Program Tracking, Governance, Tech Debt",
     "stories":["E8-S1","E8-S2","E8-S3","E8-S4","E8-S5"],
     "depends_on":[]},
]

# ── compute schedule ──────────────────────────────────────────────────────────

def compute_epic_schedule(e):
    story_ids   = e["stories"]
    sprint_idxs = sorted({SPRINT_MAP[s] for s in story_ids if s in SPRINT_MAP})
    total_h     = sum(SIZE_H[SIZE_MAP[s]] for s in story_ids if s in SIZE_MAP)

    first_sprint = sprint_idxs[0]
    last_sprint  = sprint_idxs[-1]

    start_date   = SPRINT_WINDOWS[first_sprint][0]
    end_date     = SPRINT_WINDOWS[last_sprint][1]

    # Elapsed calendar days (inclusive)
    elapsed_days = (end_date - start_date).days + 1
    # Full-team-day = 30h; "focused team-days" ≠ elapsed (work is interleaved)
    team_days    = round(total_h / 30, 1)
    # Active sprint count (sprints where at least one story lands)
    active_sprints = len(sprint_idxs)

    return {
        "start":          start_date,
        "end":            end_date,
        "total_h":        total_h,
        "team_days":      team_days,
        "active_sprints": active_sprints,
        "sprint_idxs":    sprint_idxs,
        "elapsed_days":   elapsed_days,
    }


# ── print Gantt ───────────────────────────────────────────────────────────────

def print_gantt(schedules):
    sprint_labels = ["S1\nApr26","S2\nMay10","S3\nMay24","S4\nJun 7","S5\nJun21","S6\nJul 5"]
    COL = 6   # chars per sprint cell

    print()
    print("════════════════════════════════════════════════════════════════════")
    print(" Epic Distribution — Team of 5 — Q2 2026")
    print("════════════════════════════════════════════════════════════════════")
    header_dates = "  Apr26    May10    May24    Jun07    Jun21    Jul05   "
    print(f"  {'EPIC':<38}  {'S1':^6}{'S2':^6}{'S3':^6}{'S4':^6}{'S5':^6}{'S6':^6}  {'Hrs':>4}  {'Tm-days':>7}  {'Cal-wks':>7}")
    print(f"  {'-'*38}  {'------':^6}{'------':^6}{'------':^6}{'------':^6}{'------':^6}{'------':^6}  {'----':>4}  {'-------':>7}  {'-------':>7}")

    for e, sched in zip(EPICS, schedules):
        label = f"[{e['id']}] {e['name']}"[:38]
        cells = []
        for i in range(6):
            if i in sched["sprint_idxs"]:
                # Show story count in that sprint
                count = sum(1 for s in e["stories"] if SPRINT_MAP.get(s) == i)
                cells.append(f"  ████{'·'+str(count):<2}")
            else:
                cells.append("  ···   ")
        cal_wks = round(sched["elapsed_days"] / 7, 1)
        row = "  " + f"{label:<38}" + "  "
        for i, c in enumerate(cells):
            if i in sched["sprint_idxs"]:
                count = sum(1 for s in e["stories"] if SPRINT_MAP.get(s) == i)
                row += f"[▓▓·{count}] "
            else:
                row += "  ·    "
        row += f"  {sched['total_h']:>4}h  {sched['team_days']:>5.1f}d  {cal_wks:>5.1f}wk"
        if e["depends_on"]:
            row += f"  deps:{','.join(e['depends_on'])}"
        print(row)

    # Summary row
    total_h = sum(s["total_h"] for s in schedules)
    print(f"  {'-'*38}  {'':^6}{'':^6}{'':^6}{'':^6}{'':^6}{'':^6}  {'----':>4}  {'-------':>7}")
    print(f"  {'TOTAL':38}  {'':^6}{'':^6}{'':^6}{'':^6}{'':^6}{'':^6}  {total_h:>4}h  {round(total_h/30,1):>5.1f}d")
    print(f"\n  Net capacity per sprint: 270h  |  6 sprints: 1,620h  |  Utilisation: {round(100*total_h/1620)}%")
    print()

    # Per-sprint load
    print("  Per-Sprint Load (human hours committed):")
    print(f"  {'Sprint':<10}  {'Hours':>6}  {'% Capacity':>10}  Stories")
    for si in range(6):
        sprint_h = sum(
            SIZE_H[SIZE_MAP[s]]
            for s in SIZE_MAP
            if SPRINT_MAP.get(s) == si
        )
        stories_in = sum(1 for s in SIZE_MAP if SPRINT_MAP.get(s) == si)
        label = f"Sprint {si+1} ({SPRINT_WINDOWS[si][0].strftime('%b %d')})"
        print(f"  {label:<22}  {sprint_h:>6}h  {round(100*sprint_h/270):>9}%  {stories_in} stories")
    print()

    # Dependency note
    print("  Dependency Notes:")
    print("  E1 ──► gates E3 scope commitment (Sprint 1 close = M1 exit)")
    print("  E2 ──► gates E3/E4 architecture decisions (Sprint 1 close = M1 exit)")
    print("  E1+E2 run fully in parallel (all stories land Sprint 1)")
    print("  E3–E8 all start Sprint 1 with setup/scoping stories (parallel)")
    print("  E3/E4 heavy build load deferred to Sprint 2+ on E1/E2 completion")
    print()


# ── GitHub: create date fields + set values ────────────────────────────────────

def gql(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    r = subprocess.run(
        ["gh", "api", "graphql", "--input", "-"],
        capture_output=True, text=True, input=json.dumps(payload)
    )
    if r.returncode != 0:
        print(f"  ERR: {r.stderr.strip()[:300]}", file=sys.stderr)
        return None
    data = json.loads(r.stdout)
    if "errors" in data:
        print(f"  ERR gql: {json.dumps(data['errors'])[:300]}", file=sys.stderr)
        return None
    return data.get("data")

def ok(msg):   print(f"  ✓ {msg}")
def info(msg): print(f"  · {msg}")
def fail(msg): print(f"  ✗ {msg}", file=sys.stderr)


def get_or_create_date_field(field_name):
    # Check existing
    data = gql("""
    query($pid:ID!) {
      node(id:$pid) {
        ... on ProjectV2 {
          fields(first:30) {
            nodes { ... on ProjectV2Field { id name dataType } }
          }
        }
      }
    }
    """, {"pid": PROJECT_ID})
    if data:
        for f in data["node"]["fields"]["nodes"]:
            if f.get("name") == field_name and f.get("dataType") == "DATE":
                info(f"field '{field_name}' exists  id={f['id']}")
                return f["id"]

    # Create
    data = gql("""
    mutation($pid:ID!, $name:String!) {
      createProjectV2Field(input:{projectId:$pid dataType:DATE name:$name}) {
        projectV2Field { ... on ProjectV2Field { id name } }
      }
    }
    """, {"pid": PROJECT_ID, "name": field_name})
    if data:
        fid = data["createProjectV2Field"]["projectV2Field"]["id"]
        ok(f"created date field '{field_name}'  id={fid}")
        return fid
    return None


def fetch_epic_project_items():
    """Return dict: issue_number → project_item_id for epics #40-#47."""
    items = {}
    cursor = None
    while True:
        after = f', after:"{cursor}"' if cursor else ""
        data = gql("""
        query($pid:ID!) {
          node(id:$pid) {
            ... on ProjectV2 {
              items(first:50%s) {
                pageInfo { hasNextPage endCursor }
                nodes {
                  id
                  content { ... on Issue { number title } }
                }
              }
            }
          }
        }
        """ % after, {"pid": PROJECT_ID})
        if not data:
            break
        page = data["node"]["items"]
        for item in page["nodes"]:
            content = item.get("content") or {}
            num = content.get("number")
            title = content.get("title", "")
            if num and 40 <= num <= 47:
                items[num] = item["id"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return items


def set_date_field(item_id, field_id, d: date):
    gql("""
    mutation($pid:ID!, $iid:ID!, $fid:ID!, $val:Date!) {
      updateProjectV2ItemFieldValue(input:{
        projectId:$pid itemId:$iid fieldId:$fid
        value:{date:$val}
      }) { projectV2Item { id } }
    }
    """, {"pid": PROJECT_ID, "iid": item_id, "fid": field_id, "val": str(d)})


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    schedules = [compute_epic_schedule(e) for e in EPICS]
    print_gantt(schedules)

    print("── GitHub: setting date fields ─────────────────────────────────")
    start_fid = get_or_create_date_field("Planned Start")
    end_fid   = get_or_create_date_field("Planned End")

    if not start_fid or not end_fid:
        fail("could not create/find date fields — aborting GitHub update")
        sys.exit(1)

    print("\n── Fetching epic project items ─────────────────────────────────")
    epic_items = fetch_epic_project_items()
    info(f"found {len(epic_items)} epic items: issues {sorted(epic_items.keys())}")

    print("\n── Setting start/end dates ─────────────────────────────────────")
    for e, sched in zip(EPICS, schedules):
        item_id = epic_items.get(e["num"])
        if not item_id:
            fail(f"{e['id']} #{e['num']} not found in project items")
            continue
        set_date_field(item_id, start_fid, sched["start"])
        set_date_field(item_id, end_fid,   sched["end"])
        ok(f"{e['id']} #{e['num']}  {sched['start']} → {sched['end']}  ({sched['total_h']}h / {sched['team_days']}d team-days)")

    print("\n── Done ─────────────────────────────────────────────────────────")


if __name__ == "__main__":
    main()
