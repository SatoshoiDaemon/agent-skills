# Decisions, proposals, migrations, and release communication

## ADRs

**Use when:** a consequential choice changes structure, public contracts,
dependencies, security properties, reliability, or long-term maintenance.

**Suggested structure:** stable title/ID; status and date; context and forces;
decision in explicit language; non-goals; alternatives and reasons; positive,
negative, and neutral consequences; enforcement/validation; affected domains;
links to implementation, tests, migrations, and related decisions.

**Example decision sentence:** “We will store provider confirmation IDs with
the payment record so retries can be correlated without trusting the browser
redirect.”

**Quality:** one record captures one decision; distinguish proposal from
acceptance; retain superseded records with a successor link; write rationale
for a future maintainer. **Avoid:** recording every implementation choice,
retrofitting an unapproved rationale, or treating an ADR as current proof of
implementation. **Validate:** confirm status/owner, compare to code/contracts,
check links, and ensure a changed decision updates the lifecycle marker.

## RFCs and design proposals

**Use when:** a choice requires review before commitment or coordinates multiple
teams/domains.

**Suggested structure:** problem, goals and non-goals, constraints, current
state/evidence, proposal, alternatives, interfaces and migration, security and
operational impacts, open questions, reviewers/decision owner, decision record
and status.

**Example:** an RFC for replacing a message broker includes a proposed delivery
contract, consumer migration sequence, measured failure modes, and an explicit
decision owner/date. Mark any unmeasured claims as hypotheses.

**Quality:** separate facts from assumptions and unresolved choices; solicit
the right owners; specify decision process and when comments close. **Avoid:**
presenting a proposal as accepted behavior or using a large RFC for a reversible
local implementation choice. **Validate:** trace accepted outcomes into an ADR,
contract, implementation, and follow-up work; archive superseded drafts clearly.

## Migration and upgrade guides

**Use when:** users must move between incompatible or behaviorally different
versions, data models, providers, or operational modes.

**Suggested structure:** supported source/target versions; why/change summary;
preconditions; compatibility window; backup and impact; ordered steps; code/data
changes; expected output; verification; rollback/forward recovery; deprecation
and removal date/condition; support route.

**Example step:** “Before upgrading 2.x to 3.x, export the mapping table, run
`app migrate --dry-run` against a copy, and confirm the reported unmapped rows
are zero.” Only publish a command and threshold after checking the tool.

**Quality:** steps are complete and ordered; state data loss/downtime/security
effects; distinguish reversible steps from irreversible transitions; include
compatibility matrix only when verified. **Avoid:** presenting rollback as
available when the migration is irreversible or unsupported. **Validate:** run
on disposable data or staging; test old/new clients and migrations; compare the
guide to release code and migration files; record tool versions and outcome.

## Release notes

**Use when:** consumers need to understand a shipped version's change, impact,
upgrade steps, or deprecation.

**Suggested structure:** product/version/date; user-impacting additions,
behavior changes, fixes, security notes, deprecations/breaking changes; affected
audiences; action/upgrade; known issues; links to full docs.

**Example entry:** “Changed: API v3 returns `202` while export is queued. Action:
poll the returned operation URL; see the export guide.” Use only for behavior in
the released version.

**Quality:** only released changes; explain practical impact instead of commit
messages; link a fix to supported migration information. **Avoid:** unverified
roadmap promises, internal-only noise, or calling an incomplete feature
released. **Validate:** compare against tagged release/merged changelog source,
check version/date and links, and verify follow-up guidance.

## Changelogs

**Use when:** a project keeps a persistent, navigable history of user-relevant
changes.

**Suggested structure:** newest version/date first; concise grouped changes;
breaking changes and migrations clearly called out; references to releases or
commits when useful.

**Example:** `## 2.4.0 — 2026-11-02` followed by `Added`, `Changed`, and
`Fixed` entries that describe consumer-visible results rather than raw commit
subjects.

**Quality:** consistent categories and chronological scope; distinguish released
from unreleased changes; keep entries understandable without commit history.
**Avoid:** duplicating generated release notes or appending raw commits with no
consumer relevance. **Validate:** compare entries to tags and release
automation; check ordering, links, and version labels.
