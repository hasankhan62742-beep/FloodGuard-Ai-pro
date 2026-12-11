#!/usr/bin/env bash
# FloodGuard AI Pro — APK build (Trusted Web Activity via Bubblewrap).
# PREPARED, NOT RUN. See pwa/README.md for prerequisites.
# Usage:
#   1. Host manifest.json + sw.js + icons on the same origin as the app.
#   2. Set MANIFEST_URL below to that hosted manifest URL.
#   3. bash pwa/apk-build.sh
set -euo pipefail
MANIFEST_URL="${MANIFEST_URL:-https://floodguard-ai-pro-ttbfdgudzbsxpe2sjk5vmv.streamlit.app/manifest.json}"
echo "Manifest: $MANIFEST_URL"
command -v bubblewrap >/dev/null || npm i -g @bubblewrap/cli
command -v java >/dev/null || { echo "Java 17+ is required"; exit 1; }
bubblewrap init --manifest "$MANIFEST_URL"
bubblewrap build
echo "APK built. Sign it for release with your keystore, then test on a real phone:"
echo "  install, GPS, map tap, risk check, Urdu voice, PDF download."
