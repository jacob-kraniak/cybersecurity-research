# Ring Asset Enumeration — PDCP Discovery Pass

- **Case ID:** BB-2026-1126-01
- **Retrieved-at:** 2026-11-28 (ET)
- **Source:** ProjectDiscovery Cloud Platform (free discovery export; F12 JSON — free tier blocked JSON download)
- **Engagement:** `engagements/Bounties/ring/`
- **Authoritative scope:** `../SCOPE.md`
- **Shared triage contract:** [`../../../../reference/TRIAGE-STRATEGY.md`](../../../../reference/TRIAGE-STRATEGY.md)

## Policy note

PDCP cloud already probed these hosts for discovery screenshots. Keep further active scanning on **JKALI01** with the required `User-Agent: RingResearcher_<h1username>` and **<= 5 req/s** (recommend **2 req/s**). No third-party OOB. Scope is law — do not touch hosts absent from `SCOPE.md` (including `static.ring.com` and `chatbot.rc3.ring.com`).

This log is enumeration / triage guidance only. Not findings. Not a submission.

---

## Host table

| Host | Status | CDN / stack | Notes | Next action |
|------|--------|-------------|-------|-------------|
| admin.ring.com | 200 | CloudFront+S3; AngularJS, Bootstrap, Highcharts, jQuery, Lodash, Moment.js | Real SPA; strongest unauthenticated outlier | Manual + nuclei shortlist; authenticated AC later |
| publicsafety.ring.com | 200 | CloudFront+S3; title "Neighbors Verified" | Niche surface | Manual + nuclei shortlist |
| nw.ring.com | 301 → publicsafety.ring.com | nginx/1.22.1 | Alias | Follow redirect; don't nuclei-blast the 301 alone |
| api.ring.com | 404 root | Amazon ELB; CNAME clientsapigw*.gws.ring.amazon.dev | API GW shell | Authenticated Burp + path discovery; not bulk nuclei on / |
| fw.ring.com | 404 root | Amazon ELB; CNAME ringapigw*.gws.ring.amazon.dev | API GW shell | Same as api |
| app.ring.com | 404 root | AWS; CNAME prdw-*-envproxy-use1.prd.rings.solutions | Env proxy | Auth Burp / path discovery |
| billing.ring.com | 404 root | awselb/2.0 | | Auth Burp |
| oauth.ring.com | 404 root | Cloudflare | | Auth OAuth flow in Burp |
| ring.com | 406 | AWS + HSTS | Likely UA/content negotiation | Retest with RingResearcher UA locally; low nuclei priority |
| prd-ring-web-us.prd.rings.solutions | 400 | CNAME prdw-*-appproxy-use1.prd.rings.solutions | Host-header/SNI sensitive | Later; not first nuclei pass |

---

## Nuclei shortlist (3)

Run only after UA + rate caps are set on JKALI01. Prefer safe templates; treat hits as **leads to verify**, not submissions.

1. `https://admin.ring.com`
2. `https://publicsafety.ring.com`
3. `https://nw.ring.com` (follow redirect to publicsafety; do not blast the bare 301)

---

## Build / operator next actions

| Priority | Action | Owner |
|---|---|---|
| 1 | Manual browse + Burp map of `admin.ring.com` SPA (JS routes, API calls, auth gates) | Operator (+ Build parse of Burp history) |
| 2 | Manual + nuclei shortlist on admin / publicsafety / nw | Operator (targeted); Build prepares template shortlist only — no background auto-approve |
| 3 | Retest `ring.com` root with required RingResearcher UA | Operator on JKALI01 |
| 4 | Authenticated path discovery on `api` / `fw` / `app` / `billing` / `oauth` | Operator — blocked until two `@wearehackerone.com` accounts exist |
| 5 | `prd-ring-web-us.prd.rings.solutions` host-header/SNI checks | Later pass |

---

## Facts / Inferences / Assumptions / Unknowns

- **FACTS:** PDCP free discovery returned the statuses/stacks in the table above (retrieved 2026-11-28 ET). `admin` and `publicsafety` returned 200 with CloudFront+S3 SPAs. `nw` 301s to publicsafety. Several API/app hosts return 404 at `/`.
- **INFERENCES:** `admin.ring.com` is the strongest unauthenticated Phase-C candidate. Root 404s on API GW shells mean path discovery / auth is required before nuclei value.
- **ASSUMPTIONS:** Local JKALI01 requests with the required UA may change `ring.com` 406 behavior. Engagement `SCOPE.md` still governs eligibility.
- **UNKNOWNS:** Full authenticated route maps; whether PDCP screenshot HTML differs from UA-tagged local responses; Blink/immedia wildcards still need WHOIS/RDAP before any request.
