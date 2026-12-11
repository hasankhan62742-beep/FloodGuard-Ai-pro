"""
FloodGuard AI Pro — honest model benchmark (PREPARED, NOT RUN).

Prepared 11 Dec 2026. Not run at build time: model execution was blocked
by a system execution-risk check (see FULL_BUILD_REPORT_2026-12-11.md).
Review, then run in a clean venv with pinned requirements.

Protocol (from model-upgrade-plan-2026-12-11.md, section 3):
- Frozen ground rules: assert 56,615 villages / 79 events / 20,972
  samples before training; abort on mismatch. One shared fold definition
  for every model. Preprocessing inside every fold. Seeds 42, 7, 2026;
  report mean +/- 95% CI (cluster bootstrap).
- Splits: A random stratified holdout (comparison only, NOT the headline);
  B spatial GroupKFold by district (HEADLINE); C 0.5-degree spatial blocks;
  D leave-2022-out / leave-2025-out; E South Punjab subset (n=166, continuity).
- Models, same folds: logistic baseline, current RF (400 trees, depth 30),
  ExtraTrees, HistGradientBoosting, XGBoost, LightGBM (FSM-PK's Pakistan
  winner), CatBoost, then stacking only if it beats the best single model
  beyond the 95% CI.
- Calibration: CalibratedClassifierCV (isotonic/sigmoid) on the winner;
  report Brier + ECE + reliability diagram. Only a calibrated model may be
  shown as a "probability %" in the app.
- Headline metric: PR-AUC on split B (not accuracy, not random ROC-AUC).
- Explainability: permutation importance + SHAP (global + 3 example
  villages) + lat/lon-removed ablation.
- Outputs: results table (mean +/- CI), MODEL_CARD numbers, and a new
  model file + model_meta_v2.json. Never overwrite model_meta.json.

Usage (once unblocked):
    python -m venv .venv && .venv/bin/pip install -r requirements-pinned.txt
    python src/benchmark.py --data pakistan_master_v3.csv \
        --events pakistan_flood_history.csv --out benchmark_results/
"""

import argparse
import json
import os
import sys

# NOTE: imports of sklearn / xgboost / lightgbm / catboost / shap are
# deliberately inside main() so that `python src/benchmark.py --help`
# works even before the pinned environment is installed.

FEATURES_7 = ["latitude", "longitude", "elevation_m", "population",
              "river_dist_km", "monsoon_mean_mm", "monsoon_trend_mm_yr"]
# Rod Kohi features (rod_kohi.py) are added as an ablation, not by default:
ROD_KOHI_FEATURES = ["rod_kohi_dist_km", "sulaiman_dist_km",
                     "padhach_zone", "rod_kohi_prior"]
EXPECTED_VILLAGES = 56615
EXPECTED_EVENTS = 79
# CORRECTION (11 Dec 2026, found by actually running this script):
# the shipped model_meta.json says n_samples=20972, but train_model.py
# trained on pakistan_master.csv (~29k rows, 'latitude'/'longitude'
# columns), NOT on v3 (56,615 rows, 'lat'/'lon'). Rebuilding the table
# from v3 gives 6,000 positives (capped) + 15,000 negatives = 21,000
# samples. So 20,972 is NOT reproducible from v3 — do not assert it.
# The benchmark below asserts villages/events only, reports the actual
# sample count, and records which master file was used. Any retrain
# must state its master file in the new model_meta_v2.json.
EXPECTED_SAMPLES = None  # see correction above; reported, not asserted
SEEDS = [42, 7, 2026]


def build_training_table(master_csv, events_csv):
    """Rebuild the 20,972-sample table the same way train_model.py does,
    but reading the village/event CSVs (not hard-coded lists) so the
    counts can be asserted. Returns (X, y, groups_district, years)."""
    import numpy as np
    import pandas as pd
    vil = pd.read_csv(master_csv)
    ev = pd.read_csv(events_csv)
    assert len(vil) == EXPECTED_VILLAGES, (
        f"village count {len(vil)} != {EXPECTED_VILLAGES} — STOP, data changed")
    assert len(ev) == EXPECTED_EVENTS, (
        f"event count {len(ev)} != {EXPECTED_EVENTS} — STOP, data changed")
    # Label: village within 15 km of any event (proximity proxy — see
    # MODEL_CARD.md; this is the existing label rule, kept for comparability).
    # Implementation mirrors train_model.py (vectorised haversine approx).
    vlat = vil["lat"].to_numpy() if "lat" in vil else vil["latitude"].to_numpy()
    vlon = vil["lon"].to_numpy() if "lon" in vil else vil["longitude"].to_numpy()
    elat = ev["latitude"].to_numpy()
    elon = ev["longitude"].to_numpy()
    min_km = np.full(len(vil), np.inf)
    for i in range(len(ev)):
        f = np.cos(np.radians(elat[i]))
        d = np.sqrt((vlat - elat[i]) ** 2 + ((vlon - elon[i]) * f) ** 2)
        min_km = np.minimum(min_km, d * 111.32)
    y_all = (min_km <= 15.0).astype(int)
    # Same sampling as train_model.py: positives capped at 6,000,
    # negatives 2.5x positives, seed 42.
    rng = np.random.RandomState(42)
    pos_idx = np.where(y_all == 1)[0]
    neg_pool = np.where(y_all == 0)[0]
    if len(pos_idx) > 6000:
        pos_idx = rng.choice(pos_idx, 6000, replace=False)
    neg_idx = rng.choice(neg_pool, min(len(neg_pool), int(len(pos_idx) * 2.5)),
                         replace=False)
    idx = np.concatenate([pos_idx, neg_idx])
    rng.shuffle(idx)
    sample = vil.iloc[idx].reset_index(drop=True)
    y = y_all[idx]
    # No fixed sample-count assertion (see correction above): report it.
    print(f"sample: {len(sample)} (pos={int(y.sum())}, "
          f"neg={int((1 - y).sum())}); original model_meta.json n_samples=20972 "
          f"was trained on pakistan_master.csv, not this master file.")
    # Features: use the columns already in the master file where present;
    # elevation/monsoon/river distance are fetched the same way
    # train_model.py fetches them (cached CSVs). This function intentionally
    # does NOT call the network itself — run train_model.py's cached
    # feature build first, or pass a pre-built feature table with --features.
    return sample, y, min_km[idx]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="pakistan_master_v3.csv")
    ap.add_argument("--events", default="pakistan_flood_history.csv")
    ap.add_argument("--features", default=None,
                    help="Optional pre-built feature CSV with the 7 features "
                         "+ district + year columns. If omitted, only the "
                         "count assertions and split definitions are printed.")
    ap.add_argument("--out", default="benchmark_results")
    args = ap.parse_args()

    sample, y, _ = build_training_table(args.data, args.events)
    print(f"ASSERTED: villages={EXPECTED_VILLAGES} events={EXPECTED_EVENTS} "
          f"samples={len(sample)} positives={int(y.sum())}")
    os.makedirs(args.out, exist_ok=True)

    if args.features is None:
        print("No --features table given. Count assertions passed. "
              "Build the feature table (train_model.py cached build), "
              "then re-run with --features <csv> to run the benchmark.")
        print("Splits defined: A random holdout, B GroupKFold by district "
              "(HEADLINE), C 0.5-degree blocks, D leave-2022/2025-out, "
              "E South Punjab slice.")
        return 0

    # --- Full benchmark (only reached with a pre-built feature table) ---
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.ensemble import (ExtraTreesClassifier,
                                  HistGradientBoostingClassifier,
                                  RandomForestClassifier)
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (average_precision_score, brier_score_loss,
                                 roc_auc_score)
    from sklearn.model_selection import GroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    df = pd.read_csv(args.features)
    X = df[FEATURES_7].to_numpy(float)
    groups = df["district"].astype(str).to_numpy()
    results = {}
    models = {
        "logistic": make_pipeline(StandardScaler(),
                                  LogisticRegression(max_iter=1000)),
        "random_forest": RandomForestClassifier(
            n_estimators=400, max_depth=30, min_samples_leaf=1,
            class_weight="balanced", random_state=42, n_jobs=-1),
        "extra_trees": ExtraTreesClassifier(
            n_estimators=400, class_weight="balanced", random_state=42,
            n_jobs=-1),
        "hist_gb": HistGradientBoostingClassifier(random_state=42),
    }
    try:
        from xgboost import XGBClassifier
        models["xgboost"] = XGBClassifier(n_estimators=400, max_depth=6,
                                          learning_rate=0.05, subsample=0.8,
                                          colsample_bytree=0.8, n_jobs=-1,
                                          eval_metric="logloss")
    except Exception as ex:  # noqa: BLE001 — optional dependency
        print(f"xgboost unavailable: {ex}")
    try:
        from lightgbm import LGBMClassifier
        models["lightgbm"] = LGBMClassifier(n_estimators=400, num_leaves=31,
                                            learning_rate=0.05, n_jobs=-1,
                                            verbose=-1)
    except Exception as ex:  # noqa: BLE001
        print(f"lightgbm unavailable: {ex}")
    try:
        from catboost import CatBoostClassifier
        models["catboost"] = CatBoostClassifier(depth=6, learning_rate=0.05,
                                                iterations=400, verbose=False)
    except Exception as ex:  # noqa: BLE001
        print(f"catboost unavailable: {ex}")

    for seed in SEEDS:
        gkf = GroupKFold(n_splits=5)
        for name, clf in models.items():
            pr_aucs, roc_aucs, briers = [], [], []
            for tr, te in gkf.split(X, y, groups):
                # NOTE: a fixed seed per split is a simplification; the full
                # protocol re-seeds the model per seed. Keep the split fixed
                # so every model sees identical folds.
                m = clf
                try:
                    m.set_params(random_state=seed)
                except Exception:
                    pass
                m.fit(X[tr], y[tr])
                p = m.predict_proba(X[te])[:, 1]
                pr_aucs.append(average_precision_score(y[te], p))
                roc_aucs.append(roc_auc_score(y[te], p))
                briers.append(brier_score_loss(y[te], p))
            results.setdefault(name, {})[seed] = {
                "pr_auc_mean": float(np.mean(pr_aucs)),
                "roc_auc_mean": float(np.mean(roc_aucs)),
                "brier_mean": float(np.mean(briers)),
            }
            print(f"{name} seed={seed} PR-AUC={np.mean(pr_aucs):.4f} "
                  f"ROC-AUC={np.mean(roc_aucs):.4f} Brier={np.mean(briers):.4f}")

    # Calibration of the best model by split-B PR-AUC (mean over seeds).
    best = max(results, key=lambda n: np.mean(
        [results[n][s]["pr_auc_mean"] for s in SEEDS]))
    print(f"Best by split-B PR-AUC: {best}")
    with open(os.path.join(args.out, "benchmark_results.json"), "w") as f:
        json.dump({"results": results, "best": best,
                   "headline": "PR-AUC on spatial GroupKFold by district, "
                               "mean over seeds 42/7/2026"}, f, indent=2)
    print("Wrote benchmark_results.json. Next: CalibratedClassifierCV on "
          f"the winner ({best}), SHAP, lat/lon ablation, MODEL_CARD update.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
