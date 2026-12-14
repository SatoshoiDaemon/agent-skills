---
name: modular-and-scalable-infrastructure
description: Passively guide architecture, infrastructure, and modularization decisions toward the simplest design that fits current evidence and remains cheap to change. Avoid speculative scalability and premature abstractions.
metadata:
  short-description: Choose simple architecture that stays cheap to change
---

# Modular and scalable infrastructure

Apply this skill automatically to architecture, infrastructure, deployment, modularization, integration, data-flow, and scalability decisions. It is a judgment framework, not a mandate to add infrastructure. The goal is:

> Optimize for the simplest architecture that is easy to understand today and cheap to change tomorrow.

Build for the complexity that exists today while keeping plausible future complexity reasonably affordable. Do not build tomorrow's infrastructure today.

## Evidence before architecture

Before proposing a component, service, queue, cache, database, abstraction, or deployment change, inspect:

- current traffic, data volume, latency, failure, and operational measurements;
- project size, team size, ownership, release frequency, and operational capability;
- actual product domains, consumers, boundaries, and integration contracts;
- existing code, schema, migrations, tests, deployment, monitoring, and configuration;
- the concrete problem, its frequency, severity, and current workaround;
- constraints that make the simple design fail.

Do not use hypothetical consumers, future teams, imagined scale, generic industry fashion, or “this scales better” as the primary justification. If evidence is missing, state the uncertainty and choose the smallest reversible step that produces useful evidence.

## Decision criteria

Evaluate candidate designs in this order:

### 1. Fit to current scale

Match the solution to the actual workload, criticality, team, and change rate. A single process, modular monolith, direct database access through a clear service, synchronous call, or local storage may be the correct architecture. Scale a component when a measured bottleneck or concrete reliability requirement demands it.

### 2. Operational simplicity

Prefer fewer moving parts, services, queues, databases, deployment units, states, credentials, dashboards, runbooks, and specialized skills when they satisfy the requirement. Count permanent costs:

- deployment and version coordination;
- observability and alerting;
- retries, ordering, deduplication, and dead-letter handling;
- failure modes and recovery procedures;
- local development and test environments;
- security, access, secrets, networking, and backups;
- on-call and upgrade burden.

Complexity must earn its place by solving a concrete problem.

### 3. Legibility over premature abstraction

Prefer clear, explicit code over generic layers that hide control flow. Small, intentional duplication can be better than an abstraction that has no stable concept or second real implementation. Create an abstraction when there is a real boundary, a stable repeated behavior, a meaningful policy, or a concrete need to isolate change—not merely because a future variation is imaginable.

Avoid turning a direct flow into:

```text
route → handler → controller → manager → service → repository → adapter
```

when:

```text
route → service → database
```

is clear, testable, and correct. Do not create interfaces with one implementation, registries, factories, service locators, plugin systems, generic repositories, or universal orchestrators without a current boundary that benefits from them.

### 4. Localized extensibility

Ask:

> If a reasonable variation appears tomorrow, how many independent parts must change?

The goal is not zero changes. The goal is a small, understandable impact radius concentrated in the owning domain. Keep cohesive responsibilities together and separate real boundaries. Do not split code merely to reduce line count or create a distributed system prematurely.

### 5. Reversibility

Prefer decisions that can be replaced without rewriting the product:

- a module can become a service later;
- a synchronous operation can gain a queue later;
- a storage implementation can gain an interface when a second implementation appears;
- a local cache can be introduced after repeated expensive reads are measured.

Do not pay the permanent cost of the future option before it is needed. Preserve clean boundaries, explicit contracts, migrations, and tests so the later change is feasible.

### 6. Scale the observed bottleneck

Add a mechanism because its problem exists:

- cache because a measured read is expensive or repeatedly requested;
- queue because work is materially asynchronous, slow, retryable, or independently scalable;
- read replica because the database is an observed read bottleneck and consistency permits it;
- separate service because isolation, ownership, deployment, security, or reliability requires it;
- partitioning/sharding because data or workload has crossed a demonstrated limit;
- rate limits/backpressure because traffic or resource consumption needs control.

Do not add these because they are fashionable or because they might scale better someday.

## Explicit anti-patterns

Do not introduce any of these solely for hypothetical future needs:

- microservices or service meshes;
- Kubernetes or an orchestration platform;
- event buses, CQRS, event sourcing, or distributed sagas;
- multiple databases, replicas, queues, or caches;
- plugin architectures, generic extension points, or dynamic registries;
- repository patterns, factories, managers, coordinators, or adapters with no real boundary;
- generic DTO/schema renderers or universal configuration frameworks;
- asynchronous processing where synchronous processing is adequate;
- retries, fallbacks, dual writes, dual reads, aliases, or compatibility wrappers without a real failure/consumer requirement.

These tools are not forbidden. They require evidence, a named problem, an operating owner, an explicit cost assessment, and a reason the simpler design fails.

## Good foundations that are cheap now

Avoiding overengineering does not mean writing disposable code. Invest in low-cost foundations that reduce future change cost:

- clear names and canonical domain vocabulary;
- cohesive modules with explicit responsibilities;
- real domain boundaries and ownership;
- small public interfaces and stable contracts;
- centralized configuration with one canonical name per setting;
- explicit schemas, constraints, and organized migrations;
- consistent error handling and security checks;
- tests for important contracts, state transitions, and failure behavior;
- structured logs and basic observability proportional to the system;
- documentation of invariants and non-obvious decisions.

Do not confuse a clean modular monolith with a tightly coupled monolith. A small system can keep modules such as:

```text
orders/
  service
  repository
  schema
  routes
  tests
```

It does not need `OrderServiceInterface`, `OrderServiceFactory`, `OrderEventBus`, `OrderCommandHandler`, `OrderRepositoryInterface`, and multiple adapters merely because another implementation might exist later. Conversely, do not place queries, validation, authorization, domain rules, and HTTP serialization in a single 700-line handler under the label of simplicity.

## Changeability and impact radius

Treat changeability as a design property. For every proposed change, identify:

- the owning domain and module;
- the public/internal contract being changed;
- direct consumers and data dependencies;
- the number of files, services, deployments, and migrations affected;
- which parts should remain unchanged;
- the rollback or replacement path;
- the test that proves the boundary.

Prefer designs where a feature variation changes the owning module, its focused tests, and a small number of explicit consumers. If a small variation requires edits across unrelated domains, reduce coupling before adding infrastructure.

## Decision heuristic

Before adding architectural complexity, answer:

1. What current problem does this solve?
2. What evidence proves the problem matters?
3. Where exactly does the simple solution fail?
4. What permanent operational, cognitive, security, and financial cost does this add?
5. Is the change reversible, and who will operate it?
6. Is migration from the simple design genuinely difficult, or merely inconvenient?
7. Can the complexity be localized behind a real domain boundary?

If there is no relevant current problem and migration later is reasonable, choose the simple solution. If the simple solution creates a concrete safety, correctness, scale, or recovery risk, document that reason and add only the smallest mechanism that addresses it.

## Working with tradeoffs

Do not optimize simplicity by removing necessary correctness or security. Keep concrete safeguards such as authentication, authorization, validation, transactions, idempotency, server-side payment confirmation, audit evidence, ownership isolation, backups, and migrations when the domain requires them.

Do not optimize future flexibility by adding abstractions that obscure the current system. A direct implementation with a clear seam is often more extensible than a generalized framework. Make the seam explicit in names, modules, contracts, and tests.

When options are close, prefer the one with:

- fewer operational states;
- fewer external dependencies;
- fewer deployment units;
- fewer implicit contracts;
- smaller failure surface;
- clearer ownership;
- easier local testing;
- simpler rollback or replacement.

Record the decision and tradeoff when it materially affects architecture, operations, domains, data, security, or future maintenance. Do not create a formal decision document for every local implementation choice.

## Completion gate

Before finalizing an architectural or infrastructure change, verify:

- the concrete current problem and evidence are explicit;
- the simplest viable design was considered;
- every added component has a current responsibility and owner;
- operational costs, failure modes, security, observability, and testing are addressed;
- change impact is localized and boundaries are clear;
- future replacement does not require preserving speculative abstractions;
- no anti-pattern was added merely for hypothetical scale;
- real bottlenecks, not imagined ones, justify caches, queues, replicas, services, or distributed mechanisms;
- documentation and tests describe the final architecture.
