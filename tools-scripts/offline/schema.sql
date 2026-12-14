-- Local recon index for one operator machine.
-- Applied by httpx_to_sqlite.py. The resulting database file stays
-- gitignored (see reference/DATA-MANAGEMENT.md). Do not commit it.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS programs (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    platform TEXT,
    added_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE TABLE IF NOT EXISTS subdomains (
    id INTEGER PRIMARY KEY,
    program_id INTEGER NOT NULL REFERENCES programs(id),
    subdomain TEXT NOT NULL,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    is_live INTEGER NOT NULL DEFAULT 0,
    resolved_ip TEXT,
    UNIQUE(program_id, subdomain)
);

CREATE TABLE IF NOT EXISTS http_services (
    id INTEGER PRIMARY KEY,
    subdomain_id INTEGER NOT NULL REFERENCES subdomains(id),
    url TEXT NOT NULL,
    status_code INTEGER,
    title TEXT,
    tech TEXT,
    content_length INTEGER,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    UNIQUE(subdomain_id, url)
);

CREATE INDEX IF NOT EXISTS idx_subdomains_program_first
    ON subdomains(program_id, first_seen);

CREATE INDEX IF NOT EXISTS idx_http_services_first
    ON http_services(first_seen);
