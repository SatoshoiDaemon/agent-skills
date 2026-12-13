# Independent review

Use a different reviewer when documentation is extensive, externally consumed,
security-, payment-, migration-, recovery-, or contract-critical, or based on
complex investigation. The expected value is catching a material error or
omission; estimate that against context, runtime, and coordination cost.

Give the reviewer direct access to the same relevant code, contracts, tests,
decisions, configuration, and docs as the author. Provide the requested scope
and audience. Do not give only the author's summary, suspected issue, or desired
conclusion; doing so invites self-confirmation. The reviewer may receive a
change list to locate the artifact but should derive factual conclusions from
the sources.

Check:

- factual claims and source authority;
- public contracts, compatibility, examples, commands, and schemas;
- security boundaries, invariants, failure/recovery conditions, and material
  omissions;
- terminology, versioning, audience/task fit, navigation, and internal
  contradictions;
- distinction among current, historical, proposed, tested, and inferred claims.

Each finding must include location, direct evidence, impact, and a category:
required correction, unresolved, optional improvement, or style preference.
Resolve demonstrable errors and investigate unresolved authority issues. The
author/coordinator decides what to change and revalidates the result. Usually
one independent pass suffices; do not create indefinite review loops. A new
review is justified when substantial fixes change the evidence or a new source
appears, not merely to seek unanimous approval.
