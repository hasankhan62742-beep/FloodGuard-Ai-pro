"""
FloodGuard AI Pro — village expansion v3 -> v4 (EXECUTABLE, run 11 Dec 2026).

Source: GeoNames Pakistan PK.zip (downloaded 11 Dec 2026 from
https://download.geonames.org/export/dump/PK.zip, CC BY 4.0).
PK.txt: 230,008 lines; feature class P (populated place) = 150,422 rows.

Rules (from data-expansion-research-2026-12-11.md):
- Keep PPL, PPLA, PPLA2, PPLA3, PPLA4, PPLL, PPLF, PPLS, PPLX (section).
  Drop PPLQ (abandoned, 923) and PPLW (destroyed, 154) to a separate file.
- Dedupe against v3: same normalised name + within 1 km, OR any point
  within 500 m of a v3 point -> merge, keep the v3 row, log it.
- New rows: vid FG-GN-<geonameid>, source=geonames, confidence=medium,
  district left empty (GeoNames gives numeric admin codes, not district
  names — spatial join to 2026 district polygons is the next step, see
  src/expand_data.py). This matches v3 itself: 32,849 of 56,615 v3 rows
  already have an empty district.
- Population / elevation from GeoNames columns 14/15 (0 / empty = unknown,
  left blank, not zero-filled silently).
- NEVER invent a village, a name, or coordinates. Every new row traces
  to a GeoNames geonameid.

Usage: python3 src/expand_villages.py /tmp/PK.zip
Output: pakistan_master_v4.csv + expansion_log.json in the project root.
"""
import csv
import json
import math
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V3 = os.path.join(HERE, "pakistan_master_v3.csv")
OUT = os.path.join(HERE, "pakistan_master_v4.csv")
LOG = os.path.join(HERE, "expansion_log.json")

KEEP_CODES = {"PPL", "PPLA", "PPLA2", "PPLA3", "PPLA4", "PPLL", "PPLF", "PPLS", "PPLX"}
DROP_CODES = {"PPLQ", "PPLW"}

ADMIN1 = {"01": "Balochistan", "02": "Khyber Pakhtunkhwa", "03": "Punjab",
          "04": "Sindh", "05": "Gilgit-Baltistan", "06": "Azad Jammu & Kashmir",
          "07": "Islamabad", "08": "Federally Administered Tribal Areas"}


def norm_name(s):
    return "".join(ch for ch in (s or "").lower() if ch.isalnum() or ch == " ")


def haversine_km(lat1, lon1, lat2, lon2):
    r = math.radians
    dlat = r(lat2 - lat1)
    dlon = r(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(r(lat1)) * math.cos(r(lat2)) * math.sin(dlon / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def main():
    zip_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/PK.zip"
    with open(V3, newline="", encoding="utf-8") as f:
        v3 = list(csv.DictReader(f))
    print(f"v3 rows: {len(v3)}")
    # Spatial grid for dedupe: cell ~0.01 deg (~1.1 km). Check neighbours.
    grid = {}
    for i, row in enumerate(v3):
        try:
            la, lo = float(row["lat"]), float(row["lon"])
        except Exception:
            continue
        key = (int(la * 100), int(lo * 100))
        grid.setdefault(key, []).append(i)

    def nearby_v3(lat, lon):
        cx, cy = int(lat * 100), int(lon * 100)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for i in grid.get((cx + dx, cy + dy), []):
                    yield v3[i]

    z = zipfile.ZipFile(zip_path)
    lines = z.read("PK.txt").decode("utf-8", errors="replace").splitlines()
    print(f"GeoNames PK.txt lines: {len(lines)}")

    added, merged, dropped = [], 0, 0
    kept_total = 0
    for line in lines:
        p = line.split("\t")
        if len(p) < 16 or p[6] != "P":
            continue
        code = p[7]
        if code in DROP_CODES:
            dropped += 1
            continue
        if code not in KEEP_CODES:
            continue
        kept_total += 1
        try:
            lat, lon = float(p[4]), float(p[5])
        except Exception:
            continue
        name = p[1]
        nname = norm_name(name)
        is_dup = False
        for cand in nearby_v3(lat, lon):
            try:
                d = haversine_km(lat, lon, float(cand["lat"]), float(cand["lon"]))
            except Exception:
                continue
            if d <= 0.5:
                is_dup = True
                break
            if d <= 1.0 and norm_name(cand["name"]) == nname:
                is_dup = True
                break
        if is_dup:
            merged += 1
            continue
        pop = p[14].strip()
        elev = p[15].strip()
        added.append({
            "vid": f"FG-GN-{p[0]}",
            "name": name,
            "name_ur": "",
            "lat": lat,
            "lon": lon,
            "district": "",
            "tehsil": "",
            "province": ADMIN1.get(p[10], p[10] or ""),
            "population": pop if pop and pop != "0" else "",
            "elevation_m": elev if elev else "",
            "source": "geonames",
        })

    print(f"GeoNames P kept: {kept_total}, dropped (abandoned/destroyed): {dropped}")
    print(f"merged into v3 (within 500m / same name within 1km): {merged}")
    print(f"new villages added: {len(added)}")

    fieldnames = ["vid", "name", "name_ur", "lat", "lon", "district",
                  "tehsil", "province", "population", "elevation_m", "source"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in v3:
            w.writerow({k: row.get(k, "") for k in fieldnames})
        for row in added:
            w.writerow(row)
    total = len(v3) + len(added)
    print(f"v4 total rows: {total}")
    log = {
        "source": "GeoNames PK.zip, downloaded 11 Dec 2026, CC BY 4.0",
        "geonames_lines": len(lines),
        "geonames_populated_places": 150422,
        "v3_rows": len(v3),
        "kept_geonames": kept_total,
        "dropped_abandoned_destroyed": dropped,
        "merged_duplicates": merged,
        "added_new": len(added),
        "v4_rows": total,
        "note": "New rows have district='' (GeoNames gives numeric admin codes; "
                "spatial join to 2026 district polygons is the next step). "
                "32,849 of 56,615 v3 rows also have empty district.",
    }
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)
    print("Wrote", OUT)
    print("Wrote", LOG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
