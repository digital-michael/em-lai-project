<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Engineering Best Practices

## Purpose

This document defines engineering standards for building maintainable, testable, and extensible software systems. It emphasizes clear boundaries, low coupling, reusable components, and predictable control flow.

## Core Principles

### SOLID

- **Single Responsibility Principle (SRP):** Each module, class, or component should have one reason to change.
- **Open/Closed Principle (OCP):** Extend behavior without modifying stable code.
- **Liskov Substitution Principle (LSP):** Subtypes must remain substitutable for their base types.
- **Interface Segregation Principle (ISP):** Prefer small, focused interfaces over large, general ones.
- **Dependency Inversion Principle (DIP):** Depend on abstractions, not concrete implementations.


### DRY

- Eliminate duplicated logic, duplicated rules, and duplicated configuration.
- Centralize reusable behavior in shared modules, utilities, or services.
- Prefer a single source of truth for domain rules and validation.


### GRASP

- **High Cohesion:** Keep each class or component narrowly focused.
- **Low Coupling:** Minimize knowledge of other components’ internals.
- **Information Expert:** Put behavior where the data lives.
- **Creator:** Let the component that has the needed context create related objects.
- **Controller:** Use a focused entry point to coordinate application flow.
- **Polymorphism:** Use interchangeable behavior for variant logic.
- **Indirection:** Introduce intermediaries when direct coupling becomes too strong.
- **Pure Fabrication:** Create support objects when they improve cohesion and decoupling.
- **Protected Variations:** Isolate unstable dependencies behind stable abstractions.


## Architectural Standards

### Separation of Concerns

- Split business logic, orchestration, persistence, presentation, and integration concerns.
- Keep validation, transformation, persistence, and side effects in separate layers.
- Avoid mixing domain rules with transport or framework details.


### Loose Coupling

- Depend on interfaces or abstract contracts.
- Avoid direct imports across unrelated layers.
- Keep integrations behind adapters, gateways, or facades.


### High Cohesion

- Group behavior by business capability or technical responsibility.
- Prefer small modules that do one thing well.
- Refactor oversized classes into composed components.


### Composition Over Inheritance

- Prefer delegation, aggregation, and strategy injection.
- Keep inheritance hierarchies shallow.
- Avoid deep subclass trees and construction logic embedded in base classes.
- Use inheritance only for true “is-a” relationships with stable contracts.


## Control Flow and Dependency Management

### Inversion of Control

- Let frameworks or orchestration layers drive execution.
- Do not hardcode control flow when a container, runtime, or pipeline can own it.
- Treat application code as behavior plugged into a larger system.


### Dependency Injection

- Pass dependencies in through constructors, parameters, or configuration.
- Avoid creating service dependencies internally when they can be supplied externally.
- Use DI to improve testability, flexibility, and swapability.


### Service Locator

- Use sparingly and only when DI is impractical or the runtime model requires it.
- Prefer explicit dependencies in most business code.
- If used, keep the locator isolated so dependency resolution does not leak everywhere.


### Hollywood Principle

- Design callbacks, hooks, handlers, and lifecycle methods so the framework calls your code.
- Avoid polling and manual orchestration where event or lifecycle hooks are available.
- Let the platform own the sequence of execution.


## Design Pattern Guidance

### Strategy Pattern

- Use for interchangeable algorithms or policies.
- Prefer strategy injection over conditional branches or subclass trees.
- Ideal for pricing, routing, validation, selection, and formatting behavior.


### Observer Pattern

- Use for event notification and reactive workflows.
- Keep publishers unaware of subscriber implementation details.
- Prefer event streams or domain events for loose coupling.


### Template Method Pattern

- Use when a base workflow is stable but some steps vary.
- Keep overridable steps small and clearly documented.
- Avoid overusing template methods when composition is simpler.


### Factory Pattern

- Use when object creation is complex, conditional, or environment-dependent.
- Move creation logic out of consumers.
- Prefer factories over scattering constructor logic throughout the codebase.


## Componentization Standards

### Build Small Components

- Create public, private, and internal components whenever possible.
- Keep each component focused on a single business capability or technical concern.
- Reuse components instead of copying logic into multiple places.


### Organize by Responsibility

- Apply SRP, DRY, and SoC to create small reusable units.
- Apply CRP and CCP to group those units into meaningful components.
- Use IoC to keep components loosely coupled and easy to compose.


### Component Boundaries

- Expose only what consumers need.
- Hide implementation details behind stable APIs.
- Make internal modules easy to replace without affecting external callers.


## Architecture Styles

### Event-Driven Architecture

- Use when workflows are naturally asynchronous or distributed.
- Model meaningful domain actions as events.
- Keep event handlers small, idempotent, and observable.


### Plugin and Extension Architecture

- Use when behavior needs to be extended without changing core code.
- Define stable extension points and clear contracts.
- Validate plugins and isolate them from core stability risks.


### Middleware Pipelines

- Use for request processing, transformation, validation, and cross-cutting concerns.
- Keep middleware composable and ordered.
- Ensure each stage does one thing and passes control onward.


## Implementation Rules

- Prefer explicit, readable code over clever abstractions.
- Introduce abstractions only when they reduce duplication or stabilize variation.
- Keep interfaces minimal and focused on the consumer’s needs.
- Remove dead abstractions and unused layers.
- Favor pure functions where practical.
- Make side effects visible and contained.
- Separate domain logic from infrastructure and framework code.
- Use composition to adapt behavior instead of subclassing.
- Document extension points, ownership boundaries, and lifecycle expectations.


## Decision Guidelines

Use **inheritance** only when:

- The relationship is truly stable and semantic.
- The base type represents a real abstraction.
- Overriding behavior remains safe and predictable.

Use **composition** when:

- You want to vary behavior at runtime.
- You need to avoid subclass explosion.
- You want independent testing and replacement.

Use **DI** when:

- Dependencies should be testable or swappable.
- Construction should be controlled externally.
- You want explicit, visible dependencies.

Use **service locator** only when:

- Runtime lookup is unavoidable.
- Framework conventions require it.
- You can keep the usage narrow and contained.


## Quality Checklist

Before merging code, confirm:

- Each module has a single clear responsibility.
- No major duplication exists.
- Dependencies are injected rather than created inline.
- Interfaces are small and intention-revealing.
- Inheritance depth is shallow and justified.
- Control flow is owned by the appropriate framework or orchestration layer.
- Events, strategies, factories, or plugins are used where variation exists.
- Components are cohesive, composable, and easy to replace.


## Summary

Design for change by keeping code small, focused, and loosely coupled. Prefer composition, stable abstractions, and explicit boundaries over deep inheritance and hidden dependencies. Use patterns like strategy, observer, factory, and middleware to manage variation cleanly and keep the system easy to evolve.

