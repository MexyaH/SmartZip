# SmartZip

SmartZip is a lightweight Windows tool that adds a right-click context menu option to zip a folder while automatically skipping files and subfolders you don't want included — no dialogs, no configuration screens, just right-click and go.

## Usage

1. Right-click any folder (or right-click inside a folder's empty space).
2. Select **"Smart Zip this folder (with exclusions)"**.
3. SmartZip creates a `.zip` archive of the folder's contents, skipping anything matched by the exclusion rules below.

There's no separate app window — it's context-menu only.

## Exclusions

SmartZip looks for a file named **`.exclude`** in the folder being zipped. Any file or directory listed there is skipped when building the archive.

Example `.exclude`:

```
node_modules
.git
*.tmp
build/
```

If no `.exclude` file is present, SmartZip zips everything in the folder as-is.

## Installation

Installed via the provided Inno Setup installer. During setup, make sure the **"Add SmartZip to folder right-click menu"** task is checked — this is what registers the context menu entries (for both a folder itself and the empty space inside a folder).

Requires administrator rights during install, since the context menu is registered system-wide (`HKEY_LOCAL_MACHINE`).

## Uninstalling

Uninstall from **Settings → Apps → Installed apps**, or run the uninstaller in the install folder. This removes both the program files and the context menu entries.