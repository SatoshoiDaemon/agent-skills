# Complexity and trade-offs

Use this reference for architecture, technology selection, refactoring, dependency choices, and complexity reduction. It helps compare options; it does not replace domain-specific architecture or security review.

## Count total complexity

Separate **essential complexity** imposed by the domain or requirements from **accidental complexity** introduced by the chosen design. Consider code and concepts, but also deployment, operations, support, data migration, failure recovery, security boundaries, dependency upkeep, and user workflow. A short implementation can hide more work in operations or a third-party system.

For each proposed component or abstraction, name the requirement or measured pain it serves, the property it provides, and its ongoing costs. Prefer native and existing capabilities when they meet the need. Reimplement a tool only when a concrete constraint or requirement defeats available alternatives.

## YAGNI with a boundary

Do not implement speculative future features or generality that adds current cost without a present requirement or demonstrated option value. A future need explicitly established by the user, policy, contract, or roadmap is a real constraint and may justify preparation. Also account for the cost of future change: a small enabling refactor or a stable seam can be valuable if it improves malleability without building unused product behavior. Do not use YAGNI to excuse brittle code, ignored requirements, or a known expensive migration.

## Compare options

For each viable alternative, assess:

- Functional fit and explicit requirements.
- Initial, operating, maintenance, and transition costs.
- Failure modes, observability, recovery, and security properties.
- External dependency and exit costs.
- Reversibility and the cost of deferring a choice.
- Benefits that are evidenced versus speculative.
- Opportunity cost: which more valuable work would this choice displace?

An external dependency can reduce complexity when its reliability, license, security posture, compatibility, and lifecycle fit the use case. It can add complexity when it creates operational obligations, failure modes, or lock-in out of proportion to the problem. Evaluate actual context rather than using blanket rules.

## Architecture review prompts

- What current requirement, observed bottleneck, failure, or operational need motivates this design?
- Is a simpler existing mechanism sufficient?
- What complexity is removed, and what is merely moved?
- What new component boundaries, deployments, state, retries, or coordination does it add?
- Which future requirement is confirmed, and which is imagined?
- What smallest measurable step would establish whether the additional architecture pays for itself?

Retain complexity that is justified by function, reliability, security, scale, maintainability, or a real future constraint. Reduce only the part whose cost exceeds its evidenced benefit.
