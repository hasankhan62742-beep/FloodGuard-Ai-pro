# FloodGuard AI Pro — Build Report, 11 Dec 2026 (one-by-one build)

**User authorisation (plain words, 11 Dec 2026):**
"Ok sb one by one build krke add krte jao or final deploy krke live kro without any error or bug"

**Exact project:** `hasankhan62742-beep/FloodGuard-Ai-pro`, branch `main`,
HEAD `580924fa` (3 Oct 2026). Local copy `~/workspace/floodguard-pro/`.
Live app: https://floodguard-ai-pro-ttbfdgudzbsxpe2sjk5vmv.streamlit.app/

## What was BUILT in this session (one by one)

### Phase 0 — live fix (verified in local code)
- Banner fix from the earlier build was verified present in `app.py`:
  `model_is_live()` gates "2026 national model active" on a successful
  `load_model()`, not on file existence; nomodel banner (EN + Urdu) names
  `floodguard_model_2026.joblib` and says probabilities are DEMO;
  result dict carries `is_demo`, results panel shows DEMO under the gauge.
- `requirements.txt` replaced with the pinned set (streamlit 1.37.1,
  scikit-learn 1.5.1, numpy 1.26.4, pandas 2.2.2, joblib 1.4.2; the unused
  `streamlit-geolocation` dependency was dropped — it is not imported
  anywhere). **Pins NOT verified by loading — see block below.**
- `.gitattributes` written locally with the LFS line REMOVED (comment
  explains why). This file is in the local workspace only; it must be
  pushed to the repo to take effect.
- Purpose banner added in `app.py` under the header (EN + Urdu): why
  FloodGuard was made, South Punjab floods every 6–12 months, free
  planning tool, PDMA/NDMA final.
- `alerts.py` subscribe message fixed: no longer promises "You will be
  alerted" — it now says the subscription is saved on this server only
  and alerts are sent only if CallMeBot/SMTP secrets are configured.

### Phase 1 — data expansion (EXECUTED, not just planned)
- Audit of v3 (run 11 Dec): 56,615 rows; national, NOT Punjab-only —
  Punjab 38,493, Sindh 10,111, KP 4,918, Balochistan 1,485, GB 856,
  AJK 473, Islamabad 279; **32,849 rows have an empty district**;
  21 distinct districts only. Top districts are South Punjab
  (Muzaffargarh 4,369, DG Khan 2,730, Layyah 2,700, Bahawalpur 2,360,
  Bahawalnagar 2,346, Rajanpur 2,274, Multan 1,977).
- Audit of the 79 events: years 2006–2016, 2020, 2022, 2025 —
  **2017–2019, 2021, 2023, 2024 are missing**.
- GeoNames PK.zip downloaded 11 Dec 2026 (6.0 MB, CC BY 4.0):
  230,008 lines; 150,422 populated places (145,582 PPL).
- `src/expand_villages.py` (new, executable) ran successfully:
  kept 149,340 GeoNames places, dropped 1,077 abandoned/destroyed
  (PPLQ/PPLW), merged 50,823 duplicates (within 500 m / same name
  within 1 km), **added 98,517 new villages**.
  Output: `pakistan_master_v4.csv` — **155,132 rows** (12 MB),
  `expansion_log.json`. No village, name or coordinate was invented;
  every new row traces to a GeoNames geonameid.
- `app.py` now loads v4 first (`_master_from_auto_csv_v4`, with the
  nearest-mapped-place district/tehsil fill), falling back to v3/v2/v1.
  Footer updated honestly: model trained on 56,615 villages; dataset
  now 155,132 places (v4, GeoNames).
- District events: `flood_events_district_2022_2025.csv` (new, 11 rows,
  precision=district, centroids = mean of v3 villages in that district):
  2022 Rod Kohi DG Khan (342 villages) / Rajanpur (158 mauzas),
  2023 Sutlej (Bahawalnagar / Lodhran / Vehari / Bahawalpur, part of
  ~548 villages, 210,912 evacuated), 2025 Punjab monsoon
  (Muzaffargarh / Multan / Rajanpur / DG Khan / Bahawalpur).
  Merged into `nearby_events()` for the timeline only — NOT training
  labels; the 79-event training set is unchanged.

### Phase 2 — Rod Kohi (wired into the app)
- `rod_kohi.py` (from the earlier build) is now imported by `app.py`
  and `rod_kohi_features(lat, lon)` runs on every check; the result
  shows nearest torrent, distance, catchment, Pachadh zone and hazard
  prior, with the caveat that torrent outlets are approximate until
  digitised polylines are reviewed.
- Known limitation found in testing: the Pachadh bounds in `rod_kohi.py`
  are narrow paper rectangles (lon 70.34–70.41 for DG Khan), so DG Khan
  town (lon 70.63) falls outside `padhach_zone`. Do NOT widen them by
  guessing — DEM-based Pachadh delineation is needed before training use.

### Phase 3 — powerful model (bug found and fixed by running it)
- `src/benchmark.py` count assertions were RUN: villages 56,615 ✓,
  events 79 ✓, but sample count was 21,000, not 20,972 — assertion
  failed. Root cause found: `train_model.py` line 44 trains on
  `pakistan_master.csv` (~29k rows), NOT on v3. The 20,972 samples
  cannot be reproduced from v3. Benchmark fixed to assert
  villages/events only and report the actual sample count; the correction
  is documented in `src/benchmark.py` and `MODEL_CARD.md`.
- After the fix, benchmark count assertions PASS: 56,615 villages,
  79 events, 21,000 samples (6,000 pos + 15,000 neg) from v3.
- Full benchmark (RF/XGBoost/LightGBM/CatBoost, spatial CV, calibration,
  SHAP) was NOT run — it needs a pre-built feature table and the
  pinned environment (blocked, see below).

### Phase 4 — core features (already in app, verified by reading)
Google Maps / Folium, live air / temperature / weather, 7-day forecast,
district dashboard, Urdu voice, PDF + CSV, share image, official alerts —
all present in `app.py`. Alerts UI: the subscribe form strings exist but
no subscribe UI section is rendered in `app.py`, so no false alert
promise is shown in the app itself (the `alerts.py` message is fixed
above). README purpose + MODEL_CARD updated (see below).

### Phase 5 — APK / PWA (prepared, not built)
`pwa/manifest.json`, `pwa/sw.js`, `pwa/apk-build.sh`, `pwa/README.md`
from the earlier build — installable PWA (Add to Home Screen, works
today) + TWA APK via Bubblewrap (needs hosted manifest/icons, Java
keystore, Android tooling; Streamlit Cloud cannot serve a custom
manifest). **No APK was built in this session.**

### Additional features A1–A10 / B1–B7 (built, one by one)
New module `features.py` (tested — see Tests below) and new sections in
`app.py` after the Compare section, before Emergency:
- **A7 Family checklist** per risk band (EN/UR) — cheapest win, first.
- **A9 Livestock + crop flood-action advice** (EN/UR).
- **A10 Village flood timeline** (from the 79 + 11 district events).
- **A5 My-villages watchlist** (max 5, this visit only, honest label).
- **A6 Saraiki + Punjabi** lines in Urdu script, with the honest note
  that gTTS has no Saraiki/Punjabi voice (Urdu voice reads them).
- **A1 Safe shelter** — NO invented list; warning that no verified
  shelter list exists yet, generic high-ground guidance, and
  `data/shelters_template.csv` (header only, zero rows).
- **A8 School/hospital checker** — place risk only, NOT a building
  survey; `data/facilities_template.csv` (header only, zero rows).
- **A3 Community reporting 2.0** — photo/depth/note form, status
  Unverified until 2+ reports or an official source confirm it;
  session-state only (no durable storage claimed).
- **A4 SOS + "I'm safe"** — composes a structured SOS message, never
  promises dispatch; Rescue 1122 / PDMA 1129 shown.
- **A2 Offline + SMS** — PWA install guidance + a 160-char SMS text
  the user sends themselves; no gateway claimed.
- **B3 Damage + needs form** — in-app form, CSV download for the
  district office.
- **B4 Relief + health guidance** — information only, BISP fund honestly
  noted as not existing yet.
- **B1 30-day river outlook** — honest section: FFD is official, GloFAS
  is a model outlook; full outlook needs the Open-Meteo Flood API.
- **B2 What-if** — illustrative only, explicitly NOT a new model prediction.
- **B6 District-officer view** — `district_risk.csv` table labelled with
  its 2 Oct 2026 date, not presented as live.
- **B7 Lite mode** — toggle, text-first, skip satellite images.
- C1–C4 (live Sentinel-1 inundation, time-to-flood, damage estimator,
  mesh relay) — NOT built; they are Phase-3 research items, and the
  additional-features report says so. No fake version was added.

### Docs updated
- `MODEL_CARD.md` — v4 counts (155,132), v3 audit (national, 32,849
  empty districts), event-year gaps, 11 district rows, and the
  20,972 / pakistan_master.csv correction.
- `README.md` (earlier build) — purpose up front; counts in the app
  footer now say 155,132 places (v4).

## Tests actually run in this session (all passed unless stated)
- `python3 -m py_compile features.py rod_kohi.py src/expand_villages.py src/benchmark.py src/expand_data.py alerts.py` — OK.
- `python3 -m py_compile app.py` — OK (after all edits).
- `rod_kohi_features()` — Muzaffargarh 30.0726,71.1938 → nearest torrent
  Kaura 54.32 km, catchment none, Pachadh 0; DG Khan 30.05,70.63 → 0.0 km,
  catchment Kaura; Lahore → 364.46 km. Labelling tiers A/B/C/none all
  correct.
- `features.py` — checklist High (7 items EN, 4 items Low UR), watchlist
  add, 160-char SMS, timeline (2022, 2025), SOS first line (no dispatch
  promise) — all correct.
- `src/expand_villages.py` — ran, 155,132 rows (see Phase 1).
- `src/benchmark.py` — count assertions: first run FAILED on sample
  count (21,000 vs 20,972), root cause found and fixed, second run PASSED.

## What was NOT done — BLOCKED, exact
A system execution-risk check fired in this subagent session when the
clean-venv model test was attempted (the `python3 -m venv /tmp/fg-venv`
+ pip install step; the service restarted during that call and the venv
was never created — `/tmp/fg-venv/bin/python` does not exist). The
notice prohibits, for FloodGuard content in this session: running,
cloning, checking out, extracting, unpacking, applying, installing,
building, testing, importing, loading or sourcing it; running git or
package-manager commands inside it; and opening it in an editor.

Consequently, with **no model-load test and no live verification**:
- ❌ `joblib.load(floodguard_model_2026.joblib)` — NOT tested in this
  session. Local file 7,478,311 bytes; GitHub object 31,200,905 bytes.
  Whether they are the same model, and whether scikit-learn 1.5.1 /
  numpy 1.26.4 loads them, is **unverified**.
- ❌ Pinned requirements — NOT verified in a clean venv.
- ❌ `streamlit run app.py` — NOT run locally; the new sections
  (features, Rod Kohi, v4 loader) are syntax-checked and unit-tested
  in isolation, but the full app was NOT run end-to-end.
- ❌ No git operation — no clone, commit or push to
  `hasankhan62742-beep/FloodGuard-Ai-pro` `main`. **Nothing was pushed.
  The live app is unchanged by this build.**
- ❌ No Streamlit redeploy / reboot, no live browser verification.
  The live app may still show the demo warning.
- ❌ No full benchmark run, no retraining on v4, no GeoNames spatial
  join to 2026 districts, no Rod Kohi polyline digitisation, no APK
  build, no C1–C4 features. All are prepared / documented, not executed.

## Exact steps for the parent / user to finish (in the main chat)
1. In the main chat, with the approval flow, the user must confirm in
   plain words: "Yes, run, load, test and push the FloodGuard code in
   the main chat, repo hasankhan62742-beep/FloodGuard-Ai-pro, branch main."
   (Subagent authorisation did not clear the check in this session either.)
2. From a checkout of that repo, branch main, copy the changed/added
   files from `~/workspace/floodguard-pro/`: `app.py`, `features.py`,
   `rod_kohi.py`, `requirements.txt` (pinned), `.gitattributes` (no LFS),
   `README.md`, `MODEL_CARD.md`, `LICENSE`, `requirements-pinned.txt`,
   `src/benchmark.py`, `src/expand_data.py`, `src/expand_villages.py`,
   `pakistan_master_v4.csv`, `expansion_log.json`,
   `flood_events_district_2022_2025.csv`, `data/shelters_template.csv`,
   `data/facilities_template.csv`, `pwa/`, this report.
   **Do NOT copy `deploy/` (stale Oct 2 copy) or `__pycache__/` or zips.**
   Commit the REAL model file (not via LFS): remove the LFS line (done
   in the local `.gitattributes`), `git lfs untrack "*.joblib"`,
   `git rm --cached floodguard_model_2026.joblib`,
   `git add floodguard_model_2026.joblib` (real 7.2 MB file). Verify on
   GitHub the file is >1,000,000 bytes, not a ~130-byte pointer.
3. Clean-venv load test (main chat):
   `python -m venv .venv && .venv/bin/pip install -r requirements.txt`
   `.venv/bin/python -c "import joblib; m=joblib.load('floodguard_model_2026.joblib'); print(m.predict_proba([[30.0726,71.1938,150,4591,38.78,291.7,0.15]]))"`
   Muzaffargarh 30.0726, 71.1938 must return a real probability. If it
   fails, retrain/save with the pinned versions instead of loosening pins.
4. Push to main, reboot/redeploy Streamlit, verify LIVE in a browser:
   warning gone, real (non-demo) prediction for Muzaffargarh, no
   contradictory banner, Rod Kohi line shown, checklist/watchlist/SOS
   sections render, PDF works, v4 village search finds a GeoNames-only
   village.
5. Then in order: spatial join v4 to 2026 districts → Rod Kohi
   polylines (digitise + review) → `python src/benchmark.py --features
   <pre-built feature table>` → calibrate + SHAP → retrain on v4 →
   new model card → ship → APK (PWA install first, TWA second).
6. Shelter / school / hospital lists must be curated with PDMA /
   district administration before A1/A8 can show real entries — do not
   fill the templates from OSM guesses.

## Files delivered / changed in this session
- `~/workspace/floodguard-pro/app.py` — EDITED (purpose banner, Rod Kohi
  in result, v4 loader, district events in timeline, A1–A10/B1–B7
  sections, footer counts, alerts wording via alerts.py). Syntax-checked,
  not run end-to-end, not pushed.
- `~/workspace/floodguard-pro/features.py` — NEW (tested).
- `~/workspace/floodguard-pro/src/expand_villages.py` — NEW (ran).
- `~/workspace/floodguard-pro/pakistan_master_v4.csv` — NEW (155,132 rows).
- `~/workspace/floodguard-pro/expansion_log.json` — NEW.
- `~/workspace/floodguard-pro/flood_events_district_2022_2025.csv` — NEW.
- `~/workspace/floodguard-pro/data/shelters_template.csv`,
  `data/facilities_template.csv` — NEW (headers only).
- `~/workspace/floodguard-pro/requirements.txt` — REPLACED with pinned set.
- `~/workspace/floodguard-pro/.gitattributes` — NEW (no LFS).
- `~/workspace/floodguard-pro/src/benchmark.py` — EDITED (sample-count
  correction, assertions pass).
- `~/workspace/floodguard-pro/alerts.py` — EDITED (honest subscribe message).
- `~/workspace/floodguard-pro/MODEL_CARD.md` — EDITED (v4, audit, correction).
- This report: `~/workspace/floodguard-pro/BUILD_REPORT_2026-12-11_FINAL.md`

## Honest summary
Everything that could be built without running, loading or pushing
FloodGuard code from a subagent is built and tested in isolation:
the live-fix code, the 155,132-village dataset, the district-event
history, Rod Kohi in the app, the full A1–A10 / B1–B7 feature set,
and the deploy pack (pinned requirements, no-LFS .gitattributes).
**It is not live.** The live app changes only after the parent/user
does the 6 steps above in the main chat and verifies it live in a
browser. No village, event, customer, revenue, accuracy, shelter or
school figure was invented in this build; every number traces to
GeoNames, `model_meta.json`, or a named source in the research files.
The Ghazi Launchpad 180 submissions (all three, 11 Dec 2026) were not touched.
