# Offline helpers

Local file parsers for recon the operator already saved. They are part of the reusable contracts in [`../../reference/`](../../reference/).

**Offline only.** These scripts read files on disk and write to stdout or to a database path you pass. They do not open sockets, scan hosts, schedule jobs, or generate payloads, bypasses, or exploit code. Standard-library Python 3 and POSIX bash only.

The operator runs any command that touches a program. Bot chat owns strategy. Build edits these scripts when asked. No background auto-approve.

| Script | Purpose |
|---|---|
| [`triage_httpx.py`](./triage_httpx.py) | Rank hosts in a saved `httpx` JSONL file (status, tech, admin/api/auth/staging keywords, response-size outliers). Table or `--json`. |
| [`snapshot_diff.sh`](./snapshot_diff.sh) | `comm -23` wrapper: added and removed lines between two snapshot files. |
| [`schema.sql`](./schema.sql) | Local SQLite tables `programs`, `subdomains`, `http_services`. |
| [`httpx_to_sqlite.py`](./httpx_to_sqlite.py) | Load saved `httpx` JSONL into that schema. `--new-since-hours` prints the delta. |
| [`openapi_paths.py`](./openapi_paths.py) | `METHOD PATH` plus auth and parameter summary from a local OpenAPI or Swagger JSON file. |
| [`js_extract.py`](./js_extract.py) | Candidate API paths, routes, and parameter names from local `.js`. High-entropy token-like strings are redacted unless `--no-redact`. Every line is an unverified lead. |

Raw JSONL, the SQLite file, and Burp exports stay off public `main`. See [`../../reference/DATA-MANAGEMENT.md`](../../reference/DATA-MANAGEMENT.md).

```text
python3 tools-scripts/offline/triage_httpx.py --help
bash tools-scripts/offline/snapshot_diff.sh --help
python3 tools-scripts/offline/httpx_to_sqlite.py --help
python3 tools-scripts/offline/openapi_paths.py --help
python3 tools-scripts/offline/js_extract.py --help
```
