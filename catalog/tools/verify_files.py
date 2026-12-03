"""Check the archive files against the checksums in the catalog, to catch corrupted or missing files.

Usage (from the catalog folder):
    python tools/verify_files.py "D:\\Archive"
    python tools/verify_files.py "D:\\Archive" --collection example    # only one collection

Reads every file in full, so on a large archive this takes hours. Run it now and then, not daily.
"""

import argparse
import sys
from pathlib import Path

from common import DATA_DIR, read_json, sha256_of


def main():
    parser = argparse.ArgumentParser(description="Verify archive files against catalog checksums.")
    parser.add_argument("archive", help="the archive folder (the one that contains the collection folders)")
    parser.add_argument("--collection", help="only check this collection")
    args = parser.parse_args()

    root = Path(args.archive)
    if not root.is_dir():
        sys.exit(f"Archive folder not found: {root}")
    base = DATA_DIR / args.collection if args.collection else DATA_DIR

    ok = corrupt = missing = unchecked = 0
    for entry_path in sorted(base.rglob("*.json")):
        entry = read_json(entry_path)
        if entry.get("status") != "available":
            continue
        f = entry.get("file") or {}
        video = root.joinpath(*f.get("path", "").split("/"))
        shown = f.get("path", entry_path.name)
        if not video.is_file():
            print(f"MISSING  {shown}")
            missing += 1
        elif not f.get("sha256"):
            unchecked += 1
        elif sha256_of(video) != f["sha256"]:
            print(f"CORRUPT  {shown}")
            corrupt += 1
        else:
            ok += 1

    print(f"\n{ok} ok, {corrupt} corrupt, {missing} missing, {unchecked} without a checksum yet.")
    if unchecked:
        print("Add checksums with: python tools/update_catalog.py <archive> --hash")
    sys.exit(1 if corrupt or missing else 0)


if __name__ == "__main__":
    main()
