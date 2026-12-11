"""
FloodGuard AI Pro — data expansion (PREPARED, NOT RUN).

Prepared 11 Dec 2026 from data-expansion-research-2026-12-11.md.
Do NOT run blindly: Phase 0 audit first (count master v3 by province /
district; audit the 79 events against DFO). Abort criteria are in the
research file, section 7.

Step 1 — villages (GeoNames Pakistan, CC BY 4.0, ~150,396 places):
    1. Download https://download.geonames.org/export/dump/PK.txt
       (tab-separated; columns: geonameid, name, asciiname, alternatenames,
       latitude, longitude, feature class, feature code, country, admin1-4,
       population, elevation, ...). See https://www.geonames.org/ for the
       exact column spec — verify it before parsing.
    2. Keep feature class P (populated place); drop PPLQ (abandoned) and
       PPLW (destroyed) to a separate file; flag PPLX (section) as
       "section, not standalone village".
    3. Spatial-join every row to HDX COD-AB district/tehsil polygons
       (2026 boundaries) -> district_2026, tehsil_2026. Keep GeoNames
       admin codes as admin_geonames. Store BOTH district_2023_census
       and district_2026 (Taunsa / Kot Addu were created 15 Oct 2022;
       2023 Census used the old 36-district boundaries).
    4. Dedupe against pakistan_master_v3.csv: same normalised name
       (lowercase, strip spaces/hyphens, strip Basti/Mouza/Chak/Jhok
       prefixes into a `prefix` field) + within 500 m, or same lat/lon
       within 0.005 deg -> merge, keep the richer row, log in dedupe_log.csv.
    5. Merge HOT/OSM names: add name_ur + admin pcodes where an OSM point
       matches within 500 m. OSM-only rows enter as source=osm, confidence=medium.
    6. PBS mouza check: per district, compare settlement count vs Mouza
       Census 2020 mouza count; flag districts where settlements < mouzas.
    Output: pakistan_master_v4.csv with a `source` column per row
    (v3 / geonames / osm / nga) and a `confidence` flag.
    Expected arithmetic (research file): GeoNames 150,396 - 56,615 =
    ~93,781 places not in v3 nationally; Punjab 62,918 - 56,615 = 6,303
    missing in Punjab IF v3 is Punjab-only. Count v3 by province FIRST.

Step 2 — flood events (district splits, not new national episodes):
    1. DFO v0.9.0 (Zenodo doi:10.5281/zenodo.19288171, CC0) -> Pakistan
       filter -> add any 2006-23 episode not in the 79 (expect few).
    2. 2024 + 2025 from NDMA sitreps + OCHA Flash Updates, as SEPARATE
       rows: Feb 2024, Apr 2024 (99 deaths), Jun 2025 Swat, 15 Aug 2025
       Buner cloudburst, 22 Aug 2025 Ghizer GLOF, Aug-Sep 2025 Punjab
       rivers (Chenab 2,334 villages, Sutlej 672, Ravi 1,482; >4,500 total).
    3. District splits for 2022 and 2025: one row per affected South
       Punjab district per episode (centroid = affected-village cluster
       centroid from the PDMA village list, not a national centroid).
    4. DesInventar (2,105 flood + 800 flash flood datacards): add ONLY
       after dedupe — one row per district per monsoon season,
       source=desinventar, precision=district, dedupe_group linking it
       to its DFO episode. Never let DesInventar rows become independent
       village-level training positives.
    5. Footprints where available: Global Flood Database polygons
       (2000-2018) + VIIRS 2025 water extent -> observed_flooded=1 with
       evidence=footprint (the long-term replacement for proximity labels).

Step 3 — re-label: KEEP the 15 km proximity baseline for comparability.
Add, do not replace: fsm_pk_class, dist_river_m / dist_drainage_m
(from FSM-PK rasters), observed_flooded, events_within_15km (count),
years_since_last_flood. Report proximity vs footprint agreement; if
they disagree for >20% of villages, the proximity label is the problem.

No counts, events or villages in this script are invented — every source
is named in data-expansion-research-2026-12-11.md, section 6.
"""

# This file is a specification + checklist, not an executable pipeline.
# The executable version is built after Phase 0 audit passes, with the
# downloaded GeoNames / DFO / DesInventar files in hand.
GEONAMES_PK_URL = "https://download.geonames.org/export/dump/PK.txt"
DFO_ZENODO_DOI = "10.5281/zenodo.19288171"
DESINVENTAR_URL = ("https://www.desinventar.net/DesInventar/"
                   "profiletab.jsp?countrycode=pak&continue=y")
FSM_PK_RASTERS_DOI = "10.5281/zenodo.20200725"
VIIRS_2025_DOI = "10.5281/zenodo.24146422"
