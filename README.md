# Warriors Library

Windows desktop collection archive and Warriors cat Pokédex.

## Build locally

1. Install Python 3.10+ on Windows.
2. Run `BUILD_EXE.bat` or use PyInstaller:
   `python -m PyInstaller --noconfirm --clean --windowed --onedir --name "Warriors Library" --collect-all PIL warriors_library.py`
3. Keep the complete `dist/Warriors Library` folder together.

## Automatic updates

The app checks the latest **published GitHub Release** for this repository on startup. To publish an update:

1. Commit the updated source to `main`.
2. Create a GitHub Release with a tag such as `v1.2.0`.
3. Publishing the release starts the Windows build workflow. It packages the app and attaches `Warriors-Library-win64.zip` plus its SHA-256 checksum.
4. Once those assets are attached, installed apps can detect and offer that update.

The updater verifies the downloaded ZIP against its SHA-256 checksum before staging it. It asks before installing and restarts the app after replacing its program files. Collection progress and image cache are stored in `%LOCALAPPDATA%\\WarriorsLibrary`, separately from the program folder. Existing save/cache files beside an older EXE are copied there on first launch.

**Important:** the release must be published from this repository, and the workflow must finish attaching both release assets before clients can install it. The app currently prompts before installing rather than silently restarting the computer/app without permission.

## Data catalogue

Cat profiles and book lists are still embedded in the app source. Remote verified catalogue syncing is a separate feature and is not yet enabled. Only add information checked against official Warriors sources.
