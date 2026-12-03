<p align="center">
  <img src="page/favicon.svg" width="88" alt="">
</p>
<h1 align="center">Lost VODs</h1>
<p align="center">A free, simple kit for preserving a streamer's VODs: a one-page website and a catalog of every video.</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/hosting-free-brightgreen" alt="Free hosting">
  <img src="https://img.shields.io/badge/JavaScript-none-lightgrey" alt="No JavaScript">
</p>

![The page](docs/screenshot.png)

## What's in it

- **[page/](page/)**: a one-page website. A title, a few groups of links (files, where to watch, community) and a takedown page. Plain HTML and CSS, light and dark mode, no JavaScript, no outside requests.
- **[catalog/](catalog/)**: a list of every video, one small file per video with its title, date, original link, size and checksum. Comes with Python tools that build the list from your downloads, check it, and find damaged files. Rules for folder and file names are in [STRUCTURE.md](catalog/STRUCTURE.md).

## Use it

1. **The page:** copy `page/` into a new repository and edit `index.html`. Replace "Example", the links and the email address. Host it for free on [Cloudflare Pages](https://pages.cloudflare.com) or [GitHub Pages](https://pages.github.com): no build step, just the files.
2. **The catalog (optional):** copy `catalog/` into a second repository, put your collection in `config.json`, and follow its [README](catalog/README.md). Download videos with [yt-dlp](https://github.com/yt-dlp/yt-dlp), or with [Keepsake](https://github.com/mrdonald007/keepsake) if you prefer an app.

Keep the "Built with Lost VODs" button if you like it, or remove it. Either is fine.

## Good to know

- The videos aren't yours or ours. They belong to their creators. Keep the takedown page, credit where the files come from, and remove things when asked.
- Big video files don't belong in a GitHub repository. Keep them on your own drives or a file server, and let the page link to them.

## License

[MIT](LICENSE). Catalog data you create with the kit can be shared under [CC0](catalog/LICENSE-DATA).
