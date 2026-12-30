# Method and limits

## Walking area

1. Streets: the OSMnx "walk" network from OpenStreetMap.
2. Start points: the station, plus mapped subway entrances within 250 m.
3. The walk from a start point to the nearest street counts towards the 1000 m.
4. Shortest paths along the streets (Dijkstra), cut at 1000 m, including part of a street segment.
5. Area: reachable streets widened by 50 m, clipped to the 1000 m circle, gaps under 2 ha filled.
6. `share_of_circle` is that area divided by the circle's area.

All values are in `config.yaml`. Projection: UTM 48N (EPSG:32648).

## Check

On an artificial 50 m grid the walk ends at exactly 1000 m, and the area is close to the expected 2 km² diamond
(a 1 km circle is 3.14 km²). See `tests/test_walk.py`.

## Limits

- Not yet run on real data.
- OpenStreetMap can miss stations, footbridges and alleys, or lag behind the news, most of all for planned lines.
- Stations not yet built are measured on today's streets.
- Crossing difficulty, footpath quality, heat and flooding are ignored.
- It measures area, not the number of residents.
- Line status is as reported on 29 or 30 December 2026 (`checked_on`). Reports disagree on the start of Line 6 and on
  the opening year of Line 12.

## Line table and diagram

- Lines are numbered as in the 2025-2050 master plan. Older reports number some differently: the Binh Duong New City
  line they call Line 1 is Line 17 here, and Thu Dau Mot - Tao Dan is Line 3.
- The plan's decision text was not read; numbers, routes and dates come from press reports of it.
- `plan_2050_lines.csv` was read by hand from the 18 line panels of the VnExpress lookup page. Its map shapes were not
  collected: the page calls its drawings illustrative, and they are the publisher's work. Place names are not
  coordinates, and many of them are wards rather than stations.
- `length_km` is filled only where a source gave it. For Lines 15, 16 and 18 no completion date was given, so the
  plan's 2050 end date is used.
- Diagram positions were placed by hand with the centre enlarged. They are not coordinates.
