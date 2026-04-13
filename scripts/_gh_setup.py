#!/usr/bin/env python3
"""
Bootstrap script: creates labels, milestones, and issues in
the repo configured in .env from the implementation-plan.md.
Run once; idempotent on labels and milestones.
"""

import subprocess, json, sys
from _env import REPO_FULL as REPO


# ── helpers ──────────────────────────────────────────────────────────────────

def api(path, method="GET", fields=None, silent=False):
    cmd = ["gh", "api", f"repos/{REPO}/{path}"]
    if method != "GET":
        cmd += ["-X", method]
    for k, v in (fields or {}).items():
        cmd += ["-F", f"{k}={v}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        if not silent:
            print(f"  WARN {method} {path}: {r.stderr.strip()[:120]}", file=sys.stderr)
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return r.stdout.strip()


def ok(label):
    print(f"  ✓ {label}")


# ── labels ────────────────────────────────────────────────────────────────────

LABELS = [
    # Epics
    ("epic:E1-discovery",    "Epic: Product Discovery & Charter",                   "0052cc"),
    ("epic:E2-prototyping",  "Epic: Technical Prototyping & Architecture",          "1d76db"),
    ("epic:E3-chatbot",      "Epic: Chatbot MVP Delivery",                          "0075ca"),
    ("epic:E4-workflow",     "Epic: Multi-Step Agent Workflow MVP",                 "006b75"),
    ("epic:E5-observability","Epic: Observability, Logs, Metrics & Dashboards",     "0e8a16"),
    ("epic:E6-ai-backlog",   "Epic: AI Backlog & Roadmap Automation",               "5319e7"),
    ("epic:E7-quality",      "Epic: Quality, Defects & Release Readiness",         "b08800"),
    ("epic:E8-governance",   "Epic: Program Tracking & Tech Debt",                  "c5def5"),
    # Sizes
    ("size:XS", "T-shirt: XS — trivial, bounded",           "ededed"),
    ("size:S",  "T-shirt: S — clear, sprint-ready",          "c2e0c6"),
    ("size:M",  "T-shirt: M — moderate coordination",        "fef2c0"),
    ("size:L",  "T-shirt: L — cross-team or arch-dependent", "f9d0c4"),
    ("size:XL", "T-shirt: XL — must be split before build",  "e11d48"),
    # Delivery attribution
    ("delivery:human",  "Delivered primarily by humans",                    "bfd4f2"),
    ("delivery:AI",     "Delivered primarily by AI automation",              "d4c5f9"),
    ("delivery:hybrid", "AI-assisted, human-approved delivery",             "c5def5"),
    # Operational
    ("tech-debt", "Technical debt — tracked and sprint-planned", "fbca04"),
    ("defect",    "Bug or defect",                               "d73a4a"),
]

def create_labels():
    print("\n── Labels ──────────────────────────────────────────────────────")
    existing = {l["name"] for l in (api("labels?per_page=100") or [])}
    for name, desc, color in LABELS:
        if name in existing:
            print(f"  · skip (exists): {name}")
            continue
        result = api("labels", "POST", {"name": name, "description": desc, "color": color})
        if result:
            ok(name)


# ── milestones ─────────────────────────────────────────────────────────────

# Quarter start: 2026-04-26  (two weeks from 2026-04-12)
# Sprint 1: Apr 26 – May 09  → M1 due May 09
# Sprint 2: May 10 – May 23
# Sprint 3: May 24 – Jun 06  → M2 due Jun 06
# Sprint 4: Jun 07 – Jun 20
# Sprint 5: Jun 21 – Jul 04  → M3 due Jul 04
# Sprint 6: Jul 05 – Jul 18  → M4 due Jul 18

MILESTONES = [
    ("M1 — Discovery & Feasibility Gate",
     "Sprint 1 close · MVP scope approved, architecture direction confirmed, prototype findings reviewed.",
     "2026-05-09T23:59:59Z"),
    ("M2 — MVP Vertical Slice",
     "Sprint 3 close · Working end-to-end chatbot and workflow slice with baseline observability.",
     "2026-06-06T23:59:59Z"),
    ("M3 — MVP Hardening & Backlog Automation",
     "Sprint 5 close · Stable MVP with dashboarding and working AI backlog management automation.",
     "2026-07-04T23:59:59Z"),
    ("M4 — Quarter Close & Release Readiness",
     "Sprint 6 close · Release candidate, KPI reporting, lessons learned, next-quarter backlog.",
     "2026-07-18T23:59:59Z"),
]

def create_milestones():
    print("\n── Milestones ──────────────────────────────────────────────────")
    existing = {m["title"]: m["number"] for m in (api("milestones?state=all&per_page=50") or [])}
    numbers = {}
    for i, (title, desc, due) in enumerate(MILESTONES, 1):
        if title in existing:
            numbers[i] = existing[title]
            print(f"  · skip (exists): {title}  →  #{existing[title]}")
            continue
        result = api("milestones", "POST", {"title": title, "description": desc, "due_on": due})
        if result:
            numbers[i] = result["number"]
            ok(f"{title}  →  #{result['number']}")
    # Ensure all four are mapped even if already existed
    if len(numbers) < 4:
        fresh = {m["title"]: m["number"] for m in (api("milestones?state=all&per_page=50") or [])}
        for i, (title, _, _) in enumerate(MILESTONES, 1):
            if i not in numbers:
                numbers[i] = fresh.get(title)
    return numbers


# ── issues ────────────────────────────────────────────────────────────────────

def body(epic_tag, epic_name, story_id, human_sz, ai_sz, goal, criteria_lines):
    criteria = "\n".join(f"- {c}" for c in criteria_lines)
    return (
        f"**Story:** {story_id}  \n"
        f"**Epic:** {epic_tag} — {epic_name}  \n"
        f"**Human Size:** {human_sz} | **AI Size:** {ai_sz}\n\n"
        f"### Goal\n{goal}\n\n"
        f"### Acceptance Criteria\n{criteria}"
    )


def issues_data():
    return [
        # ── E1 ─────────────────────────────────────────────────────────────
        dict(
            id="E1-S1",
            title="[E1-S1] Run stakeholder discovery sessions across product, platform, data, and SRE",
            body=body("E1", "Product Discovery & Quarter Charter", "E1-S1", "M", "S",
                      "Conduct structured discovery sessions with key stakeholder groups to surface "
                      "priorities, constraints, and integration dependencies before MVP commitment.",
                      ["Sessions completed with product, platform, data, and SRE",
                       "Findings documented and shared",
                       "Blockers and open questions captured in risk register"]),
            labels=["epic:E1-discovery", "size:M"], ms=1,
        ),
        dict(
            id="E1-S2",
            title="[E1-S2] Define success outcomes and MVP feature commitment for the quarter",
            body=body("E1", "Product Discovery & Quarter Charter", "E1-S2", "L", "M",
                      "Translate discovery findings into an agreed, bounded MVP scope with measurable "
                      "outcomes and a formal quarter charter.",
                      ["MVP feature list agreed and signed off",
                       "Success outcomes are measurable — KPIs identified",
                       "Quarter charter document published to repo"]),
            labels=["epic:E1-discovery", "size:L"], ms=1,
        ),
        dict(
            id="E1-S3",
            title="[E1-S3] Document assumptions, constraints, and excluded scope",
            body=body("E1", "Product Discovery & Quarter Charter", "E1-S3", "S", "S",
                      "Make planning assumptions explicit to prevent scope drift and align expectations.",
                      ["Assumptions list published",
                       "Constraints documented — tech, team, time",
                       "Out-of-scope items listed and agreed"]),
            labels=["epic:E1-discovery", "size:S"], ms=1,
        ),
        dict(
            id="E1-S4",
            title="[E1-S4] Create initial risk register and dependency map",
            body=body("E1", "Product Discovery & Quarter Charter", "E1-S4", "M", "M",
                      "Identify top delivery risks and cross-team dependencies before execution begins.",
                      ["Risk register with severity and owner per item",
                       "Dependency map covering chatbot, workflow, data, and infra teams",
                       "Register reviewed and acknowledged by EM"]),
            labels=["epic:E1-discovery", "size:M"], ms=1,
        ),
        # ── E2 ─────────────────────────────────────────────────────────────
        dict(
            id="E2-S1",
            title="[E2-S1] Prototype chatbot streaming path against the platform API layer",
            body=body("E2", "Technical Prototyping & Architecture Validation", "E2-S1", "M", "M",
                      "Prove the streaming response path from the LLM layer through the platform API "
                      "before committing to full build.",
                      ["Streaming prototype works end-to-end",
                       "Latency and failure modes documented",
                       "Go/no-go recommendation made"]),
            labels=["epic:E2-prototyping", "size:M"], ms=1,
        ),
        dict(
            id="E2-S2",
            title="[E2-S2] Prototype one multi-step agent workflow with checkpointed state assumptions",
            body=body("E2", "Technical Prototyping & Architecture Validation", "E2-S2", "L", "L",
                      "Validate that the chosen orchestration approach can support multi-step execution "
                      "with state persistence.",
                      ["Prototype completes a 2–3 step agent loop",
                       "State is persisted across steps",
                       "Failure and retry behavior observed and documented"]),
            labels=["epic:E2-prototyping", "size:L"], ms=1,
        ),
        dict(
            id="E2-S3",
            title="[E2-S3] Validate observability approach for logs, metrics, and dashboards",
            body=body("E2", "Technical Prototyping & Architecture Validation", "E2-S3", "M", "M",
                      "Confirm the observability toolchain can capture the signals needed for MVP operation.",
                      ["Log collection path validated for at least one service",
                       "Metric collection tested",
                       "Dashboard prototype renders in chosen tool"]),
            labels=["epic:E2-prototyping", "size:M"], ms=1,
        ),
        dict(
            id="E2-S4",
            title="[E2-S4] Confirm architecture decision boundaries for Python services, orchestration, and integrations",
            body=body("E2", "Technical Prototyping & Architecture Validation", "E2-S4", "M", "M",
                      "Establish clear service and component boundaries to prevent architectural "
                      "ambiguity during execution.",
                      ["Architecture decision record (ADR) written and merged",
                       "Service boundaries agreed by EM and team",
                       "Integration contracts with platform APIs sketched"]),
            labels=["epic:E2-prototyping", "size:M"], ms=1,
        ),
        # ── E3 ─────────────────────────────────────────────────────────────
        dict(
            id="E3-S1",
            title="[E3-S1] Define chatbot MVP scope and user journey",
            body=body("E3", "Chatbot MVP Delivery", "E3-S1", "M", "S",
                      "Document the bounded chatbot MVP experience so the team can build to a shared target.",
                      ["User journey documented — happy path and key failure paths",
                       "MVP feature boundaries agreed",
                       "Non-MVP items explicitly listed"]),
            labels=["epic:E3-chatbot", "size:M"], ms=1,
        ),
        dict(
            id="E3-S2",
            title="[E3-S2] Deliver chat request and response service with streaming support",
            body=body("E3", "Chatbot MVP Delivery", "E3-S2", "L", "M",
                      "Build the core chat service that handles requests, streams responses, "
                      "and connects to the LLM provider.",
                      ["Chat endpoint accepts and streams responses",
                       "Errors handled gracefully",
                       "Basic load tested at MVP scale"]),
            labels=["epic:E3-chatbot", "size:L"], ms=2,
        ),
        dict(
            id="E3-S3",
            title="[E3-S3] Add context handling and session behavior for MVP conversations",
            body=body("E3", "Chatbot MVP Delivery", "E3-S3", "M", "M",
                      "Enable multi-turn conversations with context retention within a session.",
                      ["Session context persists across turns",
                       "Context window management handles overflow",
                       "Session expiry behavior defined and working"]),
            labels=["epic:E3-chatbot", "size:M"], ms=2,
        ),
        dict(
            id="E3-S4",
            title="[E3-S4] Integrate chatbot with selected infrastructure platform APIs",
            body=body("E3", "Chatbot MVP Delivery", "E3-S4", "L", "L",
                      "Wire the chatbot to at least one infrastructure platform API to demonstrate "
                      "real infra-aware responses.",
                      ["Chatbot can call and return data from one platform API",
                       "Auth and error handling in place",
                       "Integration test covers happy path"]),
            labels=["epic:E3-chatbot", "size:L"], ms=2,
        ),
        dict(
            id="E3-S5",
            title="[E3-S5] Add basic operator-facing controls and failure visibility",
            body=body("E3", "Chatbot MVP Delivery", "E3-S5", "M", "M",
                      "Give operators enough visibility to diagnose and control chatbot behavior.",
                      ["Operator can view active sessions",
                       "Error and failure events are surfaced",
                       "Basic kill/reset control exists"]),
            labels=["epic:E3-chatbot", "size:M"], ms=3,
        ),
        dict(
            id="E3-S6",
            title="[E3-S6] Perform MVP hardening for reliability and defect reduction",
            body=body("E3", "Chatbot MVP Delivery", "E3-S6", "M", "S",
                      "Stabilize the chatbot MVP ahead of the M3 demo and release readiness gate.",
                      ["Known P0/P1 defects resolved",
                       "Regression test suite passes",
                       "MVP operates stably under demo conditions"]),
            labels=["epic:E3-chatbot", "size:M"], ms=3,
        ),
        # ── E4 ─────────────────────────────────────────────────────────────
        dict(
            id="E4-S1",
            title="[E4-S1] Select the workflow use case with the highest MVP value and lowest integration risk",
            body=body("E4", "Multi-Step Agent Workflow MVP", "E4-S1", "M", "M",
                      "Choose a concrete workflow use case that demonstrates orchestration value "
                      "without excessive integration complexity.",
                      ["At least 2 use case candidates evaluated",
                       "Selection documented with rationale",
                       "Approved by EM"]),
            labels=["epic:E4-workflow", "size:M"], ms=1,
        ),
        dict(
            id="E4-S2",
            title="[E4-S2] Define workflow states, approvals, failure handling, and escalation points",
            body=body("E4", "Multi-Step Agent Workflow MVP", "E4-S2", "L", "L",
                      "Design the execution model for the selected workflow before coding begins.",
                      ["State diagram documented",
                       "Approval gates defined",
                       "Failure and escalation paths specified"]),
            labels=["epic:E4-workflow", "size:L"], ms=2,
        ),
        dict(
            id="E4-S3",
            title="[E4-S3] Implement workflow execution path with state persistence assumptions",
            body=body("E4", "Multi-Step Agent Workflow MVP", "E4-S3", "L", "L",
                      "Build the core workflow execution engine with durable state.",
                      ["Workflow executes all defined steps",
                       "State is persisted and recoverable",
                       "Execution history is visible"]),
            labels=["epic:E4-workflow", "size:L"], ms=2,
        ),
        dict(
            id="E4-S4",
            title="[E4-S4] Add human-in-the-loop approval for one critical workflow decision point",
            body=body("E4", "Multi-Step Agent Workflow MVP", "E4-S4", "M", "M",
                      "Implement a human gate at the most consequential step of the workflow.",
                      ["Approval request is surfaced to a human operator",
                       "Workflow pauses and waits for approval",
                       "Both approve and reject paths function correctly"]),
            labels=["epic:E4-workflow", "size:M"], ms=2,
        ),
        dict(
            id="E4-S5",
            title="[E4-S5] Add recovery, retry, and operator-visible execution status",
            body=body("E4", "Multi-Step Agent Workflow MVP", "E4-S5", "M", "M",
                      "Make the workflow robust enough for a production demo with visible operator controls.",
                      ["Failed steps retry with configurable backoff",
                       "Execution status visible in real time",
                       "Operator can cancel or restart a workflow"]),
            labels=["epic:E4-workflow", "size:M"], ms=3,
        ),
        # ── E5 ─────────────────────────────────────────────────────────────
        dict(
            id="E5-S1",
            title="[E5-S1] Define the minimum observability contract for chatbot and workflow paths",
            body=body("E5", "Observability, Log Management, Metrics & Dashboarding", "E5-S1", "S", "S",
                      "Agree on the signals — logs, metrics, traces — that must be emitted by each MVP service.",
                      ["Observability contract document published",
                       "Each service owner confirms contract is achievable",
                       "Contract forms the basis for E5-S2 and E5-S3"]),
            labels=["epic:E5-observability", "size:S"], ms=1,
        ),
        dict(
            id="E5-S2",
            title="[E5-S2] Stand up log collection and retention approach for MVP services",
            body=body("E5", "Observability, Log Management, Metrics & Dashboarding", "E5-S2", "M", "M",
                      "Implement structured log collection for chatbot and workflow services.",
                      ["Logs from both services flow to central store",
                       "Retention policy defined",
                       "Logs are queryable"]),
            labels=["epic:E5-observability", "size:M"], ms=2,
        ),
        dict(
            id="E5-S3",
            title="[E5-S3] Define delivery KPIs, service metrics, and operational alerts",
            body=body("E5", "Observability, Log Management, Metrics & Dashboarding", "E5-S3", "M", "M",
                      "Define and instrument the metrics that will be tracked throughout the quarter.",
                      ["KPI definitions agreed and documented",
                       "Service metrics instrumented",
                       "At least one operational alert configured"]),
            labels=["epic:E5-observability", "size:M"], ms=2,
        ),
        dict(
            id="E5-S4",
            title="[E5-S4] Build initial dashboards for delivery and platform health",
            body=body("E5", "Observability, Log Management, Metrics & Dashboarding", "E5-S4", "M", "M",
                      "Create dashboards that give the EM and team visibility into delivery progress "
                      "and platform status.",
                      ["Delivery KPI dashboard live",
                       "Platform health dashboard live",
                       "Both refreshed at useful frequency"]),
            labels=["epic:E5-observability", "size:M"], ms=3,
        ),
        dict(
            id="E5-S5",
            title="[E5-S5] Add milestone reporting views for defect, throughput, and delivery attribution",
            body=body("E5", "Observability, Log Management, Metrics & Dashboarding", "E5-S5", "M", "L",
                      "Extend dashboards to support milestone-boundary reporting for defects, "
                      "velocity, and human/AI/hybrid delivery attribution.",
                      ["Defect count and resolution time visible",
                       "Throughput charted per sprint",
                       "Delivery attribution tracked and visible"]),
            labels=["epic:E5-observability", "size:M"], ms=3,
        ),
        # ── E6 ─────────────────────────────────────────────────────────────
        dict(
            id="E6-S1",
            title="[E6-S1] Define the work object model for epics, stories, dependencies, and milestones",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S1", "M", "M",
                      "Define the internal data model that the AI backlog agent will use to "
                      "represent and reason about work.",
                      ["Work object schema documented",
                       "Model covers epics, stories, dependencies, milestones, and sizing",
                       "Schema is serializable to JSON and compatible with GitHub Issues API"]),
            labels=["epic:E6-ai-backlog", "size:M"], ms=1,
        ),
        dict(
            id="E6-S2",
            title="[E6-S2] Build issue generation flow from high-level goals and planning documents",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S2", "M", "M",
                      "Implement the first agent capability: generating structured GitHub issues "
                      "from natural-language planning input.",
                      ["Agent accepts a goal description and produces structured issues",
                       "Issues include title, body, size label, and milestone target",
                       "Output is human-reviewable before write"]),
            labels=["epic:E6-ai-backlog", "size:M"], ms=2,
        ),
        dict(
            id="E6-S3",
            title="[E6-S3] Add dependency and milestone suggestion logic",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S3", "M", "L",
                      "Extend the agent to reason about inter-issue dependencies and suggest "
                      "milestone placement.",
                      ["Agent identifies dependencies across generated issues",
                       "Milestone suggestions produced with rationale",
                       "Human approval required before applying"]),
            labels=["epic:E6-ai-backlog", "size:M"], ms=2,
        ),
        dict(
            id="E6-S4",
            title="[E6-S4] Add backlog refinement checks for ambiguity, oversizing, and missing acceptance criteria",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S4", "M", "L",
                      "Give the agent the ability to critique and improve existing backlog issues.",
                      ["Agent flags vague or oversized issues",
                       "Agent suggests acceptance criteria where missing",
                       "Refinement report is human-reviewable"]),
            labels=["epic:E6-ai-backlog", "size:M"], ms=3,
        ),
        dict(
            id="E6-S5",
            title="[E6-S5] Add sprint planning support using team capacity and milestone priority",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S5", "M", "L",
                      "Extend the agent to propose a sprint plan given team capacity and the "
                      "current milestone priority.",
                      ["Agent produces a sprint plan from backlog and capacity inputs",
                       "Overcommitment is flagged",
                       "Output is human-reviewable before any changes"]),
            labels=["epic:E6-ai-backlog", "size:M"], ms=3,
        ),
        dict(
            id="E6-S6",
            title="[E6-S6] Add reasoning logs and approval flow for transparency",
            body=body("E6", "AI Backlog & Roadmap Management Automation", "E6-S6", "S", "M",
                      "Ensure every agent action is traceable and requires explicit human "
                      "approval before applying changes to GitHub.",
                      ["All agent decisions are logged with reasoning",
                       "Human approval gate enforced before write",
                       "Logs stored and reviewable as part of the AI interaction log deliverable"]),
            labels=["epic:E6-ai-backlog", "size:S"], ms=3,
        ),
        # ── E7 ─────────────────────────────────────────────────────────────
        dict(
            id="E7-S1",
            title="[E7-S1] Define MVP quality gates and defect severity policy",
            body=body("E7", "Quality, Defect Management & Release Readiness", "E7-S1", "S", "S",
                      "Agree on what constitutes a shippable MVP from a quality perspective.",
                      ["Quality gates defined per milestone",
                       "Defect severity levels documented — P0/P1/P2",
                       "Policy agreed by EM and team"]),
            labels=["epic:E7-quality", "size:S"], ms=1,
        ),
        dict(
            id="E7-S2",
            title="[E7-S2] Build a defect triage and resolution workflow",
            body=body("E7", "Quality, Defect Management & Release Readiness", "E7-S2", "M", "M",
                      "Establish a lightweight, repeatable process for triaging and resolving "
                      "defects each sprint.",
                      ["Triage workflow documented",
                       "Defect label and milestone workflow set up in GitHub",
                       "First triage meeting completed"]),
            labels=["epic:E7-quality", "size:M", "defect"], ms=2,
        ),
        dict(
            id="E7-S3",
            title="[E7-S3] Track reopened defects and resolution time by sprint",
            body=body("E7", "Quality, Defect Management & Release Readiness", "E7-S3", "S", "M",
                      "Instrument the KPIs for defect resolution time and reopen rate.",
                      ["Reopened defect count tracked per sprint",
                       "Resolution time captured per defect",
                       "Data flows into the KPI dashboard"]),
            labels=["epic:E7-quality", "size:S", "defect"], ms=2,
        ),
        dict(
            id="E7-S4",
            title="[E7-S4] Run milestone hardening and release readiness review",
            body=body("E7", "Quality, Defect Management & Release Readiness", "E7-S4", "M", "S",
                      "Formal release readiness gate before declaring the quarter complete.",
                      ["All P0/P1 defects resolved",
                       "Quality gates met",
                       "Go/no-go decision documented"]),
            labels=["epic:E7-quality", "size:M"], ms=4,
        ),
        # ── E8 ─────────────────────────────────────────────────────────────
        dict(
            id="E8-S1",
            title="[E8-S1] Define milestone review format and sprint reporting template",
            body=body("E8", "Program Tracking, Delivery Governance & Tech Debt", "E8-S1", "S", "S",
                      "Standardize how milestone reviews and sprint reports are structured.",
                      ["Milestone review template created",
                       "Sprint report template created",
                       "Both used from Sprint 1 onward"]),
            labels=["epic:E8-governance", "size:S"], ms=1,
        ),
        dict(
            id="E8-S2",
            title="[E8-S2] Establish weekly backlog refinement and dependency review routine",
            body=body("E8", "Program Tracking, Delivery Governance & Tech Debt", "E8-S2", "S", "M",
                      "Set up a recurring refinement cadence so the backlog stays execution-ready.",
                      ["Weekly refinement meeting scheduled",
                       "Dependency review included in cadence",
                       "AI backlog agent run as part of each session"]),
            labels=["epic:E8-governance", "size:S"], ms=1,
        ),
        dict(
            id="E8-S3",
            title="[E8-S3] Track tech debt load as a first-class backlog category",
            body=body("E8", "Program Tracking, Delivery Governance & Tech Debt", "E8-S3", "M", "M",
                      "Make tech debt visible by treating it as a tracked, labeled, and "
                      "sprint-planned category.",
                      ["tech-debt label applied to all debt items",
                       "Debt backlog reviewed each sprint",
                       "Debt burn-down reported at milestones"]),
            labels=["epic:E8-governance", "size:M", "tech-debt"], ms=2,
        ),
        dict(
            id="E8-S4",
            title="[E8-S4] Reserve sprint capacity for defects, debt, and corrective work",
            body=body("E8", "Program Tracking, Delivery Governance & Tech Debt", "E8-S4", "S", "S",
                      "Ensure planned capacity is not all allocated to features, leaving no room "
                      "for quality and stability work.",
                      ["Capacity buffer policy documented",
                       "Buffer reflected in each sprint plan from Sprint 2 onward",
                       "Buffer usage tracked per sprint"]),
            labels=["epic:E8-governance", "size:S"], ms=2,
        ),
        dict(
            id="E8-S5",
            title="[E8-S5] Prepare quarter close narrative, lessons learned, and next-quarter recommendations",
            body=body("E8", "Program Tracking, Delivery Governance & Tech Debt", "E8-S5", "M", "S",
                      "Produce the quarter close artifacts for the M4 milestone demo.",
                      ["Quarter close narrative written",
                       "Lessons learned documented",
                       "Next-quarter backlog recommendation prepared"]),
            labels=["epic:E8-governance", "size:M"], ms=4,
        ),
    ]


def create_issues(milestone_numbers):
    print("\n── Issues ──────────────────────────────────────────────────────")
    # Fetch existing titles so we don't duplicate
    existing_titles = set()
    page = 1
    while True:
        batch = api(f"issues?state=all&per_page=100&page={page}") or []
        if not batch:
            break
        for iss in batch:
            existing_titles.add(iss["title"])
        if len(batch) < 100:
            break
        page += 1

    # Look up label IDs once (API requires label names; names work fine via REST)
    created = []
    for iss in issues_data():
        if iss["title"] in existing_titles:
            print(f"  · skip (exists): {iss['id']}")
            continue
        ms_num = milestone_numbers.get(iss["ms"])

        # Build JSON payload and POST via gh api
        payload = {
            "title": iss["title"],
            "body": iss["body"],
            "labels": iss["labels"],
        }
        if ms_num:
            payload["milestone"] = ms_num

        cmd = [
            "gh", "api",
            f"repos/{REPO}/issues",
            "-X", "POST",
            "--input", "-",      # read JSON body from stdin
        ]
        r = subprocess.run(cmd, capture_output=True, text=True,
                           input=json.dumps(payload))
        if r.returncode == 0:
            resp = json.loads(r.stdout)
            url = resp.get("html_url", "")
            created.append(url)
            ok(f"{iss['id']}  {url}")
        else:
            print(f"  FAIL {iss['id']}: {r.stderr.strip()[:120]}", file=sys.stderr)

    return created


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    create_labels()
    milestone_numbers = create_milestones()
    created = create_issues(milestone_numbers)
    print(f"\n── Done ── {len(created)} issues created.")
    print("\nNext step: run  gh auth refresh -s project  then run _gh_project.py")
