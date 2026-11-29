# blinkforhome.com and immedia-semi.com — zone WHOIS

- **When:** 2026-11-28 15:26 EST
- **Commands:** `whois blinkforhome.com`, `whois immedia-semi.com`, `dig NS blinkforhome.com`, `dig NS immedia-semi.com`, then `whois -h whois.markmonitor.com immedia-semi.com`
- **Scope rows:** `https://*.blinkforhome.com/*`, `https://*.immedia-semi.com/*`
- **Passive Amass the same day:** `amass enum -d blinkforhome.com -d immedia-semi.com` printed only those two apex names. Session log `/tmp/ring-amass/session-9a4c59ee-1a19-438b-8b94-2bdcceae4dc2.log` is 0 bytes. Data-source credentials in that run were unset.

## Evidence

### blinkforhome.com

- Registry domain ID `1863911906_DOMAIN_COM-VRSN`. Created 2014-06-23. Registry expiry 2027-06-23. Updated 2026-04-30.
- Registrar: MarkMonitor Inc. (IANA 292).
- Registrant organization: Amazon Technologies, Inc. Registrant name: Hostmaster, Amazon Legal Dept. Registrant email: `hostmaster@amazon.com`.
- Name servers: `ns-63.awsdns-07.com`, `ns-704.awsdns-24.net`, `ns-1500.awsdns-59.org`, `ns-1712.awsdns-22.co.uk`.
- `dig NS` returned those four names. DNSSEC unsigned. Status: `clientDeleteProhibited`, `clientTransferProhibited`, `clientUpdateProhibited`.

### immedia-semi.com

- Registry domain ID `1415864730_DOMAIN_COM-VRSN`. Created 2008-03-06. Registry expiry 2027-03-06. The registry record's updated date is 2026-01-31. The MarkMonitor record's updated date is 2026-04-13.
- Registrar: MarkMonitor Inc. (IANA 292), from `whois -h whois.markmonitor.com immedia-semi.com`.
- Registrant organization: Amazon Technologies, Inc. Registrant name: Hostmaster, Amazon Legal Dept. Registrant email: `hostmaster@amazon.com`.
- Name servers: `ns-302.awsdns-37.com`, `ns-709.awsdns-24.net`, `ns-1522.awsdns-62.org`, `ns-1542.awsdns-00.co.uk`. MarkMonitor says the name-server set last changed 2021-03-02.
- `dig NS` returned those four names. DNSSEC unsigned. Same three client-prohibited status values as Blink.

## Inference

- `blinkforhome.com` is an Amazon Technologies zone on Route 53. That confirms the registrant of the zone. It does not by itself clear a child hostname for HTTP. A child can still point at a third party.
- `immedia-semi.com` has the same registrant organization, registrar, and DNS host type as `blinkforhome.com`. The two updated dates differ because one is the registry record and the other is MarkMonitor's record.

## Not a finding

- Do not request the `awsdns-*` name servers. They are AWS DNS infrastructure.
- No child name from this pass is added to an HTTP target list.
- Empty Amass output is not evidence that either zone has no subdomains.
