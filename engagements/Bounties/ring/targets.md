# Live responses from the 2026-11-28 httpx pass, with the required User-Agent.
https://admin.ring.com
https://publicsafety.ring.com
https://ring.com
# 301 to https://publicsafety.ring.com. Included because it answers; do not treat the redirect as a separate app.
https://nw.ring.com

# 404 at /
# https://api.ring.com
# https://fw.ring.com
# https://app.ring.com
# https://billing.ring.com
# https://oauth.ring.com

# Not a live page. HTTP 301s to HTTPS, and HTTPS returns 400 envproxy unknown host.
# http://prd-ring-web-us.prd.rings.solutions
# https://prd-ring-web-us.prd.rings.solutions

# Same host as the HTTPS row above. Scheme-only redirect.
# http://publicsafety.ring.com

# Zone is Amazon's. No child hostname has been checked, so there is no URL to add.
# https://*.blinkforhome.com/
# https://*.immedia-semi.com/
