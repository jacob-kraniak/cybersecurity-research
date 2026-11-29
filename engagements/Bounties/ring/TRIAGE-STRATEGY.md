# Ring Campaign — Triage Overlay

- **Case ID:** BB-2026-1126-01
- **Program:** [Ring & BlinkForHome on HackerOne](https://hackerone.com/ring)
- **Shared contract (methodology, priority list, Build operating contract):** [`../../../reference/TRIAGE-STRATEGY.md`](../../../reference/TRIAGE-STRATEGY.md)
- **Shared tooling map:** [`../../../reference/TOOLING-INVENTORY.md`](../../../reference/TOOLING-INVENTORY.md)
- **Authoritative scope:** `SCOPE.md`
- **Pre-flight:** `TESTING-CHECKLIST.md`
- **Asset enumeration (PDCP 2026-11-28 ET):** [`research-logs/ASSET-ENUMERATION.md`](research-logs/ASSET-ENUMERATION.md)
- **Aligned:** 2026-11-26 (ET); continuity refreshed 2026-11-28 (ET)

This file holds **Ring-specific** continuity and prioritization only. Do not duplicate the shared methodology here.

---

## Program caps (from `SCOPE.md`)

- Limited automated scanners **allowed** at **<= 5 req/s** per service with the required `User-Agent: RingResearcher_<h1username>` on **all** traffic.
- Recommended conservative working cap for Build mapping: **2 req/s**.
- No third-party OOB / blind-XSS hosts (self-hosted only; third-party = reward forfeiture).
- Test accounts: `<h1username>@wearehackerone.com`.

Because scanners are explicitly allowed within those caps, breadth-first automated mapping under the shared Phase A contract is in-policy — Build should not be overly timid on mapping, and must still obey the caps and UA.

---

## Ring priority bias (extends shared §3)

1. Business logic + multi-account access control (two `@wearehackerone.com` accounts) on API/app/billing surfaces.
2. **Hardware / companion-app advantage:** operator-owned Ring/Blink devices → companion-app ↔ API traffic and device endpoints most remote-only hunters cannot reach. Device Low payout is higher than web Low (see `SCOPE.md` reward table). Use `waydroid` + Burp per the shared tooling map when exercising mobile packages.
3. Newest / niche hosts (e.g. `publicsafety.ring.com`, `admin.ring.com` SPA) over flagship front doors that return non-app shells.
4. Eligible classes only — skip non-qualifying items listed in `SCOPE.md`.

---

## Current continuity (asset map)

Full host table, stack notes, and next actions: [`research-logs/ASSET-ENUMERATION.md`](research-logs/ASSET-ENUMERATION.md) (PDCP free discovery, retrieved 2026-11-28 ET).

<<<<<<< Updated upstream
### Nuclei shortlist (next targeted pass on JKALI01)

1. `https://admin.ring.com` — 200 SPA; strongest unauthenticated outlier
2. `https://publicsafety.ring.com` — 200; niche "Neighbors Verified"
3. `https://nw.ring.com` — 301 → publicsafety; follow redirect, do not blast the 301 alone

### Queue summary

- **Unauthenticated priority:** admin → publicsafety/nw (manual + shortlist nuclei)
- **Auth / path discovery (after two test accounts):** `api.ring.com`, `fw.ring.com`, `app.ring.com`, `billing.ring.com`, `oauth.ring.com` (root often 404 — not bulk nuclei on `/`)
- **Retest locally with required UA:** `ring.com` (PDCP saw 406; likely UA/content negotiation)
- **Later:** `prd-ring-web-us.prd.rings.solutions` (400; host-header/SNI sensitive — not first nuclei pass)
- **Out of scope file — leave alone:** `static.ring.com`, `chatbot.rc3.ring.com`
- **WHOIS/RDAP before any request:** `*.blinkforhome.com`, `*.immedia-semi.com`
=======
- **Mapped:** `ring.com`, `oauth.ring.com`
- **Queued (order):** `app.ring.com` → `api.ring.com` → `billing.ring.com`, then `admin.ring.com` / `nw.ring.com` / `fw.ring.com` / `publicsafety.ring.com` / `prd-ring-web-us.prd.rings.solutions`
- **Out of scope file — leave alone:** `static.ring.com`, `chatbot.rc3.ring.com` (also excluded by employee-communication / support-chat rules)
- **WHOIS 2026-11-28:** `blinkforhome.com` and `immedia-semi.com` are both registered to Amazon Technologies, Inc. (MarkMonitor, Route 53). No child names yet. Do not send HTTP to a child until that name is checked. See `research-logs/2026-11-28-blink-immedia-whois.md`.
<<<<<<< Updated upstream
>>>>>>> Stashed changes
=======
>>>>>>> Stashed changes
- **Blocked pending prerequisite:** authenticated access-control / IDOR waits on **two** `@wearehackerone.com` test accounts

PDCP cloud already probed these hosts for discovery screenshots; further active scanning stays on JKALI01 under UA + rate caps.

---

## Build reminder for this engagement

Follow shared [`TRIAGE-STRATEGY.md`](../../../reference/TRIAGE-STRATEGY.md) §5. Ring-specific: parse Burp MCP first; map under <=5 req/s + required UA; hand targeted scans to the operator; **no background auto-approve**. Prefer the ASSET-ENUMERATION shortlist over re-mapping known 404 roots.
