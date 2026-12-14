#!/usr/bin/env python3
"""Rank hosts in a saved httpx JSONL file. Reads a local file only.

Does not open sockets, scan, or generate payloads. Every row is a
triage lead, not a finding.

Score (higher is more worth a human look):
  +4  status 401 or 403
  +3  status 500-599
  +1  status 200
  +3  each distinct keyword in {admin, api, auth, staging}
      found in the URL, title, or host
  +3  interesting tech (jenkins, grafana, kibana, tomcat, weblogic,
      spring, wordpress, drupal, django, rails, laravel, keycloak,
      graphql) in the tech list or webserver field
  +3  response-size outlier, when at least four lengths are present:
      length >= max(4 * median, median + 1000), or
      median >= 200 and length <= median / 10
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from typing import Any

KEYWORDS = ("admin", "api", "auth", "staging")
INTERESTING_TECH = (
    "jenkins",
    "grafana",
    "kibana",
    "tomcat",
    "weblogic",
    "spring",
    "wordpress",
    "drupal",
    "django",
    "rails",
    "laravel",
    "keycloak",
    "graphql",
)


def _first(record: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in record and record[key] not in (None, ""):
            return record[key]
    return None


def _as_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if re.fullmatch(r"-?\d+", text):
            return int(text)
    return None


def _keywords(text: str) -> list[str]:
    found: list[str] = []
    lowered = text.lower()
    for word in KEYWORDS:
        if re.search(rf"(?<![a-z0-9]){word}", lowered):
            found.append(word)
    return found


def _tech_names(record: dict[str, Any]) -> list[str]:
    names: list[str] = []
    tech = _first(record, "tech", "technologies")
    if isinstance(tech, str):
        names.append(tech)
    elif isinstance(tech, list):
        names.extend(str(item) for item in tech)
    server = _first(record, "webserver", "webServer", "server")
    if server:
        names.append(str(server))
    return names


def _host(record: dict[str, Any]) -> str:
    host = _first(record, "host", "input")
    if isinstance(host, str) and host.strip():
        return host.strip().lower().rstrip(".")
    url = _first(record, "url")
    if isinstance(url, str) and "://" in url:
        return url.split("://", 1)[1].split("/", 1)[0].lower().rstrip(".")
    return ""


def load_jsonl(path: str) -> tuple[list[dict[str, Any]], int]:
    rows: list[dict[str, Any]] = []
    bad = 0
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line_no, line in enumerate(handle, 1):
            text = line.strip()
            if not text:
                continue
            try:
                record = json.loads(text)
            except json.JSONDecodeError:
                bad += 1
                print(f"triage_httpx.py: skip line {line_no}: invalid JSON", file=sys.stderr)
                continue
            if not isinstance(record, dict):
                bad += 1
                print(f"triage_httpx.py: skip line {line_no}: not an object", file=sys.stderr)
                continue
            rows.append(record)
    return rows, bad


def _median_length(rows: list[dict[str, Any]]) -> float | None:
    lengths: list[int] = []
    for record in rows:
        length = _as_int(_first(record, "content_length", "content-length", "contentLength"))
        if length is not None and length >= 0:
            lengths.append(length)
    if len(lengths) < 4:
        return None
    return float(statistics.median(lengths))


def _is_outlier(length: int | None, median: float | None) -> bool:
    if length is None or median is None:
        return False
    high = max(4 * median, median + 1000)
    if length >= high:
        return True
    return median >= 200 and length <= median / 10


def score_record(record: dict[str, Any], median: float | None) -> dict[str, Any]:
    url = str(_first(record, "url") or "")
    title = str(_first(record, "title") or "")
    host = _host(record)
    status = _as_int(_first(record, "status_code", "status-code", "statusCode", "status"))
    length = _as_int(_first(record, "content_length", "content-length", "contentLength"))
    tech = _tech_names(record)

    signals: list[str] = []
    score = 0

    if status in (401, 403):
        score += 4
        signals.append(f"status:{status}")
    elif status is not None and 500 <= status <= 599:
        score += 3
        signals.append(f"status:{status}")
    elif status == 200:
        score += 1
        signals.append("status:200")

    for word in _keywords(" ".join((url, title, host))):
        score += 3
        signals.append(word)

    tech_blob = " ".join(tech).lower()
    interesting = [name for name in INTERESTING_TECH if name in tech_blob]
    if interesting:
        score += 3
        signals.append("tech:" + ",".join(interesting))

    if _is_outlier(length, median):
        score += 3
        signals.append("size-outlier")

    return {
        "score": score,
        "status": status,
        "host": host,
        "url": url,
        "title": title,
        "tech": tech,
        "content_length": length,
        "signals": signals,
    }


def format_table(ranked: list[dict[str, Any]]) -> str:
    header = f"{'score':>5}  {'status':>6}  {'host':<40}  signals"
    lines = [header, "-" * len(header)]
    for row in ranked:
        status = "" if row["status"] is None else str(row["status"])
        signals = ",".join(row["signals"]) if row["signals"] else "-"
        lines.append(f"{row['score']:>5}  {status:>6}  {row['host']:<40}  {signals}")
    if len(ranked) == 0:
        lines.append("(no rows)")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Rank hosts in a local httpx JSONL file by triage signal. "
            "Offline: reads the file you pass and makes no network calls. "
            "Output is a lead list, not findings."
        )
    )
    parser.add_argument("jsonl", help="Path to a local httpx JSONL file")
    parser.add_argument("--json", action="store_true", help="Write a JSON array instead of a table")
    parser.add_argument("--top", type=int, default=0, help="Keep only the first N rows (0 = all)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.top < 0:
        print("triage_httpx.py: --top must be >= 0", file=sys.stderr)
        return 2
    try:
        records, _bad = load_jsonl(args.jsonl)
    except OSError as exc:
        print(f"triage_httpx.py: {exc}", file=sys.stderr)
        return 1

    median = _median_length(records)
    ranked = [score_record(record, median) for record in records]
    ranked.sort(key=lambda row: (-row["score"], row["host"], row["url"]))
    if args.top:
        ranked = ranked[: args.top]

    if args.json:
        json.dump(ranked, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(format_table(ranked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
