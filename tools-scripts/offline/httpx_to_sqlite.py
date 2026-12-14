#!/usr/bin/env python3
"""Load a saved httpx JSONL file into a local SQLite database.

Offline only: no sockets, no scanning. The database file stays on this
machine and must not be committed (see reference/DATA-MANAGEMENT.md).

Hosts are lowercased and trailing dots are stripped. If more than
--wildcard-ip-threshold distinct names in this file share one resolved
IP, those names are skipped as a wildcard sinkhole.

--new-since-hours prints rows whose first_seen is inside the window.
first_seen does not move when the same URL is loaded again.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cutoff_iso(hours: int) -> str:
    moment = datetime.now(timezone.utc) - timedelta(hours=hours)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _first(record: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in record and record[key] not in (None, ""):
            return record[key]
    return None


def normalize_host(value: str) -> str:
    host = value.strip().lower().rstrip(".")
    if not host:
        return ""
    if host.startswith("["):
        end = host.find("]")
        return host[: end + 1] if end != -1 else host
    if host.count(":") == 1:
        name, port = host.rsplit(":", 1)
        if port.isdigit():
            return name.rstrip(".")
    return host


def host_of(record: dict[str, Any]) -> str:
    raw = _first(record, "host", "input")
    if isinstance(raw, str) and raw.strip():
        return normalize_host(raw.split("/")[0])
    url = _first(record, "url")
    if isinstance(url, str) and "://" in url:
        hostport = url.split("://", 1)[1].split("/", 1)[0]
        return normalize_host(hostport)
    return ""


def resolved_ip(record: dict[str, Any]) -> str | None:
    direct = _first(record, "host_ip", "host-ip", "ip")
    if isinstance(direct, str) and direct.strip():
        return direct.strip()
    addresses = record.get("a")
    if isinstance(addresses, str) and addresses.strip():
        return addresses.strip()
    if isinstance(addresses, list):
        for item in addresses:
            if isinstance(item, str) and item.strip():
                return item.strip()
    return None


def as_int(value: Any) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        return int(value.strip())
    return None


def tech_json(record: dict[str, Any]) -> str:
    tech = _first(record, "tech", "technologies")
    if tech is None:
        server = _first(record, "webserver", "webServer")
        return json.dumps([server] if server else [])
    if isinstance(tech, list):
        return json.dumps([str(item) for item in tech])
    return json.dumps([str(tech)])


def load_records(path: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line_no, line in enumerate(handle, 1):
            text = line.strip()
            if not text:
                continue
            try:
                record = json.loads(text)
            except json.JSONDecodeError:
                print(f"httpx_to_sqlite.py: skip line {line_no}: invalid JSON", file=sys.stderr)
                continue
            if isinstance(record, dict):
                rows.append(record)
            else:
                print(f"httpx_to_sqlite.py: skip line {line_no}: not an object", file=sys.stderr)
    return rows


def sinkhole_ips(records: list[dict[str, Any]], threshold: int) -> set[str]:
    names_by_ip: dict[str, set[str]] = defaultdict(set)
    for record in records:
        host = host_of(record)
        ip = resolved_ip(record)
        if host and ip:
            names_by_ip[ip].add(host)
    return {ip for ip, names in names_by_ip.items() if len(names) > threshold}


def connect(db_path: str, schema: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    script = schema.read_text(encoding="utf-8")
    conn.executescript(script)
    return conn


def program_id(conn: sqlite3.Connection, name: str, platform: str | None) -> int:
    conn.execute(
        """
        INSERT INTO programs (name, platform)
        VALUES (?, ?)
        ON CONFLICT(name) DO UPDATE SET
            platform = COALESCE(excluded.platform, programs.platform)
        """,
        (name, platform),
    )
    row = conn.execute("SELECT id FROM programs WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise RuntimeError(f"program row missing after insert: {name}")
    return int(row["id"])


def load_into(
    conn: sqlite3.Connection,
    program: int,
    records: list[dict[str, Any]],
    threshold: int,
) -> tuple[int, int, int]:
    blocked = sinkhole_ips(records, threshold)
    now = utc_now()
    inserted_http = 0
    hosts: set[str] = set()
    skipped = 0

    for record in records:
        host = host_of(record)
        ip = resolved_ip(record)
        if not host:
            skipped += 1
            continue
        if ip and ip in blocked:
            skipped += 1
            continue

        url = _first(record, "url")
        url_text = str(url).strip() if isinstance(url, str) else ""
        status = as_int(_first(record, "status_code", "status-code", "statusCode", "status"))
        title = _first(record, "title")
        title_text = str(title) if title is not None else ""
        length = as_int(_first(record, "content_length", "content-length", "contentLength"))
        live = 1 if status is not None and status > 0 else 0

        conn.execute(
            """
            INSERT INTO subdomains (
                program_id, subdomain, first_seen, last_seen, is_live, resolved_ip
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(program_id, subdomain) DO UPDATE SET
                last_seen = excluded.last_seen,
                is_live = excluded.is_live,
                resolved_ip = COALESCE(excluded.resolved_ip, subdomains.resolved_ip)
            """,
            (program, host, now, now, live, ip),
        )
        sub = conn.execute(
            "SELECT id FROM subdomains WHERE program_id = ? AND subdomain = ?",
            (program, host),
        ).fetchone()
        if sub is None or not url_text:
            hosts.add(host)
            continue
        conn.execute(
            """
            INSERT INTO http_services (
                subdomain_id, url, status_code, title, tech, content_length,
                first_seen, last_seen
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(subdomain_id, url) DO UPDATE SET
                status_code = excluded.status_code,
                title = excluded.title,
                tech = excluded.tech,
                content_length = excluded.content_length,
                last_seen = excluded.last_seen
            """,
            (int(sub["id"]), url_text, status, title_text, tech_json(record), length, now, now),
        )
        hosts.add(host)
        inserted_http += 1

    conn.commit()
    return inserted_http, len(hosts), skipped


def print_delta(conn: sqlite3.Connection, program: int, hours: int) -> None:
    since = cutoff_iso(hours)
    rows = conn.execute(
        """
        SELECT s.subdomain, s.first_seen AS host_first_seen, s.resolved_ip, s.is_live,
               h.url, h.status_code, h.title, h.first_seen AS http_first_seen
        FROM subdomains s
        LEFT JOIN http_services h ON h.subdomain_id = s.id
        WHERE s.program_id = ?
          AND (s.first_seen >= ? OR (h.first_seen IS NOT NULL AND h.first_seen >= ?))
        ORDER BY s.subdomain, h.url
        """,
        (program, since, since),
    ).fetchall()
    print(f"# new since {hours}h (first_seen >= {since})")
    if not rows:
        print("(none)")
        return
    print(f"{'subdomain':<40}  {'status':>6}  url")
    for row in rows:
        status = "" if row["status_code"] is None else str(row["status_code"])
        url = row["url"] or ""
        print(f"{row['subdomain']:<40}  {status:>6}  {url}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Load local httpx JSONL into a local SQLite file, or query rows "
            "first seen within --new-since-hours. Offline: no network calls."
        )
    )
    parser.add_argument("--db", required=True, help="Path to a local SQLite database (created if missing)")
    parser.add_argument("--program", required=True, help="Program label stored in the programs table")
    parser.add_argument("--platform", default=None, help="Optional platform label (stored, not contacted)")
    parser.add_argument("--input", dest="jsonl", help="Local httpx JSONL file to load")
    parser.add_argument("--schema", default=str(SCHEMA_PATH), help="SQL schema file (default: schema.sql beside this script)")
    parser.add_argument(
        "--wildcard-ip-threshold",
        type=int,
        default=10,
        help="Skip IPs shared by more than this many distinct names (default: 10)",
    )
    parser.add_argument(
        "--new-since-hours",
        type=int,
        default=None,
        help="After load (or alone), print rows first seen within N hours",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.jsonl is None and args.new_since_hours is None:
        print("httpx_to_sqlite.py: pass --input and/or --new-since-hours", file=sys.stderr)
        return 2
    if args.wildcard_ip_threshold < 1:
        print("httpx_to_sqlite.py: --wildcard-ip-threshold must be >= 1", file=sys.stderr)
        return 2
    if args.new_since_hours is not None and args.new_since_hours < 0:
        print("httpx_to_sqlite.py: --new-since-hours must be >= 0", file=sys.stderr)
        return 2

    schema = Path(args.schema)
    if not schema.is_file():
        print(f"httpx_to_sqlite.py: schema not found: {schema}", file=sys.stderr)
        return 1

    try:
        conn = connect(args.db, schema)
    except OSError as exc:
        print(f"httpx_to_sqlite.py: {exc}", file=sys.stderr)
        return 1

    try:
        pid = program_id(conn, args.program, args.platform)
        if args.jsonl:
            try:
                records = load_records(args.jsonl)
            except OSError as exc:
                print(f"httpx_to_sqlite.py: {exc}", file=sys.stderr)
                return 1
            http_rows, hosts, skipped = load_into(conn, pid, records, args.wildcard_ip_threshold)
            print(f"loaded http_rows={http_rows} subdomains={hosts} skipped={skipped}")
        if args.new_since_hours is not None:
            print_delta(conn, pid, args.new_since_hours)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
