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
- Line status is as reported on 29 December 2026. Reports disagree on the start of Line 6.
