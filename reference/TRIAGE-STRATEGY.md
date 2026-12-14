# Triage & Hunting Strategy (Reusable Contract)

- **Audience:** Operator (strategy in Bot chat) + Grok Build on JKALI01 for agreed repo and script changes
- **Scope:** Program-agnostic. Engagement folders supply rate limits, required headers/User-Agent, in-scope hosts, and continuity state.
- **Companions:** [`TOOLING-INVENTORY.md`](./TOOLING-INVENTORY.md) for which JKALI01 tools map to each phase; [`AI-ASSISTED-HUNTING.md`](./AI-ASSISTED-HUNTING.md), [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md), and [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md) for reading aids, snapshot hygiene, and QUILL drafts. Offline parsers: [`../tools-scripts/offline/`](../tools-scripts/offline/).

---

## 0. Operating Principles

1. **Honor the engagement scope file first.** Assets, out-of-scope list, rate limits, banned tests, and required headers/User-Agent come from the engagement `SCOPE.md` (or equivalent). Never invent program rules.
2. **Automated mapping only when the program allows it.** If limited scanners are permitted, stay inside the documented rate/header caps. If scanners are banned, mapping is manual/proxy-only.
3. **Surface-mapping-first, not blind fuzzing.** Map the attack surface, fingerprint and cluster it, then deep-dive outliers. Do **not** burn cycles on blind shaped-GET fuzzing until something looks anomalous.
4. **Bot chat owns strategy; Build owns bulk mutations.** Approach, recommendations, and workflow iteration are settled in the operator's Bot chat. Grok Build applies agreed bulk directory mutations and script changes; it may parse Burp MCP and existing artifacts to make those edits accurate, but it is not the source of strategy or hunting recommendations. The operator runs targeted scans on JKALI01 with per-command approval.
5. **No background auto-approve.** Build must not run unattended auto-approve loops that churn tokens with no useful output. Every targeted scan is operator-initiated. Between asks, Build waits; it does not continuously probe.
6. **Lean on Burp MCP when enabled.** Prefer reading Burp scan results and proxy history over re-requesting. Parse what is already captured first.

---

## 1. Methodology: Breadth → Cluster → Targeted Depth

### Phase A — Surface Mapping
- Enumerate endpoints, parameters, and JS-referenced routes across **in-scope** hosts only.
- Parse existing Burp proxy history and site map (MCP) before issuing new requests.
- Harvest from JS bundles: API paths, parameter names, feature flags, host references, auth/token handling hints.
- **Lazy-loaded chunks.** Do not stop at scripts linked from the first HTML response. Route-split bundles (names that show up only after an in-scope page the operator already opened) are part of the map. A chunk name is a lead, not proof the route accepts a request.
- **Archived bundles.** Historical `.js` URLs may be listed from the Wayback CDX API (`https://web.archive.org/cdx/search/cdx`). That query goes to the archive, not the program host. Downloading an archived body is an operator decision under the same scope and rate rules.
- **Source-map checks.** On files already saved, note a `sourceMappingURL` comment. A referenced map is a lead. Fetching it is a request. If the map is already on disk, read it locally.
- Optional structured read prompts for those saved files are in [`AI-ASSISTED-HUNTING.md`](./AI-ASSISTED-HUNTING.md). Model output is a hypothesis list and needs manual verification. Offline extraction: [`../tools-scripts/offline/js_extract.py`](../tools-scripts/offline/js_extract.py).
- Normalize an inventory: host → endpoint → method → params → auth-required? → content-type.
- Any active requests obey the engagement rate limit and required headers/User-Agent.

### Phase B — Fingerprint & Cluster (analysis)
- Group endpoints by framework/stack, response shape, auth boundary, and tenant/object-id patterns. Include JS chunk names from Phase A when they change the group (auth vs admin vs billing).
- Place each host in a **tier** (section 6) before spending depth on it.
- Flag **outliers**: unusual sizes/codes, inconsistent auth across siblings, reflected parameters, verbose errors, enumerable-looking object IDs, CORS/ACAO echoes, redirect parameters, header-handling quirks.
- Map each outlier to a class with the recon-signal table in section 6. The class is a queue label, not a finding.
- Produce a ranked **leads to verify** list (not findings, not submissions). Saved `httpx` JSONL can be ranked offline with [`../tools-scripts/offline/triage_httpx.py`](../tools-scripts/offline/triage_httpx.py). A model may rank saved `ffuf`, `nuclei`, or Burp output under [`AI-ASSISTED-HUNTING.md`](./AI-ASSISTED-HUNTING.md); the operator still decides.

### Phase C — Targeted Deep-Dive (operator, manual on JKALI01)
- Operator picks leads and runs class-specific checks by hand (Burp Repeater/Intruder, multi-account access-control diffing, OAuth flow checks).
- Bot chat helps pick leads and interpret results. Build may prepare request templates, diffs, and inventory updates when asked — and does **not** auto-fire targeted scans or originate the hunting plan.

---

## 2. Priority Vulnerability List (OWASP → CWE/CVSS)

Default ordering for web/API bounty practice. Always re-rank against the engagement’s eligible / non-qualifying classes. Use **Burp Target → Issue Definitions** as a live checklist (leads to verify, never auto-submissions).

| Priority | OWASP | Class | CWE | Typical CVSS band | Where to focus (generic) |
|---|---|---|---|---|---|
| 1 | A01 | Broken Access Control / IDOR | CWE-639, CWE-284 | Medium–High | Multi-account diffing between two owned test accounts on APIs and app backends |
| 2 | A07 | Auth / OAuth flow flaws | CWE-287, CWE-384 | Medium–High | IdP/oauth hosts: redirect_uri, state, PKCE, token scope, session fixation |
| 3 | A10 | SSRF | CWE-918 | Low–Critical | URL / webhook / image-fetch parameters on APIs |
| 4 | A03 | Injection (SQLi / XSS / CRLF) | CWE-89, CWE-79, CWE-93 | Medium–Critical | Reflected/stored inputs, header injection; respect program OOB rules |
| 5 | A05 | Security Misconfiguration (CORS, Web Cache Deception) | CWE-942, CWE-525 | Low–Medium | ACAO reflection with credentials; cacheable authenticated responses |
| 6 | A01 | Open Redirect | CWE-601 | Low–Medium | Redirect/return/next params — verify real impact |
| 7 | A06/A05 | Request Smuggling | CWE-444 | Medium | Front-end / back-end header desync on CDN-fronted hosts |

Skip classes the engagement lists as non-qualifying (commonly: missing headers, TLS best-practice only, missing rate limiting, clickjacking, anonymous/logout CSRF, self-XSS, banner disclosure, theoretical takeover).

---

## 3. Target Prioritization (Beat the Crowd)

Program-agnostic bias for where effort pays off:

1. **Business logic + multi-account access control** — scanners miss it; many hunters skip it. Anchor on A01/IDOR between two owned test accounts.
2. **Operator-unique surfaces** — hardware, companion apps, local lab assets, or other access most remote-only hunters lack. Prefer these when the program scopes them and payouts justify it.
3. **Newest / recently-added assets** — lower duplicate density than flagship front doors.
4. **Niche / non-flagship hosts with real function** over marketing/brand pages.

Engagement overlays may re-order these (e.g., device Low payout vs web Low payout).

---

## 4. Continuity State (engagement-owned)

Proxy-history progress, host queues, WHOIS gates, and blocked prerequisites live in the **engagement** triage overlay (for example `engagements/Bounties/<program>/TRIAGE-STRATEGY.md`), not in this shared contract. Work resumes from that overlay.

---

## 5. Grok Build Operating Contract

Platform split: the operator's Bot chat owns strategy, feedback, and recommendations. Grok Build is for bulk directory mutations and script changes once that approach is settled. The operator runs targeted commands on JKALI01 with per-command approval.

### Bot chat owns
- Approach, workflow iteration, and hunting recommendations.
- Review of scan output and advice on which leads to pursue.
- Changes to this contract and other methodology docs.

### Build does (when instructed; after the approach is settled)
- Bulk directory mutations and script/wrapper changes in the repo.
- Campaign param, target-list, and engagement-note updates as agreed.
- Parse Burp proxy history and scan results via MCP, or other existing artifacts, when that parsing is needed to make the agreed edits accurate.
- Any Build-issued requests obey engagement rate limits and required headers/User-Agent.

### Operator runs manually on JKALI01 (Build hands these off)
- Targeted deep scans (tuned Repeater/Intruder, class-specific checks).
- Authenticated multi-account access-control testing.
- Device / companion-app traffic capture when in scope.
- Any decision to submit a report.

### Hard rules
- **Build is not the source of strategy.** Do not invent a new hunting plan or override a settled approach because a ruleset in this repo is more specific. If the two conflict, stop and ask.
- **No background auto-approve** and no unattended probing loops.
- **No third-party OOB** unless the engagement explicitly allows it; prefer operator-owned self-hosted infrastructure when OOB is required.
- **No PoC/exploit code in public `main`.** Strategy and leads only on public branches.
- **Scope is law.** Only hosts/assets in the engagement scope file.
- **No submission without human reproduction** and explicit operator approval.
- **HUMAN-REPRODUCED** defaults no; **SUBMIT** defaults no (draft-only only after the operator states reproduction). Never mark a draft `ready-to-file`. Draft shape: [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md).

---

## 6. Asset Tiers and Recon Signals

Recon picks the class. Do not start from a favorite bug and go looking for it on the front door. Tiers and the table below are queue labels for the operator. They are not findings and not permission to scan.

This section paraphrases [Recon-Driven Hunting](https://bugbounty.info/Methodology/Recon-Driven-Hunting). The rows are ours and stay inside the priority list in section 2.

### Tiers

| Tier | What it looks like in saved recon | Next step |
|---|---|---|
| **1** | Stack or UI that does not match the primary app; admin, auth, or staging in the host or title; an unusual HTTP port already observed on an in-scope host | Operator deep-dive, inside scope, rate limits, and banned-test rules |
| **2** | Authenticated APIs, mobile or companion backends, large client-side route tables | Manual comparison with two accounts the operator owns |
| **3** | Static, CDN, or marketing content | Short look for an upload or an odd header, then deprioritize |

Tier 3 does not get a long session. Tier 1 is where a later time box yields. See section 7.

### Recon signal → class to verify

| Signal in saved recon (not a finding) | Class to queue | Constraint |
|---|---|---|
| Framework, server header, or UI era differs from the primary app | Misconfiguration (A05) | Confirm ownership and scope before any new request |
| `admin`, `auth`, or `staging` on an in-scope host or title | Broken access control (A01), authentication (A07) | Owned test accounts only |
| API or GraphQL path present only in a saved JS bundle | Broken access control (A01) on that route | Missing auth is a hypothesis until two owned accounts are compared |
| Status code or response size is an outlier versus sibling hosts | Misconfiguration or verbose error (A05) | Read the saved response. No blind fuzzing |
| Redirect, return, or next parameter name in saved JS | Open redirect (A01) | Confirm real impact before any draft |
| URL-shaped parameter name (webhook, image, fetch) on an in-scope API | SSRF (A10) | Only if the program allows the class. Operator-owned infrastructure only. No third-party callback service |

Skip any class the engagement lists as non-qualifying (section 2).

---

## 7. Snapshots, Time Boxes, and Scope Reading

### Snapshot deltas

Each operator run gets a timestamped folder under the engagement `snapshots/` directory. Diff the new line-based file against the previous one (added and removed) with [`../tools-scripts/offline/snapshot_diff.sh`](../tools-scripts/offline/snapshot_diff.sh) after the normalize rules in [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md). A new name is a lead for the operator. Build may run that offline diff on files already saved. Build does not schedule the next run.

### Session time boxes

Paraphrased from [Time-Boxed Hunting](https://bugbounty.info/Methodology/Time-Boxing). The operator writes this down before opening the proxy:

1. Which in-scope asset.
2. Which class question (not "find bugs").
3. A stop time.

A tier-3 asset with no anomaly gets left. A tier-1 lead that recon already flagged is the exception: stay on that question, then write the result down even when it is quiet. Notes live in the engagement overlay (section 4), including sessions that produced nothing. Build does not run the session and does not keep probing between asks.

### Scope-reading checklist

Read the engagement scope file like a contract before any request. Paraphrased from [Scoping](https://bugbounty.info/Methodology/Scoping) and [Reading Scope](https://bugbounty.info/Programs/Selection/Reading-Scope).

- [ ] In-scope assets, explicit exclusions, and excluded vulnerability classes
- [ ] Automation and rate rules, and whether a scanner is banned
- [ ] Safe-harbor language (explicit commitment, or absent — absence changes the operator's risk, it does not get filled in by this repo)
- [ ] Reward table versus testing permission (a class can be reportable and still unpaid)
- [ ] Wildcard meaning: nested names are not the apex, not a different registrable domain, and not a third party that merely sits on the name
- [ ] Third-party products, social engineering, availability tests, and real-user data: out unless the scope file affirmatively allows them
- [ ] Owned accounts only; no access to someone else's data, even to illustrate impact
- [ ] Ambiguous host: ask the program, or treat it as out. Do not probe it to decide

Record a program's clarification in the engagement overlay. If this checklist and a settled Bot-chat approach disagree, stop and ask (section 5).

---

## Facts / Inferences / Assumptions / Unknowns (template)

Engagement overlays fill these for each campaign. Shared defaults:

- **FACTS:** Methodology and Build contract above; tooling map in `TOOLING-INVENTORY.md`; reading aids, snapshot rules, and draft rules in `AI-ASSISTED-HUNTING.md`, `DATA-MANAGEMENT.md`, and `REPORTING-GUIDE.md`.
- **INFERENCES:** Multi-account access control and operator-unique surfaces usually yield the best signal-to-noise.
- **ASSUMPTIONS:** Burp MCP remains available when the operator enables it; engagement `SCOPE.md` is current.
- **UNKNOWNS:** Per-program rate limits, required headers, asset lists — always read the engagement overlay.
