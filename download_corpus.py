"""A1: Download the training corpus.

Shallow-clones each repo into data/raw/<name> and writes data/sources.csv
with the repo, URL, commit hash, license file, and number of .py files.
Run:  python download_corpus.py
"""
import csv
import subprocess
from pathlib import Path

RAW = Path("data/raw")
SOURCES_CSV = Path("data/sources.csv")

# My corpus choice: large, widely used libraries with different coding styles.
REPOS = {
    "django": "https://github.com/django/django",
    "scikit-learn": "https://github.com/scikit-learn/scikit-learn",
    "pandas": "https://github.com/pandas-dev/pandas",
    "flask": "https://github.com/pallets/flask",
    "requests": "https://github.com/psf/requests",
    "sqlalchemy": "https://github.com/sqlalchemy/sqlalchemy",
    "sympy": "https://github.com/sympy/sympy",
    "numpy": "https://github.com/numpy/numpy",
    "click": "https://github.com/pallets/click",
    "scrapy": "https://github.com/scrapy/scrapy",
    # Student-style code, so suggestions also fit how students write.
    "thealgorithms": "https://github.com/TheAlgorithms/Python",
    "geekcomputers": "https://github.com/geekcomputers/Python",
}


def clone(name, url):
    """Clone only the latest commit (--depth 1) so the download stays small."""
    dest = RAW / name
    if dest.exists():
        print(f"{name}: already downloaded, skipping clone")
    else:
        print(f"{name}: cloning {url} ...")
        subprocess.run(["git", "clone", "--depth", "1", "--quiet", url, str(dest)], check=True)
    return dest


def commit_hash(repo_dir):
    """Exact commit we downloaded, so the corpus can be reproduced later."""
    out = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def license_file(repo_dir):
    """Name of the license file in the repo root (LICENSE, LICENSE.txt, COPYING...)."""
    for f in sorted(repo_dir.iterdir()):
        if f.name.upper().startswith(("LICENSE", "LICENCE", "COPYING")):
            if f.is_file():
                return f.name
            if (f / "LICENSE").is_file():  # matplotlib keeps it in a LICENSE/ folder
                return f"{f.name}/LICENSE"
    return ""


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, url in REPOS.items():
        repo_dir = clone(name, url)
        py_count = sum(1 for _ in repo_dir.rglob("*.py"))
        rows.append([name, url, commit_hash(repo_dir), license_file(repo_dir), py_count])
        print(f"  {py_count} .py files")

    with open(SOURCES_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["repo", "url", "commit", "license_file", "py_files"])
        writer.writerows(rows)
    print(f"Wrote {SOURCES_CSV} ({len(rows)} repos)")


if __name__ == "__main__":
    main()
