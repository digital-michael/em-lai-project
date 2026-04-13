What best practices for Python v3.14.4? Priority them into a markdown for LLM Agent as the audience.

Python 3.14.4 best practices for an LLM agent should prioritize safe, portable defaults first, then use 3.14-specific features where they clearly improve correctness, observability, or performance. The most useful framing is: stay compatible by default, adopt new syntax and APIs deliberately, and treat new concurrency/runtime features as opt-in until validated in your stack.​
Priority order
Priority	Practice	Why it matters for an LLM agent
P0	Keep code compatible with 3.14 maintenance releases and avoid version-specific assumptions unless guarded.	3.14.4 is a maintenance release with bugfixes and documentation updates, so agents should prefer stable patterns over relying on edge behavior ​.
P0	Use explicit error handling and structured failures.	Python 3.14 improves exception messages and syntax diagnostics, which helps an agent surface actionable errors instead of generic failures ​.
P0	Default to standard-library primitives before adding dependencies.	3.14 expands the stdlib with compression.zstd, interpreters, and template string support, reducing the need for custom wrappers .
P1	Use deferred annotations intentionally and inspect them with annotationlib or inspect when needed.	3.14 defers annotation evaluation, which can improve import-time behavior and reduce forward-reference friction ​.
P1	Treat new concurrency features as opt-in experiments, not defaults.	Free-threaded Python and multiple interpreters can help throughput, but they also bring compatibility and operational considerations .
P1	Prefer new debugging and introspection tools in agent workflows.	The new asyncio inspection CLI and remote attach debugger support make runtime diagnosis much easier for long-running agents .
P2	Use except A, B only where the style is accepted by your codebase and tooling.	PEP 758 allows brackets to be omitted, but consistency may matter more than brevity in agent-generated code ​.
P2	Adopt new CLI usability features like color and suggestion support when building agent-facing tools.	Python 3.14 adds improved argparse, json, calendar, and REPL ergonomics that make interactive tooling friendlier ​.
Agent coding rules

    Prefer small, testable functions with narrow responsibilities. This makes generated code easier to validate and patch.

    Use type hints, but do not depend on eager annotation evaluation. Python 3.14’s deferred annotations make forward references easier, but code should still avoid fragile runtime annotation assumptions.​

    Keep side effects out of module import time. This is especially important when annotations, debugging hooks, or subinterpreters are involved.​

    Use pathlib, asyncio, uuid, datetime, and json idiomatically before reaching for custom helpers. Python 3.14 adds or improves behavior in several of these areas.​

    Build observability in from the start: clear exceptions, useful logging, and process/task inspection hooks. Python 3.14’s new tools help here directly.​

Recommended defaults

    Write Python 3.14 code as if it will run in mixed environments, with feature checks when using newer APIs.

    Prefer the stable GIL-enabled runtime unless you have measured a real benefit from free-threaded Python.

    Use multiple interpreters only for workloads that are naturally isolated and well-sharded.

    Keep annotation-dependent metaprogramming simple unless you truly need runtime annotation inspection.

    Let the stdlib do more of the work, especially for compression, task introspection, and improved CLI behavior.​

LLM agent prompt policy

A strong agent policy for Python 3.14.4 is:

    Generate code that is conservative by default.

    Use new 3.14 features only when they clearly improve readability, correctness, or performance.

    Prefer stdlib-first solutions.

    Preserve compatibility with existing tooling and packaging.

    Add verification steps for concurrency, annotations, and runtime introspection.

    Produce code that is easy to lint, test, and review.

Practical example

A good agent choice is to use deferred annotations and explicit runtime inspection only when necessary:

python
from __future__ import annotations

def build_job(name: str, next_job: Job | None = None) -> Job:
    ...

This keeps code readable, avoids forward-reference strings, and aligns with 3.14’s annotation model.​

Would you like this turned into a stricter agent system prompt or a one-page checklist?
Same request but for kubernetes v1.35

Kubernetes v1.35 best practices for an LLM agent should prioritize safe cluster changes first, then scheduling and performance features, and only then newer alpha/beta capabilities. The main idea is: keep production behavior stable, treat security defaults as non-negotiable, and gate newer features behind explicit tests and rollout checks.
Priority order
Priority	Practice	Why it matters for an LLM agent
P0	Preserve backwards-compatible manifests and avoid assuming new feature gates are enabled.	v1.35 includes many beta and alpha features, so agent-generated YAML should default to stable APIs unless the user explicitly asks for newer behavior .
P0	Enforce security-first pod settings: least privilege, explicit service accounts, and Pod Security-aligned defaults.	v1.35 expands isolation features such as user namespaces and hardened image-pull verification, which are best used as deliberate security controls .
P0	Treat image authorization and cache reuse carefully.	v1.35 adds kubelet credential verification for cached images, which reduces a common trust gap in shared clusters ​.
P0	Validate cluster upgrade impact before applying manifests.	v1.35 contains meaningful platform changes, including cgroup v1 removal pressure and stronger security defaults, so upgrade-aware checks are important .
P1	Prefer standard scheduling primitives before using newer placement features.	v1.35 introduces extended toleration operators and topology-aware routing improvements, but they should be applied only when they clearly improve workload placement .
P1	Use in-place Pod resource resizing when the workload and cluster support it.	This reduces restart tax and improves operational efficiency for stateful or latency-sensitive workloads .
P1	Make observability and rollback explicit in generated workflows.	v1.35 adds more operational maturity, but safe automation still depends on rollout checks, readiness gating, and clear rollback paths .
P2	Use newer scheduling optimizations for large homogeneous batches.	Opportunistic batching and comparable resource-version semantics can improve controller and scheduler efficiency, but only matter at scale ​.
P2	Adopt user namespaces and stricter isolation in staged phases.	These features improve tenant isolation, but they can affect storage, permissions, and compatibility, so they are better rolled out incrementally .
Agent coding rules

    Generate Kubernetes manifests that are conservative by default, with opt-in annotations or feature-gated settings for advanced behavior.

    Prefer stable workload APIs, stable security contexts, and stable scheduling rules over experimental features.

    When producing changes, include preflight checks for namespace, RBAC, image policy, node compatibility, and feature-gate assumptions.

    For cluster automation, always separate validation, apply, and observe phases so the agent can stop safely on failure.

    Use explicit resource requests and limits, since v1.35’s resource-management features are strongest when workloads are already well-specified.

Recommended defaults

    Default to secure pod isolation: run as non-root, drop unnecessary capabilities, and avoid privileged workloads unless required.

    Treat cached-image access as a security decision, not just a performance shortcut.

    Assume a mixed fleet during upgrades and guard any v1.35-specific behavior behind version checks.

    Use in-place resize for workloads that benefit from live tuning, but keep restart-based fallback logic.

    Reserve advanced scheduling features for workloads that are truly constrained by locality, SLA, or batch scale.

LLM agent prompt policy

A strong agent policy for Kubernetes v1.35 is:

    Prefer safe, stable, and reversible changes.

    Use beta and alpha features only when the user explicitly wants them or when cluster policy supports them.

    Assume production clusters are heterogeneous and partially upgraded.

    Enforce security controls before optimization.

    Generate manifests that are easy to review, diff, and roll back.

Practical example

A good agent pattern is to keep a workload stable while opting into a v1.35 feature only where it adds clear value:

text
apiVersion: v1
kind: Pod
metadata:
  name: app
spec:
  securityContext:
    runAsNonRoot: true
  containers:
  - name: app
    image: example/app:1.0
    resources:
      requests:
        cpu: "500m"
        memory: "512Mi"
      limits:
        cpu: "1"
        memory: "1Gi"

That baseline keeps the workload secure and predictable, while leaving room to add v1.35-specific scheduling or resizing behavior later.

Would you like this converted into a stricter system prompt for a Kubernetes agent or a shorter runbook checklist?
Create an engineering best practice document as a markdown using these standards:
- adhere to: SOLID, DRY, GRASP
- adhere to and/or make use of where and/or as appropriate:
  * Inversion of Control (IoC) – design principle where control flow and object creation are delegated to an external system (e.g., a framework or container), rather than handled directly by your code 
  * Dependency Injection (DI) – inject dependencies instead of creating them
  * Service Locator – centralized lookup for dependencies
  * Hollywood Principle – “Don’t call us, we’ll call you”
  * Framework vs Library – frameworks control flow (IoC), libraries don’t
  * Separation of Concerns (SoC) – split responsibilities
  * Loose Coupling – reduce interdependencies
  * High Cohesion – keep modules focused
  * Programming to Interfaces – depend on abstractions
  * Strategy Pattern – inject interchangeable behavior
  * Observer Pattern – react to events
  * Template Method Pattern – base class controls flow
  * Factory Pattern – delegate object creation
  * Event-Driven Architecture – flow driven by events
  * Plugin / Extension Architecture – pluggable components
  * Middleware Pipelines – framework-controlled processing chains
  * componentize - build (public, private, internal) components whenever possible:
    - SRP + DRY + Separation of Concerns → create small reusable units
    - CRP + CCP → organize them into meaningful components
    - IoC → keep them loosely coupled and composable
  * Composition Over Inheritance - Prefer composition over inheritance and keep hierarchies shallow:
    - Guidance: 
       - “Keep inheritance hierarchies shallow”
       - “Avoid deep inheritance trees”
       - “Flatten your hierarchy”
       - “Favor delegation”
   - Design Patterns:
       - Strategy Pattern → replace subclassing with interchangeable behavior
       - Decorator Pattern → extend behavior without inheritance explosion
       - Factory Pattern → avoid subclass-based construction logic
Engineering Best Practices
Purpose

This document defines engineering standards for building maintainable, testable, and extensible software systems. It emphasizes clear boundaries, low coupling, reusable components, and predictable control flow.
Core Principles
SOLID

    Single Responsibility Principle (SRP): Each module, class, or component should have one reason to change.

    Open/Closed Principle (OCP): Extend behavior without modifying stable code.

    Liskov Substitution Principle (LSP): Subtypes must remain substitutable for their base types.

    Interface Segregation Principle (ISP): Prefer small, focused interfaces over large, general ones.

    Dependency Inversion Principle (DIP): Depend on abstractions, not concrete implementations.

DRY

    Eliminate duplicated logic, duplicated rules, and duplicated configuration.

    Centralize reusable behavior in shared modules, utilities, or services.

    Prefer a single source of truth for domain rules and validation.

GRASP

    High Cohesion: Keep each class or component narrowly focused.

    Low Coupling: Minimize knowledge of other components’ internals.

    Information Expert: Put behavior where the data lives.

    Creator: Let the component that has the needed context create related objects.

    Controller: Use a focused entry point to coordinate application flow.

    Polymorphism: Use interchangeable behavior for variant logic.

    Indirection: Introduce intermediaries when direct coupling becomes too strong.

    Pure Fabrication: Create support objects when they improve cohesion and decoupling.

    Protected Variations: Isolate unstable dependencies behind stable abstractions.

Architectural Standards
Separation of Concerns

    Split business logic, orchestration, persistence, presentation, and integration concerns.

    Keep validation, transformation, persistence, and side effects in separate layers.

    Avoid mixing domain rules with transport or framework details.

Loose Coupling

    Depend on interfaces or abstract contracts.

    Avoid direct imports across unrelated layers.

    Keep integrations behind adapters, gateways, or facades.

High Cohesion

    Group behavior by business capability or technical responsibility.

    Prefer small modules that do one thing well.

    Refactor oversized classes into composed components.

Composition Over Inheritance

    Prefer delegation, aggregation, and strategy injection.

    Keep inheritance hierarchies shallow.

    Avoid deep subclass trees and construction logic embedded in base classes.

    Use inheritance only for true “is-a” relationships with stable contracts.

Control Flow and Dependency Management
Inversion of Control

    Let frameworks or orchestration layers drive execution.

    Do not hardcode control flow when a container, runtime, or pipeline can own it.

    Treat application code as behavior plugged into a larger system.

Dependency Injection

    Pass dependencies in through constructors, parameters, or configuration.

    Avoid creating service dependencies internally when they can be supplied externally.

    Use DI to improve testability, flexibility, and swapability.

Service Locator

    Use sparingly and only when DI is impractical or the runtime model requires it.

    Prefer explicit dependencies in most business code.

    If used, keep the locator isolated so dependency resolution does not leak everywhere.

Hollywood Principle

    Design callbacks, hooks, handlers, and lifecycle methods so the framework calls your code.

    Avoid polling and manual orchestration where event or lifecycle hooks are available.

    Let the platform own the sequence of execution.

Design Pattern Guidance
Strategy Pattern

    Use for interchangeable algorithms or policies.

    Prefer strategy injection over conditional branches or subclass trees.

    Ideal for pricing, routing, validation, selection, and formatting behavior.

Observer Pattern

    Use for event notification and reactive workflows.

    Keep publishers unaware of subscriber implementation details.

    Prefer event streams or domain events for loose coupling.

Template Method Pattern

    Use when a base workflow is stable but some steps vary.

    Keep overridable steps small and clearly documented.

    Avoid overusing template methods when composition is simpler.

Factory Pattern

    Use when object creation is complex, conditional, or environment-dependent.

    Move creation logic out of consumers.

    Prefer factories over scattering constructor logic throughout the codebase.

Componentization Standards
Build Small Components

    Create public, private, and internal components whenever possible.

    Keep each component focused on a single business capability or technical concern.

    Reuse components instead of copying logic into multiple places.

Organize by Responsibility

    Apply SRP, DRY, and SoC to create small reusable units.

    Apply CRP and CCP to group those units into meaningful components.

    Use IoC to keep components loosely coupled and easy to compose.

Component Boundaries

    Expose only what consumers need.

    Hide implementation details behind stable APIs.

    Make internal modules easy to replace without affecting external callers.

Architecture Styles
Event-Driven Architecture

    Use when workflows are naturally asynchronous or distributed.

    Model meaningful domain actions as events.

    Keep event handlers small, idempotent, and observable.

Plugin and Extension Architecture

    Use when behavior needs to be extended without changing core code.

    Define stable extension points and clear contracts.

    Validate plugins and isolate them from core stability risks.

Middleware Pipelines

    Use for request processing, transformation, validation, and cross-cutting concerns.

    Keep middleware composable and ordered.

    Ensure each stage does one thing and passes control onward.

Implementation Rules

    Prefer explicit, readable code over clever abstractions.

    Introduce abstractions only when they reduce duplication or stabilize variation.

    Keep interfaces minimal and focused on the consumer’s needs.

    Remove dead abstractions and unused layers.

    Favor pure functions where practical.

    Make side effects visible and contained.

    Separate domain logic from infrastructure and framework code.

    Use composition to adapt behavior instead of subclassing.

    Document extension points, ownership boundaries, and lifecycle expectations.

Decision Guidelines

Use inheritance only when:

    The relationship is truly stable and semantic.

    The base type represents a real abstraction.

    Overriding behavior remains safe and predictable.

Use composition when:

    You want to vary behavior at runtime.

    You need to avoid subclass explosion.

    You want independent testing and replacement.

Use DI when:

    Dependencies should be testable or swappable.

    Construction should be controlled externally.

    You want explicit, visible dependencies.

Use service locator only when:

    Runtime lookup is unavoidable.

    Framework conventions require it.

    You can keep the usage narrow and contained.

Quality Checklist

Before merging code, confirm:

    Each module has a single clear responsibility.

    No major duplication exists.

    Dependencies are injected rather than created inline.

    Interfaces are small and intention-revealing.

    Inheritance depth is shallow and justified.

    Control flow is owned by the appropriate framework or orchestration layer.

    Events, strategies, factories, or plugins are used where variation exists.

    Components are cohesive, composable, and easy to replace.

Summary

Design for change by keeping code small, focused, and loosely coupled. Prefer composition, stable abstractions, and explicit boundaries over deep inheritance and hidden dependencies. Use patterns like strategy, observer, factory, and middleware to manage variation cleanly and keep the system easy to evolve.
Using these files, we establish how to regulate this repo.  Create a markdown file to locate each file and it's purpose. The intended audience is an LLM AGent which is expected to adjere to the content of these files or files in each directory:

./README-agent.md - this file

# prioritize from general to more specific, overriding as we go down the list
1. ./docs/library/company/
2. ./docs/library/technology/
3. ./docs/library/team/


./docs/library/team/implementation-workflow.md - a workflow used to implement all work in this project
./docs/library/project/lessons-learned.md - (datetime, technology, project discoveries such as defects and solutions or workarounds, etc)
./docs/history/changelog.md - updated on every git commit (datetime, commit, change log entry)
./docs/decisions.md  - (datetime, decisions and impact on project) 
./docs/features.md  - (datetime, commit, features)  

./docs/wip/assignment-agent.md 
./docs/wip/assignment.md
Repository Regulation and File Map

This document tells an LLM agent where to look first, what each file is for, and how to apply rules when files overlap. The rule is: start broad, then let more specific files override earlier guidance.
Priority order

    ./README-agent.md

    ./docs/library/company/

    ./docs/library/technology/

    ./docs/library/team/

Within that structure, more specific documents override more general ones. In practice, team guidance can override technology guidance, which can override company guidance, which can override the root agent README when needed.
File map
Location	Purpose	Notes for the agent
./README-agent.md	Root operating guide for this repository.	Read first. Treat as the default source of truth unless overridden later.
./docs/library/company/	Company-level policies, standards, and constraints.	Use for organization-wide rules that apply across projects and teams.
./docs/library/technology/	Technology-specific standards and conventions.	Use when rules depend on a tool, framework, language, or platform.
./docs/library/team/	Team-specific process, workflows, and execution rules.	Use for implementation workflow, handoffs, and team operating procedures.
./docs/library/team/implementation-workflow.md	Required workflow for implementing work in this project.	Follow this when planning, executing, reviewing, and closing work.
./docs/library/project/lessons-learned.md	Project discoveries, defects, solutions, and workarounds.	Consult this before changing behavior to avoid repeating known issues.
./docs/history/changelog.md	Commit-by-commit change history.	Updated on every git commit; use for recent changes and traceability.
./docs/decisions.md	Architecture and project decisions with impact.	Use to understand why a direction was chosen and what constraints it created.
./docs/features.md	Feature history with datetime and commit references.	Use to identify what exists, when it was added, and related commits.
./docs/wip/assignment-agent.md	Active work instructions for the assignment agent.	Follow for in-progress operational guidance while work is underway.
./docs/wip/assignment.md	Current assignment details and scope.	Use to understand the active task, boundaries, and expected outcome.
How to apply precedence

    Start with README-agent.md for global behavior.

    Apply company rules next.

    Apply technology rules on top of company rules.

    Apply team rules last when they are more specific.

    If two documents conflict, the more specific document wins.

    If a WIP file conflicts with a stable policy file, treat the stable policy as the default unless the WIP file is clearly the current working instruction for the active assignment.

Recommended reading sequence

    ./README-agent.md

    Relevant files under ./docs/library/company/

    Relevant files under ./docs/library/technology/

    Relevant files under ./docs/library/team/

    ./docs/library/team/implementation-workflow.md

    ./docs/decisions.md

    ./docs/features.md

    ./docs/history/changelog.md

    ./docs/library/project/lessons-learned.md

    ./docs/wip/assignment.md

    ./docs/wip/assignment-agent.md

Agent behavior rules

    Treat documentation as executable guidance for behavior, not background reading.

    Prefer the most specific applicable rule.

    Preserve traceability by checking changelog, decisions, and features before making changes.

    Check lessons learned before reintroducing or modifying risky patterns.

    Use WIP files only for the current task context.

    Do not invent rules when the documentation is silent; escalate to the nearest applicable standard.

Operating intent

This repository is governed by layered documentation. The agent should first understand general policy, then narrow into company, technology, and team requirements, and finally consult project history and WIP instructions to execute the current assignment correctly.

If you want, I can turn this into a shorter README-agent.md-style version or a more formal policy document.
Create a short description of how to develop in Python using an isolated environment. Include specific instructions of how to setup.

Use a Python virtual environment to keep each project’s dependencies isolated from your system Python and from other projects. This prevents version conflicts and makes installs reproducible when you share or deploy the project.
Setup

    Open a terminal in your project folder.

    Create the environment:

    bash
    python3 -m venv .venv

    Activate it:

        macOS/Linux:

        bash
        source .venv/bin/activate

        Windows:

        bash
        .venv\Scripts\activate

    Upgrade packaging tools:

    bash
    python -m pip install --upgrade pip

    Install dependencies:

    bash
    pip install <package-name>

    Save them for later:

    bash
    pip freeze > requirements.txt

    Recreate the same environment elsewhere:

    bash
    pip install -r requirements.txt

    When finished, leave the environment:

    bash
    deactivate

Good habits

    Use one virtual environment per project.

    Do not commit the environment directory to version control.

    Keep requirements.txt updated so setup stays reproducible.

    If you are working on a shared system, avoid installing packages globally because that can break other Python software.​

Short version

Create .venv, activate it, install packages inside it, and export dependencies with requirements.txt. That gives you a clean, isolated Python development setup.
Restructure this for an LLM Agent to adhere to for creating and using this environment.
Python Isolated Environment Policy for an LLM Agent

Use a per-project Python virtual environment as the default execution model. The agent should create, activate, install into, and maintain dependencies only within that environment unless the user explicitly requests otherwise.
Agent rules

    Always prefer a project-local environment over global Python installs.

    Create one environment per repository or application.

    Keep the environment directory out of version control.

    Install and run project dependencies only after activation.

    Treat requirements.txt as the reproducible dependency source unless the project uses a different lockfile or package manager.

    Do not mix dependencies from unrelated projects.

    When done, deactivate the environment and leave the workspace clean.

Standard setup workflow

    Create the environment in the project root.

    Activate the environment.

    Upgrade packaging tools inside the environment.

    Install project dependencies.

    Record installed dependencies for reproducibility.

    Run tests and tooling inside the environment.

    Deactivate when finished.

Setup instructions
Create the environment

bash
python3 -m venv .venv

Activate it

    macOS/Linux:

bash
source .venv/bin/activate

    Windows:

bash
.venv\Scripts\activate

Upgrade packaging tools

bash
python -m pip install --upgrade pip

Install dependencies

bash
pip install -r requirements.txt

If the project does not yet have a dependency file, install only the packages required for the task and then record them.
Capture dependencies

bash
pip freeze > requirements.txt

Exit the environment

bash
deactivate

LLM agent behavior

    Before running Python work, confirm the environment is active.

    If the environment is missing, create it instead of using the system interpreter.

    If dependency errors occur, fix them inside the environment rather than globally.

    Prefer pinned or documented dependencies for repeatable runs.

    Never assume tools installed outside the environment are available inside it.

Operational conventions

    Use .venv as the default environment name.

    Keep install steps minimal and explicit.

    Prefer isolated execution for scripts, tests, and package checks.

    Recreate the environment from dependency files when switching machines or starting a fresh workspace.

Minimal agent checklist

    Environment exists.

    Environment is activated.

    Dependencies are installed locally.

    Project files are untouched except for intended changes.

    Dependency records are updated when needed.

    Environment is deactivated after use.
