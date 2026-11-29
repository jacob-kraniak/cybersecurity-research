# Reference Contracts

Reusable, program-agnostic playbooks for authorized bounty / VDP work on JKALI01.

| Contract | Purpose |
|---|---|
| [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md) | Surface-mapping-first methodology, priority vuln classes, Grok Build operating contract |
| [`TOOLING-INVENTORY.md`](./TOOLING-INVENTORY.md) | JKALI01 security tooling by role; bounty-starter path vs explicitly not-in-path |
| [`campaign.params`](./campaign.params) | Shared operator identity, campaign paths, and integer scan knobs (`RATE_CAP`, `RATE_LIMIT`, `TIMEOUT`, `RETRIES`, `CONCURRENCY`). Campaign files set program identity and `RATE_CAP`, source this, then add tool-specific flags. |

Engagement folders under `engagements/` hold **program-specific** overlays (scope, continuity state, checklists) and link here instead of duplicating these contracts.
