# FloodGuard AI Pro — phone app (PWA + APK)

## What the user asked for
"Make the APK very useful for all" — so anyone in Pakistan can install
FloodGuard on their phone and check their village's flood risk.

## What is ready in this folder
- `manifest.json` — installable PWA manifest (name, icons, colours, Urdu).
- `sw.js` — service worker (app shell cached; live weather/risk always
  from the network, never served stale).
- `apk-build.sh` — prepared Trusted Web Activity (TWA) build script using
  Bubblewrap. **Not run** at build time (Android tooling + a signing key
  are needed, and model execution was blocked — see the main build report).

## Option 1 — install as an app, no APK needed (works today)
1. Open the live link on your phone:
   https://floodguard-ai-pro-ttbfdgudzbsxpe2sjk5vmv.streamlit.app/
2. Android Chrome: menu (⋮) → **Add to Home screen** / **Install app**.
   iPhone Safari: Share → **Add to Home Screen**.
3. FloodGuard now opens full-screen like an app, with its own icon.
This is the fastest useful route for all users, and it needs no Play
Store account.

## Option 2 — real APK (TWA, prepared script)
On a machine with Node.js + Java 17 + Android SDK:
```bash
npm i -g @bubblewrap/cli
bubblewrap init --manifest https://<your-host>/manifest.json
bubblewrap build   # produces floodguard.apk (debug) — sign it for release
```
Requirements before running it:
- Host `manifest.json`, `sw.js` and the 192/512 px icons on the **same
  origin** as the app (Streamlit Cloud does not serve custom manifest
  files, so use a small Cloudflare Pages / Vercel static host that
  links to the Streamlit app, or a custom domain in front of it).
- Generate the icons (192, 512, 512 maskable) from the FloodGuard logo.
- A Java keystore for release signing (`keytool -genkeypair`).
- Test the APK on a real phone: install, open, GPS, map tap, risk check,
  Urdu voice, PDF download — all must work offline-ish (map tiles and
  live weather need internet; the risk model itself is server-side).

## Honest limits
- The app needs internet for live weather, air quality, elevation,
  maps and the model prediction (they run on the server / Open-Meteo).
  Offline, only the installed shell opens — it must never show a stale
  prediction as live. The service worker above enforces that.
- A native (Kotlin/Flutter) APK is a separate project; the TWA route
  reuses the exact same web app, so the APK and the website can never
  drift apart.
