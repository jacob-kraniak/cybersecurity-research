# Reporting Guide (Reusable Contract)

- **Audience:** QUILL for draft prose; the operator for reproduction and any submission decision
- **Scope:** Program-agnostic skeleton for a draft. Not a submission. Not permission to test.
- **Companions:** [`TRIAGE-STRATEGY.md`](./TRIAGE-STRATEGY.md) §5, [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md)

QUILL is the report-drafting role (see the bounty-pilot ledger). QUILL writes the draft from notes the operator already recorded. QUILL does not run tools, does not reproduce a bug, and does not file.

This note paraphrases public methodology from [Report Writing](https://bugbounty.info/Reporting/Report-Writing), [Impact Statements](https://bugbounty.info/Reporting/Impact-Statements), and [Dispute Handling](https://bugbounty.info/Methodology/Dispute-Handling). The wording here is ours. It contains no payload, bypass, or proof-of-concept template.

---

## Standing rule

These defaults do not move unless the operator says so, in writing, for a specific draft:

| Field | Default | Who may change it |
|---|---|---|
| `HUMAN-REPRODUCED` | `no` | The operator, only after they have reproduced the behavior themselves |
| `SUBMIT` | `no` | The operator, only for a named submission they approve |
| Draft status | notes only | May move to `draft-only` **only after** human reproduction |

Never mark a draft `ready-to-file`. There is no status in this contract that means "send it." Filing is an operator action outside the repo.

A model rewrite of sentences does not count as reproduction.

---

## Draft skeleton

Use this outline for QUILL drafts. Keep program names and asset identifiers to what the engagement scope file already allows in the repo. No secrets, cookies, tokens, or raw production data.

### 1. Summary

Two sentences. First: what is wrong and where, in the program's language. Second: the business effect **if** the operator's notes support it. If it is not reproduced, the second sentence says the impact is unverified.

### 2. Scope verification

- Asset, as listed in the engagement scope file.
- Exclusion checked (vulnerability class, automation rule, third-party host, data-handling rule).
- If the asset is only "probably" in scope, stop. Ask. Do not write the rest of the draft as if scope were settled.

### 3. Impact

Programs pay for risk reduction, not for a class name. Write the effect in business terms the notes actually support:

- Whose data, if any (and only data from accounts the operator owns, described by type).
- What access would change (a person can see or change something they should not).
- Whether that is one account or many, and why the notes support that.
- Money or availability only when the program accepts that class and the operator recorded it.

Do not upgrade a technical observation into account takeover, a legal breach, or a regulatory filing unless the notes show that effect. Naming a regulation is appropriate only when the data type matches; do not bolt it on for emphasis.

Weak impact restates the mechanism ("script runs", "the id changes"). Stronger impact says who is affected and what they lose, without inventing a chain the operator did not walk.

### 4. Reproduction

Numbered steps, one action per step, taken from the operator's record. Exact URLs and account roles the operator used. Owned test accounts only.

If `HUMAN-REPRODUCED` is `no`, this section is the single line `Not reproduced.` Do not invent steps, inputs, or a demonstration sequence.

### 5. Remediation

One or two sentences: the control that should hold on the server (authorization on the object, encoding at output, rejecting a client-supplied trust decision). Do not include bypass notes or exploit hardening.

### 6. Evidence checklist

All of these stay on the operator machine. None of them are committed to public `main`.

- [ ] Burp project saved locally for any non-trivial flow
- [ ] Raw request and response saved as text, separate from the project file
- [ ] Screen recording of the operator's own reproduction when the flow has several steps (short, with the proxy visible). Skip if there is nothing reproduced.
- [ ] Test-account data only. No one else's personal data, even to "prove" impact.
- [ ] Timestamp of the operator's reproduction, in UTC, written in the draft notes

Logger++ CSV exports and history colors are scratch labels for leads versus evidence. See [`DATA-MANAGEMENT.md`](./DATA-MANAGEMENT.md). A color is not reproduction.

---

## Disputes

A closed report is sometimes wrong. Most disputes fail because the reply gives the triager no factual path to reopen. One calm correction is the whole job. QUILL may draft that correction. The operator decides whether it is sent.

Before drafting a dispute:

- Re-read the scope file. If the class or the host is excluded, accept the close. Do not argue.
- If the objection is "cannot reproduce," the draft asks the operator for a recording and the saved request/response. It does not argue.
- If the objection is "by design," the draft states which user can reach which other user's resource, and asks whether the scope file documents that as intended. It does not insult the decision.
- If the objection is "duplicate," the draft asks for the earlier report's time. If ours is later, stop.

Impact clarification uses four sentences, in this order: what the operator's account started with, what the behavior added, the business effect, and who is affected. Repeat the mechanics only if the close shows they were missed.

Platform mediation (where a program offers it) is the operator's decision after one clear reply and a rejection. QUILL does not request mediation, does not send follow-ups, and does not threaten disclosure.

Walk away when the disagreement is subjective severity, when the program already answered the factual point, or when the policy excludes the class.

Tone: factual, short, no comparison to other programs' payouts, no attack on the triager. Reputation with the program is part of the work.

---

## Responsible disclosure

- Unresolved details stay off public `main`, off public branches that are not drafts, and out of chat channels that are not the program.
- Do not publish to force a response.
- Do not discuss an open report in public.
- Safe-harbor language in the scope file is what the operator relied on. A draft must not recommend testing that the scope file forbids.
- The operator files, or does not file. `SUBMIT` stays `no` until that explicit approval.

---

## Sources

- [Report Writing](https://bugbounty.info/Reporting/Report-Writing) — summary, reproduction, evidence, and a calm dispute reply.
- [Impact Statements](https://bugbounty.info/Reporting/Impact-Statements) — business effect rather than a restatement of the mechanism.
- [Dispute Handling](https://bugbounty.info/Methodology/Dispute-Handling) — one evidence-based clarification, then stop; mediation is rare and deliberate.
