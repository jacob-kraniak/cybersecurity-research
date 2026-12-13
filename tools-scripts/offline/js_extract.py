#!/usr/bin/env python3
"""Extract candidate paths, routes, and parameter names from local JS.

Offline regex only. Does not fetch scripts, execute them, or generate
payloads. Every emitted line is an UNVERIFIED lead.

High-entropy token-like strings are replaced with [REDACTED] unless
--no-redact is set. Query values are never printed; only parameter names.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

QUOTED_PATH = re.compile(r"""(?P<q>["'`])(?P<body>/(?:[^"'`\\\s]){1,200})(?P=q)""")
ROUTE_ASSIGN = re.compile(
    r"""\b(?:path|route|pathname)\b\s*[:=]\s*(?P<q>["'`])(?P<body>/[^"'`\\\s]{1,200})(?P=q)""",
    re.IGNORECASE,
)
API_HINT = re.compile(r"^/(?:api|v\d+|graphql|auth|admin|internal)(?:/|$)", re.IGNORECASE)
ASSET = re.compile(
    r"\.(?:png|jpe?g|gif|svg|css|map|woff2?|ttf|ico|mp4|webp|m?js|cjs)$",
    re.IGNORECASE,
)
# Slashes stay in place so a path is not swallowed whole. Segments are redacted.
TOKEN = re.compile(r"[A-Za-z0-9_+\-=]{24,}")
SKIP_DIRS = {"node_modules", ".git", "__pycache__"}
JS_SUFFIXES = {".js", ".mjs", ".cjs"}


def shannon(text: str) -> float:
    counts = Counter(text)
    total = len(text)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def looks_like_token(text: str) -> bool:
    if len(text) < 24:
        return False
    if not re.fullmatch(r"[A-Za-z0-9_+\-=]+", text):
        return False
    classes = 0
    if any(char.islower() for char in text):
        classes += 1
    if any(char.isupper() for char in text):
        classes += 1
    if any(char.isdigit() for char in text):
        classes += 1
    if classes < 2:
        return False
    return shannon(text) >= 3.4


def redact(text: str, enabled: bool) -> str:
    if not enabled:
        return text

    def replace(match: re.Match[str]) -> str:
        token = match.group(0)
        return "[REDACTED]" if looks_like_token(token) else token

    return TOKEN.sub(replace, text)


def split_query(body: str) -> tuple[str, str]:
    path, _, query = body.partition("?")
    path = path.split("#", 1)[0]
    return path, query


def parameter_names(path: str, query: str) -> set[str]:
    names: set[str] = set()
    for match in re.finditer(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", path):
        names.add(match.group(1))
    for match in re.finditer(r"(?<!:):([A-Za-z_][A-Za-z0-9_]*)", path):
        names.add(match.group(1))
    for part in query.split("&"):
        if not part or part.startswith("#"):
            continue
        key = part.split("=", 1)[0].strip()
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,40}", key):
            names.add(key)
    return names


def classify(path: str, from_route_key: bool) -> str | None:
    if not path.startswith("/") or path.startswith("//"):
        return None
    if ASSET.search(path):
        return None
    if "[REDACTED]" == path.strip("/"):
        return None
    if API_HINT.search(path):
        return "PATH"
    if from_route_key:
        return "ROUTE"
    if "/" in path.strip("/"):
        return "ROUTE"
    return None


def iter_js_files(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        path = Path(raw)
        if path.is_file():
            found.append(path)
            continue
        if not path.is_dir():
            print(f"js_extract.py: not found: {path}", file=sys.stderr)
            continue
        for child in path.rglob("*"):
            if not child.is_file():
                continue
            if any(part in SKIP_DIRS for part in child.parts):
                continue
            if child.suffix.lower() in JS_SUFFIXES:
                found.append(child)
    return sorted(set(found))


def extract_file(path: Path, redact_tokens: bool) -> list[tuple[str, str, str]]:
    data = path.read_bytes()
    if b"\x00" in data[:1024]:
        return []
    text = data.decode("utf-8", errors="replace")
    leads: set[tuple[str, str, str]] = set()
    source = str(path)

    def add(kind: str, body: str) -> None:
        cleaned = redact(body, redact_tokens)
        path_part, query = split_query(cleaned)
        if not path_part.startswith("/") or path_part.startswith("//"):
            return
        if ASSET.search(path_part):
            return
        kind_final = classify(path_part, kind == "ROUTE")
        if kind_final is not None:
            leads.add((kind_final, path_part, source))
        for name in parameter_names(path_part, query):
            if "[REDACTED]" not in name:
                leads.add(("PARAM", name, source))

    for match in QUOTED_PATH.finditer(text):
        add("PATH", match.group("body"))
    for match in ROUTE_ASSIGN.finditer(text):
        add("ROUTE", match.group("body"))
    return sorted(leads)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Offline regex extract of candidate API paths, route strings, and "
            "parameter names from local JavaScript. No network. All output is "
            "unverified leads. High-entropy token-like strings are redacted "
            "by default."
        )
    )
    parser.add_argument("paths", nargs="+", help="Local .js file(s) or directories")
    parser.add_argument(
        "--no-redact",
        action="store_true",
        help="Keep high-entropy token-like strings (default is to redact them)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    files = iter_js_files(args.paths)
    print("# UNVERIFIED LEADS: hypotheses only; not findings; no requests made")
    if not files:
        print("(no js files)")
        return 1 if args.paths else 0
    any_lead = False
    for path in files:
        for kind, value, source in extract_file(path, redact_tokens=not args.no_redact):
            any_lead = True
            print(f"{kind}\t{value}\t{source}")
    if not any_lead:
        print("(no leads)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
