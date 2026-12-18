#!/usr/bin/env python3
"""Build usps_zip3_shapes.geojson: one feature per 3-digit ZIP prefix (ZIP3).

Source: US Census Bureau 2020 ZIP Code Tabulation Areas, cartographic boundary file
cb_2020_us_zcta520_500k (1:500,000). ZCTAs are merged by their first three digits.

Usage:
    python3 build_zip3_shapes.py [--zcta-zip cb_2020_us_zcta520_500k.zip] [--tolerance 0.002]
                                 [--zone-chart-zip3s zip3s.txt] [--out usps_zip3_shapes.geojson]

--zone-chart-zip3s: optional text file, one ZIP3 per line, the origin ZIP3s present in the
USPS Domestic Zone Chart; adds an in_zone_chart property to each feature.

Requires: pyshp, shapely.
"""
import argparse, io, json, sys, urllib.request, zipfile
from collections import defaultdict

import shapefile  # pyshp
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

URL = "https://www2.census.gov/geo/tiger/GENZ2020/shp/cb_2020_us_zcta520_500k.zip"


def round_coords(obj, nd):
    if isinstance(obj, (list, tuple)):
        if obj and isinstance(obj[0], (int, float)):
            return [round(obj[0], nd), round(obj[1], nd)]
        return [round_coords(x, nd) for x in obj]
    return obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zcta-zip", help="local copy of the Census zip; downloaded when omitted")
    ap.add_argument("--tolerance", type=float, default=0.01, help="simplify tolerance in degrees (0.01 gives about 3 MB)")
    ap.add_argument("--decimals", type=int, default=4)
    ap.add_argument("--zone-chart-zip3s")
    ap.add_argument("--out", default="usps_zip3_shapes.geojson")
    a = ap.parse_args()

    if a.zcta_zip:
        data = open(a.zcta_zip, "rb").read()
    else:
        print("downloading", URL, file=sys.stderr)
        data = urllib.request.urlopen(URL, timeout=120).read()
    z = zipfile.ZipFile(io.BytesIO(data))
    base = next(n[:-4] for n in z.namelist() if n.endswith(".shp"))
    r = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")),
                         shx=io.BytesIO(z.read(base + ".shx")))
    fields = [f[0] for f in r.fields[1:]]
    zcta_field = next(f for f in fields if f.startswith("ZCTA5"))
    groups = defaultdict(list)
    for sr in r.iterShapeRecords():
        zcta = sr.record[fields.index(zcta_field)]
        groups[zcta[:3]].append(shape(sr.shape.__geo_interface__))
    print(len(groups), "ZIP3 groups from", sum(len(v) for v in groups.values()), "ZCTAs", file=sys.stderr)

    chart = None
    if a.zone_chart_zip3s:
        chart = {l.strip() for l in open(a.zone_chart_zip3s) if l.strip()}

    feats = []
    for zip3 in sorted(groups):
        geom = unary_union(groups[zip3]).simplify(a.tolerance, preserve_topology=True)
        props = {"zip3": zip3}
        if chart is not None:
            props["in_zone_chart"] = zip3 in chart
        g = mapping(geom)
        g["coordinates"] = round_coords(g["coordinates"], a.decimals)
        feats.append({"type": "Feature", "properties": props, "geometry": g})
    out = {"type": "FeatureCollection", "features": feats}
    with open(a.out, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print("wrote", a.out, len(feats), "features", file=sys.stderr)


if __name__ == "__main__":
    main()
