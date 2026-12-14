# Recon Data Management (Reusable Contract)

- **Audience:** Operator (strategy in Bot chat) + Grok Build for agreed repo and script changes
- **Scope:** Program-agnostic. How to store, deduplicate, and diff recon the operator already ran. Offline helpers only; no new scanning.
- **Companions:** [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md), [`TOOLING-INVENTORY.md`](./TOOLING-INVENTORY.md), [`../tools-scripts/offline/`](../tools-scripts/offline/)

This note paraphrases public methodology from [Data Management](https://bugbounty.info/Recon/Data-Management), [Monitoring](https://bugbounty.info/Recon/Monitoring), and [Burp Suite](https://bugbounty.info/Tooling/Burp-Suite/). The wording here is ours. It does not add a scheduler, a webhook, or any callback channel.

---

## Why snapshots exist

Flat files are enough for one pass. They fail when the operator needs "what is new since the last run" or "which hosts shared a stack." Keep each pass as a timestamped snapshot, diff it, and optionally index it in a local database. Detection of change is the point. A new name is a lead, not a finding.

Build may run the offline diff and loader on files the operator saved. Build does not schedule recon and does not run it in the background. No background auto-approve.

---

## Timestamped snapshot layout

Engagement snapshots already live under `engagements/Bounties/<program>/snapshots/` (see `reference/campaign.params`). That tree is gitignored except its README. Use one folder per operator run:

```text
engagements/Bounties/<program>/snapshots/
  2026-12-13T1600Z/
    subs.txt          # one hostname per line
    httpx.jsonl       # one JSON object per line, from the operator's httpx run
    urls.txt
    js/               # .js files already saved; optional
  latest -> 2026-12-13T1600Z/   # local symlink only; do not commit it
```

`latest` lets a later offline command point at the newest folder without embedding the date. The symlink stays on the operator machine.

Do not put program hosts, tokens, or raw bodies in `reference/`. Engagement overlays hold continuity. Raw captures stay in the snapshot folder.

---

## Offline deduplication

Normalize line-based host lists **before** a diff, so formatting does not look like a new asset:

1. Lowercase.
2. Strip trailing dots (`host.example.` and `host.example` are the same name).
3. Drop blank lines and comment lines.
4. **Wildcard sinkhole filter.** If more than 10 distinct names in the same run resolve to one IP, treat that IP as a wildcard or sinkhole response and drop those names from the live set. The threshold is a count of names, not a claim that the IP is hostile. [`httpx_to_sqlite.py`](../tools-scripts/offline/httpx_to_sqlite.py) applies this on load (`--wildcard-ip-threshold`, default 10).

Exact-string diffs without this pass will report noise. Over-dropping (threshold too low) hides real hosts. The operator picks the threshold for the run; the default is the starting point.

---

## Delta diffing

Compare two saved, normalized, line-based files. Added names are in the new file only. Removed names are in the old file only.

[`snapshot_diff.sh`](../tools-scripts/offline/snapshot_diff.sh) is a `comm -23` wrapper. It sorts unique lines and prints both directions. It does not contact a network.

```text
tools-scripts/offline/snapshot_diff.sh \
  snapshots/2026-12-01T1600Z/subs.txt \
  snapshots/2026-12-13T1600Z/subs.txt
```

The same idea applies to any line-based artifact the operator saved (URL lists, port lines). A non-empty added set is a queue for the operator to read. It is not authorization to probe.

There is no cron, no chat webhook, and no always-on monitor in this contract. Continuous alerting would be an unattended recon loop. The operator chooses when to take the next snapshot and when to diff it.

---

## Optional local SQLite

Use SQLite when the operator wants cross-run questions (new names since a timestamp, last status per URL). One file on the operator machine is enough. Do not use a shared server database for this.

Normative DDL: [`../tools-scripts/offline/schema.sql`](../tools-scripts/offline/schema.sql). The loader [`httpx_to_sqlite.py`](../tools-scripts/offline/httpx_to_sqlite.py) applies that file. Tables:

| Table | Role | Key columns |
|---|---|---|
| `programs` | One row per engagement label | `name` (unique), `platform`, `added_at` |
| `subdomains` | Normalized host, first and last time seen | `program_id`, `subdomain`, `first_seen`, `last_seen`, `is_live`, `resolved_ip` |
| `http_services` | One row per URL on that host | `subdomain_id`, `url`, `status_code`, `title`, `tech`, `content_length`, `first_seen`, `last_seen` |

`first_seen` does not move when the same host is loaded again. `last_seen` does. `--new-since-hours N` prints rows whose `first_seen` falls inside that window. That query is the delta. It reads the local file only.

The database file stays next to the snapshots. It is gitignored (`*.sqlite`, `*.sqlite3`, `*.db` under `engagements/` and `research-logs/`).

---

## Burp Logger++ exports and color notes

Burp is the system of record for traffic the operator already captured. Logger++ (when the operator has it installed) is the filter and export view over that history: status, regex, and a CSV download. Prefer exporting a CSV and reading it offline over replaying requests.

Use HTTP-history colors as labels, not as severity decisions:

| Color role | Meaning |
|---|---|
| Lead | Worth a manual look. Not reproduced. |
| Evidence | The operator has reproduced the behavior and saved the matching request. |

Add a short comment with the class name (access control, auth, and so on). Those notes make a later draft faster. They do not change `HUMAN-REPRODUCED` or `SUBMIT`. See [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md).

---

## What never goes to public `main`

All of the following stay local and offline:

- Raw captures (proxy history, `httpx` JSONL, `ffuf` / `nuclei` output, response bodies)
- SQLite databases produced by the loader
- Burp project files and Logger++ CSV exports
- Screenshot folders, screen recordings, and cookie or lock files from a browser profile

Public `main` gets this contract, the offline helper source, and redacted engagement notes the operator has agreed to publish. Snapshot bodies, scanner resume directories, and browser profile files are not notes. `.gitignore` covers the runtime names that have already shown up by accident (`nuclei` followed by digits, `scoped_dir*`, `SingletonCookie`, `SingletonLock`, `SingletonSocket`).

---

## Sources

- [Data Management](https://bugbounty.info/Recon/Data-Management) — timestamped run folders, SQLite for cross-run HTTP and host records, normalize-and-sinkhole dedup.
- [Monitoring](https://bugbounty.info/Recon/Monitoring) — diff the new run against the previous one with `comm -23`. This contract keeps that diff manual.
- [Burp Suite](https://bugbounty.info/Tooling/Burp-Suite/) — Logger++ CSV export, and color plus comments on history items that later support a report.
