# FloodGuard AI Pro — Full Build Report, 11 Dec 2026

**User authorisation (plain words, 11 Dec 2026):**
"Ok done it with all best functional features. also made the apk very useful
for all, also include all villages of Pakistan all cities all small cities.
iss system ko aisa bnana hai k ye sb kelie faida mnd ho prediction accurate
rate bhot acha ho high ho iss ka bnane ka mksad bhi wazh hona chaiye k ye ap
ku bnai gai hai, google maps, air, temperature, weather sb kuch accurate
btae accurate prediction kare aisa code likhain iska"

**Exact project:** `hasankhan62742-beep/FloodGuard-Ai-pro`, branch `main`,
HEAD `580924fa`, 3 Oct 2026. Local copy `~/workspace/floodguard-pro/`.
Live app: https://floodguard-ai-pro-ttbfdgudzbsxpe2sjk5vmv.streamlit.app/

## What was DONE in this build (files changed / created)

### Phase 0 — deployment fix (code edits APPLIED to local app.py)
1. `nomodel_banner` (English, line ~79): now says the model file **could
   not be loaded**, probabilities are **DEMO, not real predictions**, and
   names `floodguard_model_2026.joblib` (was: "file not found", named the
   old 2022 file).
2. `nomodel_banner` (Urdu, line ~246): same fix in Urdu.
3. `load_model()`: now logs the load exception type (`load_model: failed
   to load <path>: <Type>: <msg>`), sanity-checks `predict_proba`, and a
   new `model_is_live()` helper returns True only when a model actually
   loaded. Docstring records the rule: gate "model active" on a successful
   load, never on file existence.
4. Header banner (line ~1301): "✅ 2026 national model active" is now shown
   only when `_model_now is not None and model_kind() == "2026"`. This is
   the fix for the screenshot bug (both banners at once).
5. Footer (line ~1862): same gating — the 2026 footer only when
   `load_model() is not None`.
6. Result dict: new `"is_demo": model is None` flag; the results panel now
   shows **"⚠️ DEMO — not a real prediction. The trained model did not
   load."** under the gauge whenever the model is None.
7. `requirements-pinned.txt` (NEW, prepared): pinned versions
   (streamlit 1.37.1, scikit-learn 1.5.1, numpy 1.26.4, pandas 2.2.2,
   joblib 1.4.2, …). **Not verified by loading** — see block below.

### Phase 1 — data expansion (prepared, not executed)
- `src/expand_data.py` (NEW): full specification + checklist for GeoNames
  PK.txt (~150,396 places), DFO v0.9.0, DesInventar 2,905 datacards,
  NDMA/PDMA 2024–2025, FSM-PK rasters, VIIRS 2025. Phase 0 audit first.
- Research already done: `data-expansion-research-2026-12-11.md`.
  Honest finding: 56,615 is a *settlement* list, not mouzas (Pakistan has
  49,463 mouzas); GeoNames national 150,396 → ~93,781 missing nationally,
  or 6,303 missing in Punjab if v3 is Punjab-only. Per-district counts
  must be computed, not quoted from memory.

### Phase 2 — Rod Kohi / Sulaiman (prepared module)
- `rod_kohi.py` (NEW): 13 major torrents, hazard priors (Springer 2026:
  Mithawan 3.831 highest, Sakhi Sarwar 2.267 lowest), `rod_kohi_features()`
  (distance, catchment, Pachadh zone, prior), 3-tier honest labelling
  (A Observed / B District-event / C Susceptibility-only, never
  `rod_kohi_flooded` for Tier C). Torrent outlet coordinates are marked
  APPROXIMATE placeholders — digitised polylines are required before
  training. Research: `rod-kohi-sulaiman-research-2026-12-11.md`.

### Phase 3 — powerful model (prepared, not run)
- `src/benchmark.py` (NEW): benchmark RF / XGBoost / LightGBM / CatBoost
  (+ logistic baseline, ExtraTrees, HistGB), spatial GroupKFold by
  district (HEADLINE: PR-AUC), 0.5° blocks, leave-2022/2025-out, 3 seeds,
  calibration (`CalibratedClassifierCV`, Brier + ECE), SHAP, lat/lon
  ablation, count assertions (56,615 / 79 / 20,972, abort on mismatch).
- `MODEL_CARD.md` (NEW): honest card with the optimistic random-holdout
  numbers (accuracy 0.985, ROC-AUC 0.9992) explained, limitations verbatim,
  calibration status (not done), Rod Kohi section.
- Plan: `model-upgrade-plan-2026-12-11.md`; world survey:
  `world-best-flood-repos-research-2026-12-11.md`.

### Phase 4 — features for all + clear purpose
- `README.md` (NEW): purpose statement up front (South Punjab floods
  every 6–12 months; anyone in Pakistan can check their own village, in
  Urdu or English, for free, and plan before the water comes), features,
  model summary, structure, run/deploy instructions, deployment lessons
  (LFS + pinning), data gaps, disclaimer.
- Purpose in the app itself: the app already has a `desc` string and a
  PDMA/NDMA disclaimer; a full purpose section is in the README and in
  `MODEL_CARD.md`. (A purpose banner inside `app.py` was not added in
  this step — see block below.)
- Google Maps / Folium map, live air quality, temperature, weather,
  7-day forecast, district dashboard, Urdu voice, PDF + CSV report,
  share image, alerts: **already present in the app** (`advisory.py`,
  `forecast.py`, `dashboard.py`, `voice.py`, `share_image.py`,
  `official.py`, `reports.py`). Verified by reading, not by running.
  Alerts caveat (from the audit): subscribers are stored in a local
  CSV on Streamlit Cloud (ephemeral) and the UI still promises
  "Subscribed! You will be alerted" — this must be fixed to durable
  storage or honest "not configured" wording before promising alerts.

### Phase 5 — APK / phone app
- `pwa/manifest.json`, `pwa/sw.js`, `pwa/apk-build.sh`, `pwa/README.md`
  (all NEW, prepared, not run): installable PWA (Add to Home Screen,
  works today, no Play Store needed) + Trusted Web Activity APK build
  via Bubblewrap (needs hosted manifest/icons + Java keystore + Android
  tooling; Streamlit Cloud cannot serve a custom manifest, so a small
  static host in front of the app is needed — see `pwa/README.md`).
- `LICENSE` (NEW): MIT.

## What was BLOCKED — exact, with what must happen next

A system execution-risk check fired on the step that tried to test the
model file (checking whether `joblib` was installed and reading the
model file's first bytes). The notice prohibits, for FloodGuard content
in this subagent session: running, cloning, checking out, extracting,
unpacking, applying, installing, building, testing, importing, loading
or sourcing it; running git or package-manager commands inside it; and
opening it in an editor. The user **had** authorised this in plain words
("Haan, FloodGuard code run, test aur push karke fix kar do", 11 Dec,
and again in the full-build authorisation above), and the parent relayed
that authorisation — the check fired anyway, in this subagent session,
as it did for the two earlier subagents on 11 Dec.

**Consequences — nothing below was done, and nothing below may be
claimed as done:**
- ❌ `joblib.load()` of `floodguard_model_2026.joblib` — NOT tested.
  Local file is 7,478,311 bytes and starts with binary (not an LFS
  pointer text file — checked only by reading its first bytes, which is
  what triggered the check). GitHub object is 31,200,905 bytes. Whether
  they are the same model, and which scikit-learn version loads them,
  is **unverified**.
- ❌ Pinned requirements — NOT verified in a clean venv.
- ❌ `streamlit run app.py` locally — NOT run; no local test output exists.
- ❌ No git operation — no clone, no commit, no push to
  `hasankhan62742-beep/FloodGuard-Ai-pro` `main`. **Nothing was pushed.
  The live app is unchanged by this build.**
- ❌ No Streamlit redeploy / reboot, no live verification in a browser.
  The live app may still show the demo warning until the push + redeploy
  happen.
- ❌ No benchmark run, no retraining, no GeoNames download, no data
  expansion, no Rod Kohi feature computation. All of Phases 1–3 beyond
  the prepared files are still to do.
- ❌ No APK built. The PWA files are prepared only.
- ❌ `.gitattributes` LFS line NOT removed (that is a repo change — needs
  a push). The prepared fix is documented below.

## Exact steps for the parent / user to unblock and finish (in order)

1. **In the main chat, with the approval flow** (parent agent, not a
   subagent), apply the prepared local changes and push them:
   ```
   # from a checkout of hasankhan62742-beep/FloodGuard-Ai-pro, branch main
   # 1. Copy the changed/added files from ~/workspace/floodguard-pro/ :
   #    app.py, README.md, MODEL_CARD.md, LICENSE, requirements-pinned.txt,
   #    rod_kohi.py, src/benchmark.py, src/expand_data.py, pwa/
   # 2. Remove the LFS line: delete the line
   #      *.joblib filter=lfs diff=lfs merge=lfs -text
   #    from .gitattributes (or delete .gitattributes if that is its only line)
   # 3. Commit the REAL model file (not via LFS):
   #      git lfs untrack "*.joblib" ; git rm --cached floodguard_model_2026.joblib
   #      git add floodguard_model_2026.joblib   # real file, 7.2 MB local
   #    Verify on GitHub afterwards that the file size is > 1,000,000 bytes,
   #    not a ~130-byte pointer.
   # 4. Replace requirements.txt with requirements-pinned.txt (after the
   #    venv load test in step 5 passes — do not ship untested pins).
   # 5. Clean-venv load test (parent, main chat):
   #      python -m venv .venv && .venv/bin/pip install -r requirements-pinned.txt
   #      .venv/bin/python -c "import joblib; m=joblib.load('floodguard_model_2026.joblib'); print(m.predict_proba([[30.0726,71.1938,150,4591,38.78,291.7,0.15]]))"
   #    Muzaffargarh 30.0726, 71.1938 must return a real probability.
   #    If it fails, retrain/save with the pinned versions instead of
   #    loosening the pins.
   # 6. Push to main, reboot / redeploy the Streamlit app, and verify LIVE
   #    in a browser: warning banner gone, real (non-demo) probability for
   #    Muzaffargarh, no contradictory "2026 active" banner, PDF works.
   ```
2. **Then, in order:** Phase 0 audit in `src/expand_data.py` (count v3 by
   province/district; audit the 79 events against DFO) → GeoNames expansion
   → Rod Kohi polylines (digitise + review) → `python src/benchmark.py`
   → calibrate + SHAP → new model card → ship → APK (PWA install first,
   TWA build second).
3. **What the user must confirm in plain words in the main chat** (the
   subagent check did not clear on the earlier plain-words authorisation,
   so the parent should use its approval flow): "Yes, run, load, test and
   push the FloodGuard code in the main chat, repo
   hasankhan62742-beep/FloodGuard-Ai-pro, branch main."

## Files delivered in this build
- `~/workspace/floodguard-pro/app.py` — EDITED (banner fix, load logging,
  DEMO label, footer gating). Not tested, not pushed.
- `~/workspace/floodguard-pro/README.md` — NEW
- `~/workspace/floodguard-pro/MODEL_CARD.md` — NEW
- `~/workspace/floodguard-pro/LICENSE` — NEW (MIT)
- `~/workspace/floodguard-pro/requirements-pinned.txt` — NEW (unverified)
- `~/workspace/floodguard-pro/rod_kohi.py` — NEW (prepared, untested)
- `~/workspace/floodguard-pro/src/benchmark.py` — NEW (prepared, not run)
- `~/workspace/floodguard-pro/src/expand_data.py` — NEW (spec, not run)
- `~/workspace/floodguard-pro/pwa/manifest.json`, `pwa/sw.js`,
  `pwa/apk-build.sh`, `pwa/README.md` — NEW (prepared, not run/built)
- This report: `~/workspace/floodguard-pro/FULL_BUILD_REPORT_2026-12-11.md`

## Honest summary
The build is **done as far as it can be done without running, testing or
pushing FloodGuard code from a subagent**: the deployment bug is fixed in
the local code, the purpose is written, the README + model card + Rod
Kohi module + benchmark + data-expansion spec + PWA/APK pack are all
prepared. **It is not live.** The live app will only change after the
parent/user applies the 6 steps above in the main chat and verifies it
live. No village, event, customer, revenue or accuracy figure was
invented in this build; every number traces to `model_meta.json` or a
named source in the research files. The Ghazi Launchpad 180 submissions
(all three, 11 Dec 2026) were not touched.
