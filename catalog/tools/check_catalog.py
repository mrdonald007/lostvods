"""Check that every catalog entry in data/ follows STRUCTURE.md.

Usage (from the catalog folder):
    python tools/check_catalog.py

Exits with an error if anything is wrong, so it can also run automatically on GitHub.
"""

import re
import sys

from common import DATA_DIR, STATUSES, check_path, load_config, read_json

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def check_entry(path, config):
    rel = path.relative_to(DATA_DIR)
    parts = list(rel.parts)
    problems, match = check_path(parts, config)
    try:
        e = read_json(path)
    except ValueError as err:
        return problems + [f"not valid JSON: {err}"]

    for key in ("title", "date", "collection", "type", "source", "file", "status", "added"):
        if key not in e:
            problems.append(f"missing '{key}'")
    if problems:
        return problems

    if e["collection"] != parts[0]:
        problems.append(f"collection '{e['collection']}' doesn't match folder '{parts[0]}'")
    if e["type"] != parts[1]:
        problems.append(f"type '{e['type']}' doesn't match folder '{parts[1]}'")
    if not DATE.match(str(e["date"])):
        problems.append("date must be YYYY-MM-DD")
    elif match and e["date"] != match.group("date"):
        problems.append(f"date {e['date']} doesn't match the file name")
    if e["status"] not in STATUSES:
        problems.append(f"status must be one of: {', '.join(sorted(STATUSES))}")
    if not DATE.match(str(e["added"])):
        problems.append("added must be YYYY-MM-DD")

    f = e["file"] or {}
    if e["status"] == "available":
        expected_dir = "/".join(parts[:-1]) + "/"
        if not str(f.get("path", "")).startswith(expected_dir):
            problems.append(f"file.path must start with {expected_dir}")
        elif f.get("path", "").rsplit("/", 1)[-1].rsplit(".", 1)[0] != path.stem:
            problems.append("file.path name doesn't match the entry's file name")
    if f.get("sha256") and not SHA256.match(f["sha256"]):
        problems.append("file.sha256 must be 64 lowercase hex characters")
    return problems


def main():
    config = load_config()
    entries = sorted(DATA_DIR.rglob("*.json")) if DATA_DIR.exists() else []
    bad = 0
    for path in entries:
        problems = check_entry(path, config)
        if problems:
            bad += 1
            print(f"FAIL  {path.relative_to(DATA_DIR).as_posix()}\n      " + "\n      ".join(problems))
    print(f"\nChecked {len(entries)} entries: {len(entries) - bad} ok, {bad} with problems.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
