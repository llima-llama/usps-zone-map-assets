# USPS zone map assets

Public map assets for the ClearJet **USPS Zone Mapper** Omni dashboard. Nothing here is ClearJet data: the shapes are US Census Bureau boundaries.

## usps_zip3_shapes.geojson

One feature per 3-digit ZIP prefix (ZIP3), the grain of the USPS Domestic Zone Chart. 896 features, about 3.9 MB.

- Source: Census 2020 ZIP Code Tabulation Areas, cartographic boundary file `cb_2020_us_zcta520_500k` (1:500,000), merged by first three digits, simplified, coordinates rounded to 4 decimals.
- Properties: `zip3` (string, e.g. `"900"`), `in_zone_chart` (true when the ZIP3 is an origin in the USPS zone chart).
- ZIP3s with no Census shape (APO/FPO, single-organization and PO-box-only prefixes) are absent; they hold no population.

Used by Omni as **Region map → Custom → GeoJSON**, region property `zip3`:

```
https://raw.githubusercontent.com/llima-llama/usps-zone-map-assets/main/usps_zip3_shapes.geojson
```

## Rebuild

```bash
pip install pyshp shapely
python3 build_zip3_shapes.py --zone-chart-zip3s zone_chart_zip3s.txt
```

Downloads the Census file (about 60 MB) and writes `usps_zip3_shapes.geojson` in about a minute. Verified December 18, 2026: the rebuild gives the same 896 ZIP3s as the committed file; the default tolerance 0.01 gives about 3.2 MB (the committed file used a slightly finer one, 3.9 MB). Re-run when the Census publishes new ZCTA boundaries (decennial).
