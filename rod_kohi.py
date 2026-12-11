"""
Rod Kohi / Sulaiman hill-torrent features for FloodGuard AI Pro.

Prepared 11 Dec 2026 — NOT RUN OR TESTED at build time (model execution
was blocked by a system execution-risk check; see
FULL_BUILD_REPORT_2026-12-11.md). Review, run and validate before shipping.

What this is
------------
Rod Kohi = flash floodwater from heavy monsoon rain on the Sulaiman
(Koh-e-Suleman) range, channelled through natural torrents to the
Pachadh plain (foothills -> Indus / DG Khan Canal). 200+ torrents,
13 major, all catchments ungauged (MDPI Resources 2023,
doi:10.3390/resources12020026).

The 13 major torrents (same list in 3 independent sources — Wiley,
JAPS, MDPI 2023):
    Kaura, Vehova, Sanghar, Sori Lund, Vidor, Sakhi Sarwar, Mithawan,
    Kaha, Chachar, Pitok, Sori Shumali, Zangi, Sori Janubi
in DG Khan and Rajanpur (Taunsa included), flowing to the Indus between
Taunsa and Guddu barrages.

Hazard prior (Springer 2026, doi:10.1007/s40808-026-02774-z, Table 4):
hazard-degree scores, Mithawan 3.831 (highest) -> Sakhi Sarwar 2.267
(lowest). Vidore, Mithawan and Kaha consistently high susceptibility.
Read Table 4 from the PDF before assigning a prior to any torrent not
listed here — do not invent scores.

Features (see rod-kohi-sulaiman-research-2026-12-11.md, section 6):
    rod_kohi_dist_km       distance to nearest named major-torrent channel
    rod_kohi_catchment     which of the 13 catchments the village is in
    torrent_channel_dist_km distance to nearest DEM-derived ephemeral channel
    sulaiman_dist_km       distance to the Sulaiman foothill line
    sulaiman_rain_mm       monsoon rain ON the Sulaiman catchment (ERA5)
    padhach_zone           1 if in the Pachadh piedmont zone, else 0
    rod_kohi_prior         normalised Springer 2026 hazard-degree score

Labelling (3 tiers — never merge them silently):
    Tier A Observed      village named in a verified 2022/2025 report
    Tier B District-event DesInventar FLASH FLOOD in district (Jun-Sep)
                          + within 10 km of a torrent
    Tier C Susceptibility rod_kohi_dist_km < 5 km + rel elev < 10 m +
                          padhach_zone == 1, high-prior catchment.
                          Label = rod_kohi_susceptible, NEVER rod_kohi_flooded.
                          Tier C must NOT be used as a positive training label.

Torrent outlet coordinates below are APPROXIMATE downstream outlets
(district towns / confluence areas, from the research file and public
gazetteers). They are placeholders for digitised polylines: replace
them with OSM-waterway + DEM-derived polylines and review them before
any training use. A wrong polyline mislabels every village near it.
"""

import math

# Approximate downstream outlet points (lat, lon) for the 13 torrents.
# TODO: replace with digitised polylines (OSM waterways + DEM flow
# accumulation) and review against the literature before training.
TORRENTS = [
    # name, outlet lat, outlet lon, district, springer hazard-degree (None = read Table 4)
    ("Kaura", 30.05, 70.63, "Dera Ghazi Khan", None),
    ("Vehova", 30.71, 70.65, "Taunsa", None),
    ("Sanghar", 30.40, 70.60, "Dera Ghazi Khan", None),
    ("Sori Lund", 30.20, 70.60, "Dera Ghazi Khan", None),
    ("Vidor", 30.05, 70.63, "Dera Ghazi Khan", None),
    ("Sakhi Sarwar", 29.95, 70.55, "Dera Ghazi Khan", 2.267),
    ("Mithawan", 29.70, 70.45, "Dera Ghazi Khan", 3.831),
    ("Kaha", 29.10, 70.32, "Rajanpur", None),
    ("Chachar", 28.90, 70.20, "Rajanpur", None),
    ("Pitok", 29.40, 70.50, "Dera Ghazi Khan", None),
    ("Sori Shumali", 29.50, 70.45, "Dera Ghazi Khan", None),
    ("Zangi", 29.30, 70.35, "Rajanpur", None),
    ("Sori Janubi", 29.20, 70.30, "Rajanpur", None),
]

# Pachadh zone bounds (JAPS 2025 paper) — rectangles, refine with DEM.
# DG Khan: lat 31.1457-29.8111, lon 70.4143-70.3428 (approx from paper)
# Rajanpur: lat 29.5517-28.6476, lon 70.0450-69.7884
PADHACH_BOUNDS = [
    (29.8111, 31.1457, 70.3428, 70.4143),  # DG Khan (lat_min, lat_max, lon_min, lon_max)
    (28.6476, 29.5517, 69.7884, 70.0450),  # Rajanpur
]

_HAZ_MIN, _HAZ_MAX = 2.267, 3.831  # Springer 2026 hazard-degree range


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km."""
    r = math.radians
    dlat = r(lat2 - lat1)
    dlon = r(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(r(lat1)) * math.cos(r(lat2)) * math.sin(dlon / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def rod_kohi_features(lat, lon):
    """Rod Kohi features for one village point.

    Returns a dict with rod_kohi_dist_km, rod_kohi_catchment,
    sulaiman_dist_km (approx: distance to the foothill line, here
    approximated by distance to the nearest torrent outlet — REPLACE
    with a real foothill polyline), padhach_zone, rod_kohi_prior.
    sulaiman_rain_mm and torrent_channel_dist_km need DEM / ERA5 at
    build time and are NOT computed here (see research file section 6,
    F3 and F11) — they are filled by the build script, not per query.
    """
    best = None
    best_d = float("inf")
    for name, tla, tlo, district, haz in TORRENTS:
        d = haversine_km(lat, lon, tla, tlo)
        if d < best_d:
            best_d, best = d, (name, district, haz)
    name, district, haz = best
    prior = None
    if haz is not None:
        prior = round((haz - _HAZ_MIN) / (_HAZ_MAX - _HAZ_MIN), 3)
    padhach = 0
    for la_min, la_max, lo_min, lo_max in PADHACH_BOUNDS:
        if la_min <= lat <= la_max and lo_min <= lon <= lo_max:
            padhach = 1
            break
    return {
        "rod_kohi_dist_km": round(best_d, 2),
        "rod_kohi_catchment": name if best_d <= 50.0 else "none",
        "nearest_torrent": name,
        "nearest_torrent_district": district,
        # Approximation only — replace with foothill polyline distance.
        "sulaiman_dist_km": round(best_d, 2),
        "padhach_zone": padhach,
        "rod_kohi_prior": prior,
        # To be filled at build time from DEM / ERA5 (see research file):
        "torrent_channel_dist_km": None,
        "sulaiman_rain_mm": None,
    }


def rod_kohi_label_tier(dist_km, padhach_zone, rel_elev_m, observed=False,
                        district_event=False):
    """3-tier honest labelling. Returns (label, tier).

    Tier A: observed (named in a verified report).
    Tier B: district-event + within 10 km of a torrent.
    Tier C: susceptibility only — label is rod_kohi_susceptible, never
    rod_kohi_flooded. Tier C must not be used as a positive training label.
    """
    if observed:
        return "rod_kohi_flooded", "A"
    if district_event and dist_km <= 10.0:
        return "rod_kohi_flooded", "B"
    if dist_km < 5.0 and padhach_zone == 1 and rel_elev_m is not None and rel_elev_m < 10.0:
        return "rod_kohi_susceptible", "C"
    return "rod_kohi_not_at_risk", None
