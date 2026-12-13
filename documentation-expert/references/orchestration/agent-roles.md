# Reusable documentation agent roles

Assign a role only when it closes a real coverage or expertise gap. One agent
can cover several responsibilities; one role does not imply a required agent
count. The coordinator defines each exact task using
[task contracts](task-contracts.md).

| Role | Responsibility | Useful output |
| --- | --- | --- |
| Documentation inventory agent | Map relevant docs, titles, navigation, links, generated artifacts, orphan/duplicate candidates. | Inventory with paths and classification confidence. |
| Code investigation agent | Inspect implementation behavior, symbols, routes, configuration, package commands, and tests in an assigned domain. | Verified facts with source paths, symbols, revision, and limits. |
| Contract investigation agent | Inspect API/event/protocol contracts, compatibility, consumers, errors, and versioning. | Contract matrix and code/spec conflicts. |
| Database investigation agent | Inspect schemas, migrations, constraints, policies, data ownership, retention, and invariants. | Evidence map for models and high-risk data guarantees. |
| Operations investigation agent | Inspect deploy/config/observability/runbooks, failure handling, backup/restore, and recovery boundaries. | Safe operational facts and unverified claims. |
| Historical investigation agent | Trace relevant decisions and behavior through bounded Git history/releases. | Revision-scoped timeline with accepted vs proposed material. |
| Technical writing agent | Draft/update an owned document using supplied and independently checkable evidence. | Proposed edits plus claim-to-source notes. |
| Independent review agent | Check a deliverable against raw sources of truth and audience needs. | Required issues, unresolved claims, optional improvements, and checks. |
| Navigation and link audit agent | Check links, anchors, image paths, map entries, orphans, and graph structure. | Reproducible broken-link/nav report. |
| Executable examples validation agent | Validate only approved examples with known effects and controlled dependencies. | Example IDs, method, result, runtime, skipped cases, and risk classification. |

Potential combinations: a small API audit may need one contract investigator who
also checks code; a large monorepo may need separate inventory and domain
investigators; a critical migration may warrant database and independent-review
roles. Choose by dependency graph, expertise, and cost.
