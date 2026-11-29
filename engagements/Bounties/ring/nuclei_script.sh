#!/bin/sh
# Uses campaign.params. Do not start this while another nuclei scan is running.
set -eu
HERE=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
# shellcheck disable=SC1091
. "$HERE/campaign.params"

if [ "$RATE_LIMIT" -gt "$RATE_CAP" ]; then
  echo "RATE_LIMIT ${RATE_LIMIT} is above the program cap ${RATE_CAP}" >&2
  exit 1
fi

if pgrep -x nuclei >/dev/null 2>&1; then
  echo "nuclei is already running; not starting another" >&2
  exit 1
fi

if [ ! -f "$RING_TARGETS" ]; then
  echo "targets file not found: $RING_TARGETS" >&2
  exit 1
fi

RESUME_ARGS=
if [ -n "${RING_NUCLEI_RESUME:-}" ]; then
  if [ ! -f "$RING_NUCLEI_RESUME" ]; then
    echo "RING_NUCLEI_RESUME is set but not found: $RING_NUCLEI_RESUME" >&2
    exit 1
  fi
  RESUME_ARGS="-resume $RING_NUCLEI_RESUME"
fi

exec nuclei -ni \
  -l "$RING_TARGETS" \
  -H "$UA_HEADER" \
  -rl "$RATE_LIMIT" -c "$CONCURRENCY" -prc "$RING_NUCLEI_PRC" \
  -severity "$RING_NUCLEI_SEVERITY" \
  -eid "$RING_NUCLEI_EID" \
  -etags "$RING_NUCLEI_ETAGS" \
  -ept "$RING_NUCLEI_EPT" \
  -timeout "$TIMEOUT" \
  -retries "$RETRIES" \
  $RESUME_ARGS \
  -stats -si "$RING_NUCLEI_STATS_INTERVAL" \
  -o "$RING_NUCLEI_OUT"
