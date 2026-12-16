# Warriors Library

Windows desktop collection tracker and Warriors Pokédex.

## Repository layout
- `warriors_library.py` — current desktop app source.
- `data/` — future versioned book and cat data files.
- `.github/workflows/` — release build automation.

## Build on Windows
1. Install Python 3.10+.
2. Run `BUILD_EXE.bat`.
3. The app folder is created at `dist/Warriors Library/`.

## Releases and automatic updates
Create a GitHub Release for each app version and attach a ZIP containing the complete PyInstaller `onedir` folder. The desktop app does **not yet** have a working self-updater; this repository is the prepared source/build foundation. The updater must be added and tested before claiming that installed copies update themselves.

Keep user data (`warriors_collection.json` and `warriors_image_cache/`) outside replaceable program files in the eventual updater design. Never overwrite user collection progress during an update.

## Cat and book data
Only add entries supported by official Warriors publisher/author sources. Include source URLs and a checked date for each batch. Do not automatically scrape and publish unverified fan-wiki material.
