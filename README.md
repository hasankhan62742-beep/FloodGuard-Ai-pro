# 🌊 FloodGuard AI Pro — Flood Risk Prediction for Pakistan

> **Why was this made?**
> South Punjab floods roughly every 6–12 months. Districts along the Indus,
> Chenab, Ravi, Sutlej and Jhelum — Muzaffargarh, Dera Ghazi Khan, Rajanpur,
> Multan, Bahawalpur, Rahim Yar Khan, Lodhran, Khanewal, Vehari, Layyah,
> Bhakkar, Mianwali — flood again and again, and the Sulaiman Range hill
> torrents (Rod Kohi) flash-flood the Pachadh plain from the west in the same
> season. People had no way to check, **before the monsoon**, what the flood
> risk is for *their own village*.
>
> FloodGuard AI Pro was made so that **anyone in Pakistan — any village, any
> city, any small town — can check the flood risk of their own place, in
> Urdu or English, from a phone, for free, and plan before the water comes.**
> It is a planning tool, not an emergency warning system.
> ⚠️ **Not for emergency use — always follow official PDMA / NDMA alerts.**

**Live app:** https://floodguard-ai-pro-ttbfdgudzbsxpe2sjk5vmv.streamlit.app/

## What it does

- **Village-level flood-risk prediction** — 56,615 settlements of Pakistan
  (all villages, cities and small towns in `pakistan_master_v3.csv`), trained
  on 79 historical Pakistan flood events (2006–2025).
- **Google Maps / interactive map** — tap your location on the map, or search
  your village by name, or use GPS. The exact village, tehsil and district
  are shown.
- **Accurate live weather** — temperature, rain now, rain in the next 3 hours,
  7-day rain forecast (Open-Meteo, free, no key).
- **Air quality** — PM2.5, PM10, US/EU AQI (Open-Meteo Air Quality).
- **Live elevation** — Open-Meteo elevation API, per query.
- **Rivers** — GloFAS river discharge and FFD bulletins (see `advisory.py`).
- **Satellite view** — NASA GIBS satellite imagery.
- **District dashboard** — district-level risk overview.
- **Urdu voice** — hear your result in Urdu (gTTS).
- **PDF + CSV report** — download your result and share it.
- **Community reports** — report a flood near you (Telegram, when configured).
- **Rod Kohi / Sulaiman** — hill-torrent risk features for the Pachadh plain
  (see `rod_kohi.py` and `rod-kohi-sulaiman-research-2026-12-11.md`).

## The model (honest summary)

- RandomForestClassifier, 400 trees, 7 features: latitude, longitude,
  elevation_m, population, river_dist_km, monsoon_mean_mm,
  monsoon_trend_mm_yr.
- Training: 20,972 samples, 79 events, positive rate 28.57%.
- Random holdout: accuracy 0.985, ROC-AUC 0.9992 — **documented as optimistic**
  (latitude/longitude partly memorise event geography; labels are 15 km
  proximity, not observed per-village outcomes). See `MODEL_CARD.md` for the
  honest spatial-validation plan and the benchmark against XGBoost, LightGBM
  and CatBoost.
- Full details: [`MODEL_CARD.md`](MODEL_CARD.md),
  [`model-upgrade-plan-2026-12-11.md`](model-upgrade-plan-2026-12-11.md).

## Project structure

```
app.py                  Main Streamlit app
train_model.py          Training script (2026 national model)
src/benchmark.py        Benchmark: RF / XGBoost / LightGBM / CatBoost,
                        spatial CV, calibration, SHAP (prepared, see note)
rod_kohi.py             Rod Kohi / Sulaiman hill-torrent features
advisory.py             Soil, crop advice, rivers, satellite
dashboard.py            District risk dashboard
forecast.py             7-day rain forecast
geocode.py              Reverse geocoding (village name from coordinates)
official.py             NDMA / PDMA official alerts
reports.py              Community flood reports (Telegram)
voice.py                Urdu voice readout
share_image.py          Shareable result card
pakistan_master_v3.csv  56,615 settlements
pakistan_flood_history.csv  79 flood events (2006–2025)
model_meta.json         Model metadata, metrics, limitations
floodguard_model_2026.joblib  Trained model (real file, NOT Git LFS —
                        see "Deployment" below)
```

## Run locally

```bash
pip install -r requirements-pinned.txt
streamlit run app.py
```

Then open the app, tap your village on the map (or search it), and press
**Check FloodGuard Risk**.

## Deployment (Streamlit Cloud)

Deploy from **`hasankhan62742-beep/FloodGuard-Ai-pro`, branch `main`**.
Important, learned from the December 2026 outage:

1. **The model file must be a real file, not Git LFS.** Streamlit Cloud does
   not reliably pull LFS objects, so the deployed file was a ~130-byte
   pointer, `joblib.load()` failed, and the app showed both "model not
   found" and "2026 model active" at once. The fix: delete the
   `*.joblib filter=lfs` line from `.gitattributes` and commit the real
   `floodguard_model_2026.joblib` (7.2 MB local / 31.2 MB GitHub object,
   both far under GitHub's 100 MB limit).
2. **Pin the requirements** (`requirements-pinned.txt`) — unpinned
   `scikit-learn>=1.3` / `numpy>=1.26` lets Streamlit install a new version
   that cannot unpickle a model saved on 2 Oct 2026.
3. **Banner rule:** "2026 national model active" is shown only when
   `load_model()` actually succeeds, never on file existence alone.
   When the model cannot load, the gauge/map/PDF are labelled **DEMO**.

## APK / phone app (PWA)

The app is a web app that installs on a phone like an app — see
[`pwa/README.md`](pwa/README.md). It contains the installable PWA manifest,
service worker, and a prepared APK build script (Trusted Web Activity via
Bubblewrap). No Play Store account is needed to install the PWA from the
live link; the APK step needs Android tooling (see the PWA README).

## Data — how big is it, and what is still missing?

- Villages: 56,615 settlements in the app today. GeoNames lists ~150,396
  populated places nationally (62,918 in Punjab) — see
  `data-expansion-research-2026-12-11.md` for the expansion plan and the
  honest definition problem (mouza vs settlement).
- Flood events: 79 episodes (2006–2025). DesInventar Pakistan has 2,905
  district-level datacards (2,105 flood + 800 flash flood) — the real
  expansion is district-level splits, especially 2025 (1,037 deaths,
  4,500+ Punjab villages) and the 2023 Sutlej floods.
- Rod Kohi: no ready dataset exists (0 GitHub repos). The 13 major torrents
  are named and mapped in the research file; features are computed from
  open DEM + rainfall data. See
  `rod-kohi-sulaiman-research-2026-12-11.md`.

## Research behind this build

- `world-best-flood-repos-research-2026-12-11.md` — world's best flood repos
  ranked by stars: Google FloodHub / OpenHydroNet (376★), neuralhydrology
  (607★), flow-forecast (2,311★), FSM-PK (Pakistan, LightGBM 0.85),
  FloodML-Geo (spatial validation gold standard).
- `research-best-repos-2026-12-11.md`, `model-upgrade-plan-2026-12-11.md`,
  `data-expansion-research-2026-12-11.md`,
  `rod-kohi-sulaiman-research-2026-12-11.md`.

## Disclaimer

FloodGuard AI Pro is a **planning tool**. Flood-risk probabilities are
model estimates from historical proximity labels, not guarantees and not
official warnings. In an emergency, follow **PDMA / NDMA** warnings only.
No customer, revenue or accuracy figure in this repo is invented — every
number traces to `model_meta.json` or a named source in the research files.

## Licence

MIT — see `LICENSE` (to be added on push; see `FULL_BUILD_REPORT_2026-12-11.md`).
