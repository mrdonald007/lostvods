"""Create or update catalog entries from an archive folder.

Usage (from the catalog folder):
    python tools/update_catalog.py "D:\\Archive"
    python tools/update_catalog.py "D:\\Archive" --hash      # also compute checksums (slow on big files)

The archive folder must follow STRUCTURE.md:
    <collection>/<type>/<year>/<YYYY-MM-DD>_<title> [<id>].<ext>
with a yt-dlp .info.json next to each video.

Existing entries are updated, but status, found_via, notes and added are never overwritten.
"""

import argparse
import datetime
import sys
from pathlib import Path

from common import (DATA_DIR, MANUAL_FIELDS, VIDEO_EXTENSIONS, check_path, load_config,
                    read_json, sha256_of, write_json)


def platform_name(info):
    key = (info.get("extractor_key") or info.get("extractor") or "").lower()
    for name in ("twitch", "youtube", "twitter", "vimeo", "archive.org"):
        if key.startswith(name.replace(".", "")):
            return name
    return key or None


def build_entry(video, rel_parts, match, info, old, compute_hash):
    collection, kind, _year, _name = rel_parts
    stat = video.stat()
    entry = {
        "title": info.get("title") or match.group("title"),
        "date": match.group("date"),
        "collection": collection,
        "type": kind,
        "duration_seconds": int(info["duration"]) if info.get("duration") else None,
        "source": {
            "platform": platform_name(info),
            "id": info.get("id") or match.group("id"),
            "url": info.get("webpage_url") or info.get("original_url"),
            "uploader": info.get("uploader") or info.get("channel"),
        },
        "file": {
            "path": "/".join(rel_parts),
            "size_bytes": stat.st_size,
            "sha256": None,
            "width": info.get("width"),
            "height": info.get("height"),
        },
    }
    old_file = (old or {}).get("file", {})
    if compute_hash:
        entry["file"]["sha256"] = sha256_of(video)
    elif old_file.get("sha256") and old_file.get("size_bytes") == stat.st_size:
        entry["file"]["sha256"] = old_file["sha256"]  # keep the known checksum

    defaults = {"status": "available", "found_via": "", "notes": "",
                "added": datetime.date.today().isoformat()}
    for field in MANUAL_FIELDS:
        entry[field] = (old or {}).get(field, defaults[field])
    if entry["status"] != "available":
        entry["status"] = "available"  # the file is here now
    return entry


def main():
    parser = argparse.ArgumentParser(description="Create or update catalog entries from an archive folder.")
    parser.add_argument("archive", help="the archive folder (the one that contains the collection folders)")
    parser.add_argument("--hash", action="store_true", help="compute SHA-256 checksums (slow on large files)")
    args = parser.parse_args()

    root = Path(args.archive)
    if not root.is_dir():
        sys.exit(f"Archive folder not found: {root}")
    config = load_config()

    created = updated = skipped = 0
    for video in sorted(root.rglob("*")):
        if not video.is_file() or video.suffix.lower() not in VIDEO_EXTENSIONS:
            continue
        rel_parts = list(video.relative_to(root).parts)
        shown = "/".join(rel_parts)
        problems, match = check_path(rel_parts, config)
        if problems:
            print(f"SKIP  {shown}\n      " + "\n      ".join(problems))
            skipped += 1
            continue
        info_file = video.with_suffix(".info.json")
        if not info_file.exists():
            print(f"SKIP  {shown}\n      no .info.json next to it")
            skipped += 1
            continue

        target = DATA_DIR.joinpath(*rel_parts[:-1], video.stem + ".json")
        old = read_json(target) if target.exists() else None
        if old and old.get("status") == "removed":
            print(f"SKIP  {shown}\n      this video was removed on request - delete it from the archive")
            skipped += 1
            continue
        entry = build_entry(video, rel_parts, match, read_json(info_file), old, args.hash)
        if old == entry:
            continue
        write_json(target, entry)
        if old is None:
            created += 1
            print(f"NEW   {shown}")
        else:
            updated += 1
            print(f"UPD   {shown}")

    print(f"\nDone: {created} new, {updated} updated, {skipped} skipped.")
    if skipped:
        print("Fix the skipped files (see STRUCTURE.md) and run this again.")


if __name__ == "__main__":
    main()
