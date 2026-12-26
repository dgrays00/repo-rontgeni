import csv
import subprocess
import sys
from pathlib import Path

FORMAT = "%x1e%H%x1f%an%x1f%ae%x1f%aI%x1f%s"


def read_log(repo):
    cmd = ["git", "-C", repo, "log", "--no-merges", "--no-renames",
           "--numstat", f"--format={FORMAT}"]
    result = subprocess.run(cmd, capture_output=True, check=True)
    return result.stdout.decode("utf-8", errors="replace")


def parse(log):
    commits, changes = [], []
    for block in log.split("\x1e")[1:]:
        header, *lines = block.strip("\n").split("\n")
        sha, name, email, date, subject = header.split("\x1f")
        commits.append([sha, name, email.lower(), date, subject])
        for line in lines:
            if not line:
                continue
            added, deleted, path = line.split("\t")
            # binary dosyalarda git sayı yerine "-" yazar
            changes.append([sha, path,
                            "" if added == "-" else added,
                            "" if deleted == "-" else deleted])
    return commits, changes


def save(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    commits, changes = parse(read_log(sys.argv[1]))
    Path("data").mkdir(exist_ok=True)
    save("data/commits.csv", ["sha", "author", "email", "authored_at", "subject"], commits)
    save("data/changes.csv", ["sha", "path", "added", "deleted"], changes)
    print(f"{len(commits)} commit, {len(changes)} dosya değişikliği")