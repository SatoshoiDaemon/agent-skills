# Documentation antipatterns catalog

Search by title or tags. A symptom is a reason to investigate, not automatic
proof that a document is wrong. Select the smallest remedy and validate it.

## Documentation duplication

**Tags:** `canonical-source`, `drift`  
**Context:** Multiple pages repeat volatile facts. **Symptoms:** Same endpoint,
default, or contract appears in several independently edited places.
**Consequences:** Contradiction and maintenance burden. **Alternative:** Name a
canonical source, summarize briefly, and link. **Example:** README lists the
auth guide rather than copying token edge cases. **Validate:** Trace repeated
claims and verify one source owns each.

## Stale documentation

**Tags:** `drift`, `lifecycle`  
**Context:** Implementation evolves without doc review. **Symptoms:** Dead
routes, old names, obsolete defaults. **Consequences:** Failed user tasks and
unsafe actions. **Alternative:** Add change triggers, ownership, and scoped
drift checks. **Example:** Removed environment variable remains in deploy guide.
**Validate:** Compare against parser/config/contract at a pinned revision.

## Speculative documentation

**Tags:** `evidence`, `uncertainty`  
**Context:** A feature is planned or inferred. **Symptoms:** Future intent reads
like shipped behavior. **Consequences:** Users build on nonexistent guarantees.
**Alternative:** Label proposals and link accepted decision/roadmap if relevant.
**Example:** “Planned: streaming export; not available in current release.”
**Validate:** Check release state, implementation, tests, and status.

## Documentation by aspiration

**Tags:** `contracts`, `security`  
**Context:** Desired controls are described as enforced. **Symptoms:** “All
requests are authorized” without checking all paths. **Consequences:** False
security and reliability expectations. **Alternative:** Separate intended,
implemented, tested, and guaranteed claims. **Example:** State the policy and
name the routes/tests that enforce it. **Validate:** Inspect call paths and
negative tests.

## README bloat

**Tags:** `README`, `navigation`  
**Context:** Root README accumulates every reference and procedure. **Symptoms:**
Huge first screen, copied setup and operator instructions. **Consequences:**
New readers cannot find purpose and duplicated content drifts. **Alternative:**
Keep purpose, quickstart, essential boundaries, and links to focused docs.
**Example:** Link full deployment runbook rather than embedding it. **Validate:**
Check first-screen discoverability and link destinations.

## Empty documentation hierarchy

**Tags:** `information-architecture`, `Diataxis`  
**Context:** A framework is applied as a folder checklist. **Symptoms:** Empty
or near-empty `guides/`, `reference/`, `tutorials/` directories. **Consequences:**
Navigation overhead without answers. **Alternative:** Build structure from real
content and tasks. **Example:** A small library has README, API reference, and
one example guide. **Validate:** Every nav node has a consumer and owned content.

## Excessive fragmentation

**Tags:** `maintenance`, `navigation`  
**Context:** Small facts are split into many pages. **Symptoms:** Readers must
follow chains for one task; files lack standalone meaning. **Consequences:**
Broken links and high context-switch cost. **Alternative:** Group coherent facts;
split only when audience, lifecycle, owner, or reference lookup benefits.
**Example:** Keep one-page local setup together. **Validate:** Walk the task from
entry point and count meaningful context switches.

## Documentation for every implementation detail

**Tags:** `scope`, `maintenance`  
**Context:** Documentation inventory treated as a symbol checklist. **Symptoms:**
Trivial private helpers have separate pages. **Consequences:** Noise and rapid
staleness. **Alternative:** Document public contracts, non-obvious invariants,
boundaries, failure modes, and decisions with real consumer value. **Example:**
Explain why a transaction boundary matters, not each assignment. **Validate:**
Name the reader task served by each page.

## Unverified examples

**Tags:** `examples`, `safety`  
**Context:** Copyable code is published without validation. **Symptoms:**
Imports/flags fail, output is guessed, environment is implicit. **Consequences:**
Readers waste time or mutate unsafe targets. **Alternative:** Version and validate
safe examples; mark others not verified. **Example:** Syntax-check a shell block,
then run only allowlisted local commands. **Validate:** Record method, timeout,
dependencies, effects, and result.

## Documentation generated from intermediate plans

**Tags:** `requirements`, `evidence`  
**Context:** A design/spec draft is used as current-state documentation after
implementation diverges. **Symptoms:** Plan prose asserted without checking code.
**Consequences:** Documentation describes a system that never shipped.
**Alternative:** Verify final behavior and label accepted intent separately.
**Example:** Reconcile RFC with release contract before updating reference.
**Validate:** Compare plan, merged implementation, tests, and published version.

## Contradictory sources of truth

**Tags:** `authority`, `contracts`  
**Context:** Multiple owners claim authority over a field or behavior.
**Symptoms:** README, spec, and code list different defaults. **Consequences:**
Agents and people choose arbitrarily. **Alternative:** Record authority per
concern and escalate unresolved contract conflicts. **Example:** OpenAPI owns
request shape; tests evidence enforcement; a decision owns rationale.
**Validate:** Trace the claim to its owner and keep mismatches visible.

## Agent context flooding

**Tags:** `agents`, `progressive-loading`  
**Context:** Every agent receives all docs and duplicated instructions.
**Symptoms:** Long prompts with repeated context and stale copied rules.
**Consequences:** Relevant facts are harder to retrieve and token cost rises.
**Alternative:** Semantic index, task-based references, progressive loading.
**Example:** Load the API module and event contract only for an event task.
**Validate:** Measure whether an agent can find the canonical source without
loading unrelated domains; do not optimize tokens at the cost of missing facts.

## Unnecessary subagent delegation

**Tags:** `orchestration`, `cost`  
**Context:** A trivial edit is split into multiple agents. **Symptoms:**
Coordination exceeds the actual investigation. **Consequences:** Latency,
conflicting edits, wasted compute. **Alternative:** One bounded direct pass.
**Example:** A single broken local link needs no inventory team. **Validate:**
Compare expected independent work and verification benefit with coordination
cost before launch.

## Concurrent edits without ownership

**Tags:** `orchestration`, `editing`  
**Context:** Multiple agents modify one shared doc. **Symptoms:** Overwrites,
duplicated paragraphs, contradictory terminology. **Consequences:** Lost work
and unreviewable integration. **Alternative:** Read-only parallel work first;
assign file/section owner and integration strategy for edits. **Example:** One
writer owns API errors section, another owns migration guide. **Validate:**
Inspect shared diff and run link/consistency checks after integration.

## Self-confirming review

**Tags:** `review`, `bias`  
**Context:** Reviewer sees only the author's summary or suspected fix. **Symptoms:**
Reviewer repeats assumptions without opening sources. **Consequences:** Shared
misunderstanding goes undetected. **Alternative:** Give source access and scope,
not the target conclusion. **Example:** Reviewer inspects code and tests for a
runbook claim. **Validate:** Review findings cite raw evidence and category.

## Unverified subagent conclusions

**Tags:** `orchestration`, `evidence`  
**Context:** Coordinator treats another agent's narrative as truth. **Symptoms:**
No paths, revision, or source quote. **Consequences:** Fabricated or stale claims
enter docs. **Alternative:** Require structured evidence and inspect material
sources. **Example:** Confirm a route in registration and auth middleware.
**Validate:** Every important conclusion has a source that supports its exact
scope.
