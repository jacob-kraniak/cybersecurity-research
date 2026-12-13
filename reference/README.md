# Reference Contracts

Reusable, program-agnostic playbooks for authorized bounty / VDP work on JKALI01.

| Contract | Purpose |
|---|---|
| [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md) | Surface-mapping-first methodology, priority vuln classes, Grok Build operating contract |
| [`TOOLING-INVENTORY.md`](./TOOLING-INVENTORY.md) | JKALI01 security tooling by role; bounty-starter path vs explicitly not-in-path; playbook tool equivalents |
| [`AI-ASSISTED-HUNTING.md`](./AI-ASSISTED-HUNTING.md) | Model as a reader/triager of saved JS, scan output, and in-scope source. Hypotheses only. |
| [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md) | Timestamped snapshots, offline dedup and `comm -23` diffs, local SQLite, Burp export hygiene |
| [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md) | QUILL draft skeleton, dispute and disclosure discipline, `HUMAN-REPRODUCED` / `SUBMIT` defaults |
| [`campaign.params`](./campaign.params) | Shared operator identity, campaign paths, and integer scan knobs (`RATE_CAP`, `RATE_LIMIT`, `TIMEOUT`, `RETRIES`, `CONCURRENCY`). Campaign files set program identity and `RATE_CAP`, source this, then add tool-specific flags. |

Offline helpers (local files only; no network, no scanning): [`../tools-scripts/offline/`](../tools-scripts/offline/).

Engagement folders under `engagements/` hold **program-specific** overlays (scope, continuity state, checklists) and link here instead of duplicating these contracts. Raw captures, SQLite databases, and Burp projects stay in those local snapshot folders and never go to public `main`.
