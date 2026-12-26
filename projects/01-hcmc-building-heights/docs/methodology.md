# Methodology

## Study area and grid

A frame of 11.3 km² around the old District 1. The grid is Web Mercator (EPSG:3857) at map zoom 16. Web Mercator
stretches distances by about 1.8% at this latitude, so every length and area is multiplied by cos(10.7765°). One pixel
is 2.35 m on the ground. The dataset itself resolves about 4 m.

## How the raw heights were collected

They were read from Google's public Earth Engine demo app on 26 December 2026, using the 2023 layer.

- **Below 30 m:** the app's colours were converted back to metres. For 24 points checked with the app's value
  inspector, the mean difference was 1.2 m.
- **30 m and above:** the app shows one flat colour, so 740 points were read with the inspector and interpolated
  inside each block of tall buildings.
- **Small tall blocks with no reading:** set to 31 m, which puts them in the 10–18 floor group.

The four images in `data/raw/captures` hold the result as grey levels. The collection was done in a browser and the
740 readings were not kept as a table, so this one step cannot be re-run from the repo. Use the Earth Engine export
for a fully repeatable source.

## Steps

| Step | What it does |
|---|---|
| `ingest` | Decodes the captures, or reprojects a GeoTIFF, to metres on the grid |
| `process` | Removes pixels over water, applies a 5 × 5 median filter, assigns five floor groups |
| `analyze` | Ward shares, tall clusters, 100 m grid, hotspots, distance to main roads |
| `validate` | Compares heights with floor counts in OpenStreetMap |
| `web` | Writes the files in `site/data` and the step images |
| `poster` | Draws the printable map |

## Metres to floors

One floor is taken as 3.3 m. The breaks are 8.25, 15, 30 and 60 m, for 1–2, 3–4, 5–9, 10–18 and more than 18 floors.
Offices have taller floors than shophouses, so the web map has a slider to test 3.0 to 4.0 m.

## Hotspots

For every pixel: the share of ground within 150 m that is under buildings of 30 m or more. The five highest peaks at
least 255 m apart are kept.

## Accuracy

Against 69 buildings with a floor count in OpenStreetMap: 34 fall in the same group (1–4, 5–9, 10–18, over 18), 60 are
within one group, and 15 of 18 buildings over 18 floors are found. The middle groups are the least certain.

## Limits

- Heights stop at 100 m, so the tallest towers cannot be ranked.
- Google measured height accuracy in North America, Europe and Japan, and warns of large errors for tall buildings elsewhere.
- Wards marked `fully_in_frame = false` are cut by the frame, so their figures cover only the visible part.
- OpenStreetMap shapes were simplified to about 2 to 5 m.
- The data is from 2023. Newer buildings are missing.
