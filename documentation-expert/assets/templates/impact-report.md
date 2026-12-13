# Documentation impact: [change]

**Base → target revision:** [refs]  
**Changed surfaces:** [files, symbols, contracts]  
**Search boundary:** [packages/docs/ownership maps]

## Confirmed relationships

| Source change | Document | Relationship evidence | Required action |
| --- | --- | --- | --- |
| `openapi/public.json` | `docs/api/reference.md` | Generator manifest maps source to output | Regenerate and review output |

## Possible impacts

| Candidate document | Signal | Why semantic review is needed | Result |
| --- | --- | --- | --- |
| `docs/setup.md` | Mentions changed package name | May refer to a separate user-facing alias | [review result] |

## Reviewed and not affected

| Document | Checked scope | Reason no change is needed |
| --- | --- | --- |
| `docs/security.md` | auth interface and security section | Public security boundary unchanged in this diff |

## Checks and limits

- [commands, revision, unsearched areas, heuristics]
