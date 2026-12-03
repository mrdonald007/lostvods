# Structure

These rules decide every file's link on the file server. Links get shared and bookmarked, so **these rules never change**. New collections and types can be added. Existing paths are never renamed.

## File paths

```
<collection>/<type>/<year>/<YYYY-MM-DD>_<title> [<id>].<ext>
```

Examples:

```
example/twitch-vods/2016/2016-05-01_Stream title [v123456789].mp4
example/youtube/2014/2014-03-12_Video title [dQw4w9WgXcQ].mp4
```

- **collection**: who the content is about, in lowercase with dashes (`example`). Listed in [`config.json`](config.json).
- **type**: what kind of content it is (`twitch-vods`, `youtube`, `clips`, `tournaments`). Listed in [`config.json`](config.json).
- **year**: four digits, the same year as the date in the file name.
- **file name**: the original date (`YYYY-MM-DD`), an underscore, the title, then the original ID in square brackets.

Next to every video sit two files with the same name:

- `.info.json`: the original metadata (from yt-dlp).
- `.jpg`: the thumbnail.

## Catalog entries

Every video has one catalog entry in `data/`, at the same path with `.json` instead of the video extension:

```
data/example/twitch-vods/2016/2016-05-01_Stream title [v123456789].json
```

An entry looks like this:

```json
{
  "title": "Stream title",
  "date": "2016-05-01",
  "collection": "example",
  "type": "twitch-vods",
  "duration_seconds": 14523,
  "source": {
    "platform": "twitch",
    "id": "v123456789",
    "url": "https://www.twitch.tv/videos/123456789",
    "uploader": "Example"
  },
  "file": {
    "path": "example/twitch-vods/2016/2016-05-01_Stream title [v123456789].mp4",
    "size_bytes": 21474836480,
    "sha256": "…",
    "width": 1920,
    "height": 1080
  },
  "status": "available",
  "found_via": "",
  "notes": "",
  "added": "2026-11-28"
}
```

- **status**: `available` (on the file server), `missing` (known to exist, not found yet), `lost` (believed gone for good) or `removed` (taken down on request; never re-add it).
- **found_via**: where the file came from if not the original upload, for example `example-archive.org` or `archive.org`.
- **notes**: anything worth knowing, written by hand.
- **added**: the date the entry was added to the catalog.

The tools fill in everything except `status`, `found_via` and `notes`, and never overwrite those three once you've set them.
