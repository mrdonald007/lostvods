"""Shared rules for the Lost VODs catalog tools. Python 3.8+, standard library only."""

import hashlib
import json
import re
from pathlib import Path

CATALOG_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = CATALOG_ROOT / "data"
CONFIG_FILE = CATALOG_ROOT / "config.json"

VIDEO_EXTENSIONS = {".mp4", ".mkv", ".webm", ".mov", ".flv", ".avi", ".m4v", ".ts"}
STATUSES = {"available", "missing", "lost", "removed"}
MANUAL_FIELDS = ("status", "found_via", "notes", "added")

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
YEAR = re.compile(r"^\d{4}$")
FILE_NAME = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})_(?P<title>.+) \[(?P<id>[^\[\]]+)\]$")


def load_config():
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return json.load(f)


def check_path(parts, config):
    """Check a path split into [collection, type, year, file name].
    Returns (problems, match) where match holds the parsed file name."""
    problems = []
    if len(parts) != 4:
        return ["must be <collection>/<type>/<year>/<file>"], None
    collection, kind, year, name = parts
    stem = Path(name).stem
    if collection not in config["collections"]:
        problems.append(f"unknown collection '{collection}' (add it to config.json)")
    elif kind not in config["collections"][collection]["types"]:
        problems.append(f"type '{kind}' is not enabled for '{collection}' in config.json")
    if kind not in config["types"]:
        problems.append(f"unknown type '{kind}' (add it to config.json)")
    if not YEAR.match(year):
        problems.append(f"year folder '{year}' must be four digits")
    m = FILE_NAME.match(stem)
    if not m:
        problems.append("file name must look like 'YYYY-MM-DD_Title [id]'")
    elif YEAR.match(year) and m.group("date")[:4] != year:
        problems.append(f"date {m.group('date')} is not in year folder {year}")
    return problems, m


def sha256_of(path, chunk=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
