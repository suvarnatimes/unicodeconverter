# AltarVision Telugu Unicode to NonUnicode Converter (Anu 7 / Anu 6 / Legacy)

Built by **AltarVision** • Developed by **Suvarna Raju Arjilli** — Convert Telugu Unicode text into **Anu 7**, **Anu 6**, **Modern PUA (`U+F0xx`)**, and **Legacy Windows-1252** formats for Photoshop, Premiere Pro, CorelDRAW, PageMaker, and Word.

## Automatic GitHub Releases (APK, EXE, DMG, AppImage)

1. Push changes or run the **Build & Publish Multi-Device Release** workflow from the **Actions** tab (or push a git tag like `git tag v1.1.0 && git push origin v1.1.0`).
2. GitHub Actions automatically builds and publishes a **Release** on your repository's **Releases** page with one-click downloads for:
   - **Android:** `AltarVision-Telugu-Anu-Converter-Android.apk`
   - **Windows:** `AltarVision-Telugu-Anu-Converter-Windows-Setup-x64.exe` (Installer) & `AltarVision-Telugu-Anu-Converter-Windows-Portable-x64.exe` (Portable)
   - **macOS:** `AltarVision-Telugu-Anu-Converter-macOS-arm64.dmg` & `AltarVision-Telugu-Anu-Converter-macOS-x64.dmg`
   - **Linux:** `AltarVision-Telugu-Anu-Converter-Linux-x86_64.AppImage` & `.deb`
   - **Web / PWA:** `AltarVision-Telugu-Anu-Converter-Web-PWA.zip`

## Folder Structure
- `web/` — Self-contained offline web app & installable PWA (`index.html`, `styles.css`, `manifest.json`, `sw.js`, `altarvision-logo.png`, `icon-192.png`, `icon-512.png`)
- `desktop/` — Electron desktop app (`main.js`, `package.json`)
- `mobile/` — Capacitor Android/iOS project (`capacitor.config.json`, `package.json`, `res-icons/`)
- `.github/workflows/release.yml` — Automated multi-platform GitHub Release builder
