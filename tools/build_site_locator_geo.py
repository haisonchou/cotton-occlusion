"""Build the compact site-locator GeoJSON from Natural Earth (public domain).

Inputs (downloaded on first run):
  ne_110m_admin_0_countries.geojson
  ne_50m_admin_1_states_provinces.geojson

Output:
  data/geo/site_locator.geojson
    - xinjiang: Xinjiang province polygon (50m)
    - context:  neighbouring countries intersecting the map window (110m)

Natural Earth is public domain (https://www.naturalearthdata.com/about/terms-of-use/).
Run from the repository root:

    python tools/build_site_locator_geo.py
"""

from __future__ import annotations

import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "geo", "_ne")
OUT = os.path.join(ROOT, "data", "geo", "site_locator.geojson")

URLS = {
    "ne_110m_admin_0_countries.geojson":
        "https://cdn.jsdelivr.net/gh/nvkelso/natural-earth-vector@master/"
        "geojson/ne_110m_admin_0_countries.geojson",
    "ne_50m_admin_1_states_provinces.geojson":
        "https://cdn.jsdelivr.net/gh/nvkelso/natural-earth-vector@master/"
        "geojson/ne_50m_admin_1_states_provinces.geojson",
}

# window around Xinjiang used by the locator figure
LON0, LON1, LAT0, LAT1 = 70.0, 100.0, 30.0, 52.0


def fetch(name):
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        print("downloading", name)
        urllib.request.urlretrieve(URLS[name], path)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def bbox(geom):
    xs, ys = [], []
    for ring in rings(geom):
        for x, y in ring:
            xs.append(x)
            ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def rings(geom):
    t = geom["type"]
    coords = geom["coordinates"]
    if t == "Polygon":
        yield coords[0]
    elif t == "MultiPolygon":
        for poly in coords:
            yield poly[0]
    else:
        raise ValueError(t)


def round_geom(geom, nd=3):
    t = geom["type"]
    coords = geom["coordinates"]

    def rec(c):
        if isinstance(c, (int, float)):
            return round(float(c), nd)
        return [rec(x) for x in c]

    return {"type": t, "coordinates": rec(coords)}


def main():
    countries = fetch("ne_110m_admin_0_countries.geojson")["features"]
    provinces = fetch("ne_50m_admin_1_states_provinces.geojson")["features"]

    xinjiang = next(
        f for f in provinces
        if f["properties"].get("admin") == "China"
        and f["properties"].get("name") == "Xinjiang"
    )

    context = []
    for f in countries:
        p = f["properties"]
        admin = p.get("ADMIN", "")
        if admin in ("China", "Taiwan", "Antarctica"):
            continue
        x0, y0, x1, y1 = bbox(f["geometry"])
        if x1 < LON0 or x0 > LON1 or y1 < LAT0 or y0 > LAT1:
            continue
        context.append({
            "type": "Feature",
            "properties": {"name": admin},
            "geometry": round_geom(f["geometry"]),
        })

    out = {
        "type": "FeatureCollection",
        "name": "site_locator",
        "attribution": "Natural Earth (public domain), naturalearthdata.com",
        "features": [
            {
                "type": "Feature",
                "properties": {"name": "Xinjiang", "role": "site_province"},
                "geometry": round_geom(xinjiang["geometry"]),
            },
            *context,
        ],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(out['features'])} features -> {OUT}")
    print("context:", ", ".join(f["properties"]["name"] for f in context))


if __name__ == "__main__":
    main()
