"""A1: Download the training corpus listed in data/sources.csv, at the exact commits.

Run:  python download_corpus.py               (all repos)
      python download_corpus.py click flask   (only these)
"""
import csv
import subprocess
import sys
from pathlib import Path

RAW = Path("data/raw")
SOURCES_CSV = Path("data/sources.csv")


def git(repo_dir, *args):
    out = subprocess.run(["git", "-C", str(repo_dir), *args],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def download(url, commit, dest):
    """Fetch one commit without its history."""
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "--quiet")
    git(dest, "config", "core.autocrlf", "true")  # same line endings on every system
    git(dest, "config", "core.longpaths", "true")
    git(dest, "fetch", "--quiet", "--depth", "1", url, commit)
    git(dest, "checkout", "--quiet", "--force", "FETCH_HEAD")


def has_commit(dest, commit):
    if not (dest / ".git").exists():
        return False
    try:
        return git(dest, "rev-parse", "HEAD") == commit
    except subprocess.CalledProcessError:  # an earlier download was interrupted
        return False


def main(only):
    with open(SOURCES_CSV, newline="") as f:
        rows = [r for r in csv.DictReader(f) if not only or r["repo"] in only]
    for r in rows:
        dest = RAW / r["repo"]
        if has_commit(dest, r["commit"]):
            status = "already downloaded"
        else:
            print(f"{r['repo']}: downloading {r['url']} ...", flush=True)
            download(r["url"], r["commit"], dest)
            status = "done"
        count = sum(1 for _ in dest.rglob("*.py"))
        print(f"{r['repo']}: {status}, {count} .py files (expected {r['py_files']})")


if __name__ == "__main__":
    main(sys.argv[1:])
