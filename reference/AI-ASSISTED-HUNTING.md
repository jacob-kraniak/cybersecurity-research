# AI-Assisted Hunting (Reusable Contract)

- **Audience:** Operator (strategy in Bot chat) + Grok Build for agreed repo and script changes
- **Scope:** Program-agnostic. How to use a model as a reader of material the operator already has. Not a scanner, not an exploiter, and not a source of submissions.
- **Companions:** [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md), [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md), [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md), [`../tools-scripts/offline/`](../tools-scripts/offline/)

This note paraphrases public methodology from [AI-Assisted Hunting](https://bugbounty.info/Tooling/AI-Assisted/) and [JavaScript Analysis](https://bugbounty.info/Recon/JavaScript-Analysis). The wording here is ours.

---

## Core principle

AI is a reader and triager. It is not a vulnerability scanner and it does not exploit anything.

Every model output is a **list of hypotheses**. A hypothesis is unverified until the operator checks it by hand against in-scope material. Hallucinated paths, misread minified code, and invented parameters are expected. Nothing a model writes is a finding, a proof, or a submission.

Bot chat may run these prompts on artifacts the operator pastes or points at. Build may edit the offline parsers in this repo when asked. Neither one scans a target, and neither one files a report. The operator runs any command that touches a program host, with per-command approval. There is no background auto-approve.

---

## Workflows

### JS bundle analysis

Minified bundles are hard to read and often name routes the UI does not show. Use a model to index a file the operator already saved. Then verify.

What to collect, before any prompt:

- Script URLs already present in Burp history or a local directory of saved `.js` files. Prefer that history over new requests.
- **Lazy-loaded chunks.** Modern apps split code by route. A chunk whose name shows up only after an in-scope page the operator already opened (auth, admin, billing, and similar labels) is a lead about what that bundle might contain. The filename is not proof the route is reachable.
- **Archived JS from the Wayback CDX API.** A query to the public CDX index (`https://web.archive.org/cdx/search/cdx`) asks the archive for historical URLs. It does not contact the program host. Downloading an archived body is a separate operator decision and still has to follow the program's rules.
- **Source-map checks.** On files already on disk, look for a `sourceMappingURL` comment. A referenced `.map` is a lead: it may point at original names and comments. Fetching that URL is a request. It counts against rate limits and scope the same way any other request does. If a map is already saved, read it locally. Do not treat a comment as permission to crawl.

Offline path and parameter extraction from saved files is [`../tools-scripts/offline/js_extract.py`](../tools-scripts/offline/js_extract.py). Its output is marked unverified and redacts high-entropy token-like strings by default.

Give the model **one saved file at a time**. Ask for three lists, and nothing else:

1. **Endpoints** — paths and any HTTP method the file actually shows. Absolute, relative, and hardcoded hosts, each tied to a short quote from the file.
2. **Auth and client-side gates** — where a token is stored or checked, and any privileged route that appears to be hidden only in the client. Label these as gates to test with accounts the operator owns, not as bypasses.
3. **Source-to-sink review** — candidate flows from untrusted input (URL, location, or a message event) into a browser API that builds markup or executes a string. Name the source expression, the sink expression, and the region. Do not supply an input that would exercise the flow.

Prompt skeleton (copy into Bot chat; fill in the file the operator provided):

```text
Read this saved JavaScript file. List hypotheses only.
1. Endpoints: path, method if present, and the snippet that shows it.
2. Auth or client-side gates: where a check would not, by itself, stop a direct request. Say what the operator should compare with two owned test accounts.
3. Source-to-sink: untrusted input that reaches a browser API that interprets markup or runs a string. Source, sink, and region only.
Skip library code. If unsure, say so. Label every line UNVERIFIED.
Do not invent paths. Do not write payloads, bypass steps, or exploit code.
```

What a useful list looks like: hidden API paths, a staging host baked into config, a feature-flag name, an admin route that the UI never links. Each line still needs a manual check.

### Triage of saved `ffuf`, `nuclei`, and Burp output

After the operator runs an allowed scan, a model can rank the saved output so a person does not read every row first.

Feed a local export (JSONL, text, or a Burp / Logger++ CSV). Ask for `lead` vs `noise`, the class to verify, and which field justified the rank. The rank is a reading aid. It is wrong often enough that the operator makes the call. Offline host ranking of saved `httpx` JSONL is [`../tools-scripts/offline/triage_httpx.py`](../tools-scripts/offline/triage_httpx.py); the model does not replace that script or the operator's review.

Prompt skeleton:

```text
Here is saved output from an operator-run ffuf, nuclei, or Burp export.
Rank each row as lead or noise.
For each lead: vulnerability class to verify, and the field you used.
Do not mark anything confirmed. Do not propose payloads, bypasses, or scan commands.
```

Build may parse an export the operator already saved when a repo edit needs that parse. Build does not launch `ffuf`, `nuclei`, or Burp.

### Source review when source is in scope

When the program includes source, or the operator already has an in-scope repository on disk, a model can walk specific files. Point it at one file or one function. Do not paste a whole tree and treat the answer as a review.

Prompt skeleton:

```text
This source is in scope for a read. List security hypotheses for the file I name.
Cover access-control assumptions, trust of client-supplied fields, and injection risks you can point at in the file.
For each: location, class, why it might matter to the business, and what the operator should re-read or compare across two owned accounts.
Label every line UNVERIFIED. Do not write exploit code or a proof-of-concept.
```

Quality drops when the prompt covers more code than the model can actually cite. Follow a hypothesis into the next file only after the operator agrees that file is in scope.

---

## Where AI does not help

Do not use a model for any of the following. If a prompt drifts here, stop.

| Area | Why it stays manual |
|---|---|
| **Automated exploitation** | A model does not reliably turn "this class might apply" into a working, safe demonstration. That work is the operator's, and only when the program allows the class. This repo does not store exploit code or payload templates. |
| **Novel classes** | The model restates patterns it already knows. A new bug class comes from the operator's reading of this application, not from a general prompt. |
| **Live interactive auth and business logic** | Login flows, multi-step state, and race-prone business rules need a person at the proxy. The model cannot watch the session or decide the next request. |
| **Unattended recon** | A model with a shell that picks the next command is out of policy. It hallucinates flags, misreads output, and will probe when nobody is watching. The operator runs targeted commands on JKALI01. Between asks, Build waits. No background auto-approve. |

Drafting prose for a report is allowed only under [`REPORTING-GUIDE.md`](./REPORTING-GUIDE.md). A cleaner paragraph is still a draft. `HUMAN-REPRODUCED` stays `no` and `SUBMIT` stays `no`.

---

## Local operating rule

Agent setups that chain discovery tools (subdomain tools, live HTTP probes, template scanners) are not part of this contract, even as an experiment. The settled split is in [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md) §5: Bot chat owns strategy, Build applies agreed repo and script changes, the operator runs scans.

---

## Sources

- [AI-Assisted Hunting](https://bugbounty.info/Tooling/AI-Assisted/) — model as a reader; hypotheses, not findings; limits on exploitation, novel classes, and live testing.
- [JavaScript Analysis](https://bugbounty.info/Recon/JavaScript-Analysis) — lazy-loaded chunks, source maps, and reading bundles for routes and API paths.
