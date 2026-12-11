# Model Card — FloodGuard AI Pro (2026 national model)

## Intended use
Village-level flood-risk **planning** for Pakistan — any village, city or
small town. A user checks their place before the monsoon and plans.
**Not intended use:** emergency warning, evacuation orders, insurance
pricing, or any decision that needs an official warning. In an emergency,
follow **PDMA / NDMA** warnings only.

## Model
- `RandomForestClassifier(class_weight=balanced, max_depth=30,
  min_samples_leaf=1, n_estimators=400)`
- Features (7): latitude, longitude, elevation_m, population,
  river_dist_km, monsoon_mean_mm, monsoon_trend_mm_yr.
- Training date: 2026-10-02. Training file: `train_model.py`.
- Trained model file: `floodguard_model_2026.joblib`
  (local 7,478,311 bytes; GitHub LFS object 31,200,905 bytes — different
  compression of the same model description; verify by loading before
  shipping — see FULL_BUILD_REPORT_2026-12-11.md).

## Data
- Villages: **155,132** places in the app dataset as of 11 Dec 2026
  (`pakistan_master_v4.csv`: v3 56,615 + 98,517 new GeoNames populated
  places, deduped within 500 m; GeoNames PK.zip, CC BY 4.0, downloaded
  11 Dec 2026; see `expansion_log.json` and `src/expand_villages.py`).
  Definition: populated places (villages + hamlets + bastis), **not**
  mouzas — Pakistan has 49,463 mouzas (PBS Mouza Census 2020).
  **Important:** the shipped model was trained on the 56,615-village v3
  dataset, not on v4. Predictions for the 98,517 new GeoNames villages
  use that same model — they are covered, but the model was not retrained
  on them. Retraining on v4 is Phase 3.
  Audit (11 Dec 2026): v3 is national, not Punjab-only — Punjab 38,493,
  Sindh 10,111, KP 4,918, Balochistan 1,485, GB 856, AJK 473, Islamabad
  279; 32,849 of 56,615 v3 rows have an empty district (data-quality gap,
  nearest-mapped-place fill in app.py).
- Flood events: **79** (`pakistan_flood_history.csv`, 80 lines incl. header),
  2006–2025, EM-DAT + curated district centroids. Years present: 2006–2016,
  2020, 2022, 2025 — **2017–2019, 2021, 2023, 2024 are missing** from the
  79. Plus 11 district-level rows in `flood_events_district_2022_2025.csv`
  (2022 Rod Kohi DG Khan / Rajanpur, 2023 Sutlej, 2025 Punjab monsoon;
  precision=district, centroids = mean of v3 villages in that district) —
  history/timeline only, NOT training labels.
- Training samples: **20,972** (positives capped at 6,000, negatives 2.5×).
  Positive rate: **28.57%**. **Correction (11 Dec 2026, found by running
  `src/benchmark.py`): the 20,972 samples were built from
  `pakistan_master.csv` (~29k rows), NOT from v3 — `train_model.py`
  line 44 reads pakistan_master.csv. Rebuilding the table from v3 gives
  6,000 positives + 15,000 negatives = 21,000 samples. The benchmark
  script was fixed to assert villages/events only and report the actual
  sample count.
- Label rule: village within **15 km** of a historical flood event = positive.
  **This is a proximity proxy, NOT observed per-village flood outcomes.**

## Metrics (random holdout — optimistic, see below)
| Metric | Value |
|---|---|
| Accuracy | 0.985 |
| Precision | 0.9679 |
| Recall | 0.98 |
| ROC-AUC | 0.9992 |
| Best CV ROC-AUC (3-fold GridSearchCV) | 0.9983 |
| Confusion matrix (holdout) | TN 2957, FP 39, FN 24, TP 1175 |
| South Punjab subset (n=166) | accuracy / precision / recall 1.0 |

## Why the headline number is optimistic (read before quoting it)
1. Latitude/longitude are two of seven features, and labels are "within
   15 km of an event". A random split puts villages from the *same* event
   cluster in train and test, so the model can score by remembering *where*
   floods happened, not *why*. A spatial split (district / 0.5° blocks /
   leave-2022-out / leave-2025-out) is expected to give a substantially
   lower score — that lower number is the honest one.
2. Labels are proximity, not outcomes: a village 14 km from a centroid is
   labelled flooded even if it stayed dry; one 16 km away in the same
   floodplain is labelled safe.
3. River polylines are approximate waypoint traces, not surveyed geometry.
4. Event coordinates are district/city centroids.
5. The model cannot anticipate unprecedented extremes (2025 events included).

**Do not quote 0.985 / 0.9992 as "the accuracy" without the spatial-CV
number beside it.** The benchmark in `src/benchmark.py` exists to produce
that honest number (PR-AUC on a spatial split, with 95% CIs, calibrated
probabilities, SHAP). It has not been run yet — see the build report for
the exact block.

## Rod Kohi / Sulaiman (new in this build, features prepared)
- 13 major torrents (Kaura, Vehova, Sanghar, Sori Lund, Vidor, Sakhi
  Sarwar, Mithawan, Kaha, Chachar, Pitok, Sori Shumali, Zangi, Sori
  Janubi), 200+ minor torrents, all catchments ungauged.
- New features in `rod_kohi.py`: `rod_kohi_dist_km`, `rod_kohi_catchment`,
  `torrent_channel_dist_km`, `sulaiman_dist_km`, `sulaiman_rain_mm`,
  `padhach_zone`, `rod_kohi_prior` (Springer 2026 hazard-degree scores,
  Mithawan 3.831 highest, Sakhi Sarwar 2.267 lowest).
- Labelling (3 tiers, honest): A Observed (named villages in verified
  2022/2025 reports), B District-event (DesInventar flash flood + within
  10 km of a torrent), C Susceptibility only (labelled
  `rod_kohi_susceptible`, never `rod_kohi_flooded`).
- The riverine 15 km label is kept untouched as `label_riverine`;
  `label_rod_kohi` sits alongside it. A village can be positive on
  either, both, or neither (double exposure: Rod Kohi from the west,
  Indus from the east).

## Calibration
Not done for the 2026 model. RandomForest probabilities are vote shares,
not calibrated probabilities — a "72%" does not mean 72 of 100 such
villages flooded. Until calibration (`CalibratedClassifierCV`, Brier +
ECE, reliability diagram — see `src/benchmark.py`) is run, the app must
call the number a **risk score**, and a DEMO label must be shown whenever
the model did not load. See `app.py` (banner fix, 11 Dec 2026).

## Versions / reproducibility
- Python 3.12 was the local interpreter at audit time; the model was
  trained 2 Oct 2026 (library versions at training time are not recorded
  in `model_meta.json` — this is a gap; pinned versions are in
  `requirements-pinned.txt` and must be verified by loading the model in a
  clean venv before shipping — blocked at build time, see build report).
- Reproduce (once unblocked): `python src/benchmark.py` then
  `python train_model.py` (existing script; it rebuilds the history file
  from its hard-coded event lists — audit the 79 events first, per
  `data-expansion-research-2026-12-11.md` Phase 0b).

## Limitations (verbatim from model_meta.json, kept)
- Labels are proximity-based (15 km of historical events), not observed
  per-village flood outcomes.
- Holdout metrics are optimistic: lat/lon features partly memorize event
  geography.
- River polylines are approximate waypoint traces, not surveyed river
  geometry.
- Curated event coordinates are district/city centroids (flagged in
  history CSV).
- 2025 events included; model cannot anticipate unprecedented extremes.
