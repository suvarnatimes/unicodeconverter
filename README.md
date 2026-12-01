# Telugu Unicode to NonUnicode Converter (Anu 7 / Anu 6 / Legacy)

Convert Telugu Unicode text into **Anu 7**, **Anu 6**, **Modern PUA (`U+F0xx`)**, and **Legacy Windows-1252** formats for Photoshop, Premiere Pro, CorelDRAW, PageMaker, and Word.

## Automatic GitHub Releases (APK, EXE, DMG, AppImage)

1. Unzip this folder and upload all files (including the hidden `.github/` folder) to a new GitHub repository.
2. On GitHub, open the **Actions** tab → select **Build & Publish Multi-Device Release** → click **Run workflow** (enter a version like `v1.0.0`).
   *(Or push a git tag like `git tag v1.0.0 && git push origin v1.0.0`.)*
3. GitHub Actions will automatically build and publish a **Release** on your repository's **Releases** page with one-click downloads for:
   - **Android:** `.apk`
   - **Windows:** `Telugu-Anu-Converter-Windows-Setup-x64.exe` (Installer) & `Telugu-Anu-Converter-Windows-Portable-x64.exe` (Portable)
   - **macOS:** `.dmg`
   - **Linux:** `.AppImage` & `.deb`
   - **Web / PWA:** `.zip`

## Folder Structure
- `web/` — Self-contained offline web app & installable PWA (`index.html`, `styles.css`, `manifest.json`, `sw.js`)
- `desktop/` — Electron desktop app (`main.js`, `package.json`)
- `mobile/` — Capacitor Android/iOS project (`capacitor.config.json`, `package.json`)
- `.github/workflows/release.yml` — Automated multi-platform GitHub Release builder
