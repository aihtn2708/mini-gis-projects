# Station snapshot

`stations.csv` holds station positions from OpenStreetMap, read on 29 December 2026
(data timestamp 2026-12-29T04:35Z) from the public Overpass mirror
`overpass.private.coffee`. © OpenStreetMap contributors, ODbL.

The values were **copied by hand from the server's response**, not downloaded to a file.
Check them against `https://www.openstreetmap.org/<osm_type>/<osm_id>`.

- For a `way`, the position is the centre of the station outline.
- `status`, `line`, `order`, `used` and `note` were added by this project.
- No Line 2 station appeared in the station search.
- There are no streets or track shapes here. `python -m pipeline collect` gets those,
  and the pipeline then ignores this folder.
