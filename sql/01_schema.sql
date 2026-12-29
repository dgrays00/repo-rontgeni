CREATE TABLE IF NOT EXISTS commits (
    sha         TEXT PRIMARY KEY,
    author      TEXT NOT NULL,
    email       TEXT NOT NULL,
    authored_at TIMESTAMPTZ NOT NULL,
    subject     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS changes (
    sha     TEXT NOT NULL REFERENCES commits (sha),
    path    TEXT NOT NULL,
    added   INTEGER CHECK (added >= 0),
    deleted INTEGER CHECK (deleted >= 0),
    PRIMARY KEY (sha, path)
);