# Catalog

The list of everything in the archive: one small metadata file per video, with its title, date, original link, file size and checksum. The videos themselves live on the file server. This repo is the index that describes them.

- **[STRUCTURE.md](STRUCTURE.md)**: how files are named and organized. These rules never change.
- **[config.json](config.json)**: the collections (like `example`) and content types (like `twitch-vods`).
- **[data/](data/)**: the catalog entries.
- **[tools/](tools/)**: scripts that create, check and verify the catalog.
- **[CONTRIBUTING.md](CONTRIBUTING.md)**: how to report missing videos, share copies or flag problems.

## Adding videos

You need [yt-dlp](https://github.com/yt-dlp/yt-dlp) and Python 3. On Windows, install Python once with:

```
winget install Python.Python.3.12
```

**1. Download into the right folder.** For example, a Example Twitch VOD into an archive folder at `D:\Archive`:

```
yt-dlp -P "D:\Archive\example\twitch-vods" -o "%(upload_date>%Y)s/%(upload_date>%Y-%m-%d)s_%(title)s [%(id)s].%(ext)s" --write-info-json --write-thumbnail --convert-thumbnails jpg "URL"
```

Change `example` and `twitch-vods` to the right collection and type. yt-dlp creates the year folder and names the file correctly.

**2. Update the catalog.** In the `catalog` folder:

```
python tools/update_catalog.py "D:\Archive"
```

It adds an entry for every new video and tells you about any file that doesn't follow the structure. Add `--hash` to also store checksums. That reads every file, so it's slow on big archives, but it only needs to happen once per file.

**3. Check and commit.**

```
python tools/check_catalog.py
```

Then commit the new files in `data/`. GitHub runs the same check on every push.

## Checking the archive for damage

```
python tools/verify_files.py "D:\Archive"
```

This compares every file against its stored checksum and reports anything missing or corrupted. On a large archive it takes hours, so run it every few months, and after copying the archive to a new drive.

## Licenses

- **Scripts:** MIT ([LICENSE](LICENSE)).
- **Catalog data:** CC0 ([LICENSE-DATA](LICENSE-DATA)), free for anyone to use.
- **The videos are not covered by either.** They belong to their original creators. The archive preserves them for non-commercial, historical purposes and removes anything on request from the rights holder.
