import csv
import os

import psycopg
from dotenv import load_dotenv

INSERT_COMMIT = """
    INSERT INTO commits (sha, author, email, authored_at, subject)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (sha) DO NOTHING
"""

INSERT_CHANGE = """
    INSERT INTO changes (sha, path, added, deleted)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (sha, path) DO NOTHING
"""


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # başlık satırını atla
        return list(reader)


def connect():
    load_dotenv()
    return psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


if __name__ == "__main__":
    commits = read_csv("data/commits.csv")
    changes = [[sha, path, added or None, deleted or None]
               for sha, path, added, deleted in read_csv("data/changes.csv")]

    with connect() as conn, conn.cursor() as cur:
        cur.executemany(INSERT_COMMIT, commits)
        cur.executemany(INSERT_CHANGE, changes)
        for table in ("commits", "changes"):
            cur.execute(f"SELECT count(*) FROM {table}")
            print(table, cur.fetchone()[0])