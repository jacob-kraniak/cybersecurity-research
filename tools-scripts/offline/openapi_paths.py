#!/usr/bin/env python3
"""Print METHOD PATH lines from a local OpenAPI or Swagger JSON file.

Offline only: no network calls, no requests to any server named in the
spec. Output is an index of the file, not a reachability finding.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

METHODS = ("get", "post", "put", "patch", "delete", "head", "options", "trace")


def normalize_path(path: str, base_path: str) -> str:
    base = base_path.rstrip("/")
    suffix = path if path.startswith("/") else "/" + path
    if base and not suffix.startswith(base + "/") and suffix != base:
        return base + suffix
    return suffix


def auth_label(operation: dict[str, Any], root_security: Any) -> str:
    if "security" in operation:
        security = operation.get("security")
    else:
        security = root_security
    if security is None:
        return "unspecified"
    if isinstance(security, list) and len(security) == 0:
        return "none"
    if isinstance(security, list) and len(security) > 0:
        return "required"
    return "unspecified"


def param_label(param: Any) -> str | None:
    if not isinstance(param, dict):
        return None
    if "$ref" in param and "name" not in param:
        ref = str(param.get("$ref") or "")
        name = ref.rsplit("/", 1)[-1] or "ref"
        return f"{name}(ref)"
    name = param.get("name")
    where = param.get("in") or "unknown"
    if not isinstance(name, str) or not name:
        return None
    return f"{name}({where})"


def collect_params(path_item: dict[str, Any], operation: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    seen: set[str] = set()
    for source in (path_item.get("parameters"), operation.get("parameters")):
        if not isinstance(source, list):
            continue
        for param in source:
            label = param_label(param)
            if label and label not in seen:
                seen.add(label)
                labels.append(label)
    labels.sort()
    return labels


def iter_operations(spec: dict[str, Any]) -> list[tuple[str, str, str, str]]:
    paths = spec.get("paths")
    if not isinstance(paths, dict):
        return []
    base = spec.get("basePath") if isinstance(spec.get("basePath"), str) else ""
    root_security = spec.get("security")
    rows: list[tuple[str, str, str, str]] = []
    for raw_path, path_item in paths.items():
        if not isinstance(raw_path, str) or not isinstance(path_item, dict):
            continue
        path = normalize_path(raw_path, base)
        for method in METHODS:
            operation = path_item.get(method)
            if not isinstance(operation, dict):
                continue
            params = collect_params(path_item, operation)
            param_text = ",".join(params) if params else "-"
            rows.append((method.upper(), path, auth_label(operation, root_security), param_text))
    rows.sort(key=lambda item: (item[1], METHODS.index(item[0].lower())))
    return rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Read a local OpenAPI/Swagger JSON file and print "
            "'METHOD PATH auth=... params=...'. Offline: no network calls. "
            "Not a reachability finding."
        )
    )
    parser.add_argument("spec", help="Path to a local OpenAPI or Swagger JSON file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with open(args.spec, encoding="utf-8") as handle:
            spec = json.load(handle)
    except OSError as exc:
        print(f"openapi_paths.py: {exc}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"openapi_paths.py: invalid JSON: {exc}", file=sys.stderr)
        return 1
    if not isinstance(spec, dict):
        print("openapi_paths.py: top-level JSON value must be an object", file=sys.stderr)
        return 1

    print("# Paths read from a local spec. Not a reachability finding.")
    rows = iter_operations(spec)
    if not rows:
        print("(no paths)")
        return 0
    for method, path, auth, params in rows:
        print(f"{method} {path}  auth={auth}  params={params}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
