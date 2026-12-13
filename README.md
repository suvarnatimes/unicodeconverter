# AltarVision Friendly Fonts

Built by **AltarVision** • Developed by **Suvarna Raju Arjilli**

**102 recreated direct-typing Telugu Unicode OpenType fonts** (`AV ...`) + built-in **Telugu Unicode → Anu 7 / Anu 6 / Modern PUA (`U+F0xx`) / Legacy Windows-1252** converter for Photoshop, Premiere Pro, CorelDRAW, PageMaker, and Word.

## What's New
- **Direct Unicode Telugu OpenType Fonts (102 Fonts):** Every legacy Anu font has been recreated with embedded OpenType Telugu `GSUB` shaping (`tel2` / `DFLT`). Install any `AV ...` `.ttf` font and type Telugu directly from your keyboard — no copy-paste conversion required!
- **In-App Font Browser & Pack Downloader:** Preview all 102 fonts live with your own Telugu text and download individual `.ttf` files or complete `.zip` packs inside the Web, Desktop, and Mobile apps.
- **GitHub Releases Font Packs:** Download `AltarVision-Friendly-Fonts-All-102-TTF.zip` directly from the [Releases](https://github.com/suvarnatimes/unicodeconverter/releases) page alongside multi-device app installers.

## Automatic GitHub Releases (Fonts, APK, EXE, DMG, AppImage)

1. Push changes or run the **Build & Publish Multi-Device Release** workflow from the **Actions** tab (or push a git tag like `git tag v2.0.0 && git push origin v2.0.0`).
2. GitHub Actions automatically publishes a **Release** on the repository's **Releases** page with downloads for:
   - **Font Packs:** `AltarVision-Friendly-Fonts-All-102-TTF.zip`, `AltarVision-Friendly-Fonts-Telugu-85-TTF.zip`, `AltarVision-Friendly-Fonts-Extras-17-TTF.zip`
   - **Android:** `AltarVision-Friendly-Fonts-Android.apk`
   - **Windows:** `AltarVision-Friendly-Fonts-Windows-Setup-x64.exe` & `AltarVision-Friendly-Fonts-Windows-Portable-x64.exe`
   - **macOS:** `AltarVision-Friendly-Fonts-macOS-arm64.dmg` & `AltarVision-Friendly-Fonts-macOS-x64.dmg`
   - **Linux:** `AltarVision-Friendly-Fonts-Linux-x86_64.AppImage` & `.deb`
   - **Web / PWA:** `AltarVision-Friendly-Fonts-Web-PWA.zip`

## Folder Structure
- `web/` — Self-contained offline web app, PWA, and `web/fonts/` (102 recreated `.ttf` fonts + manifest)
- `scripts/build_friendly_fonts.py` — Reproducible Python OpenType font builder (`fonttools`)
- `desktop/` — Electron desktop app (`main.js`, `package.json`)
- `mobile/` — Capacitor Android/iOS project (`capacitor.config.json`, `package.json`, `res-icons/`)
- `.github/workflows/release.yml` — Automated multi-platform & font-pack GitHub Release builder
