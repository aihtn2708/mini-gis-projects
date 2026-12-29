"""Streets reachable on foot from a station, measured along the street network."""
import networkx as nx
import shapely
from shapely.geometry import LineString
from shapely.ops import substring


class Streets:
    """Street segments with their end nodes: (u, v, LineString running u -> v), in metres."""

    def __init__(self, edges):
        self.edges = [e for e in edges if e[2].length > 0]
        self.tree = shapely.STRtree([e[2] for e in self.edges])

    def near(self, sources, radius):
        """A walk of `radius` metres cannot leave the circle of that radius, so only those segments matter."""
        hits = set()
        for p in sources:
            hits.update(self.tree.query(p, predicate="dwithin", distance=radius).tolist())
        return [self.edges[i] for i in sorted(hits)]


def walk_area(streets, sources, cfg):
    """Return (reachable line pieces, polygon), or ([], None) if no street is close enough.

    The walk from a source point to the nearest street counts towards the distance.
    """
    limit = cfg["distance_m"]
    edges = streets.near(sources, limit)
    if not edges:
        return [], None
    graph, tree = nx.Graph(), shapely.STRtree([e[2] for e in edges])
    for u, v, geom in edges:
        if not graph.has_edge(u, v) or geom.length < graph[u][v]["w"]:
            graph.add_edge(u, v, w=geom.length)

    start, reach = "start", []
    graph.add_node(start)
    for p in sources:
        u, v, geom = edges[int(tree.nearest(p))]
        gap, along, length = geom.distance(p), geom.project(p), geom.length
        if gap > cfg["max_snap_m"] or gap >= limit:
            continue
        for node, d in ((u, gap + along), (v, gap + length - along)):
            if not graph.has_edge(start, node) or d < graph[start][node]["w"]:
                graph.add_edge(start, node, w=d)
        left = limit - gap
        reach.append(substring(geom, max(0, along - left), min(length, along + left)))
        if gap > 0:
            reach.append(LineString([p, geom.interpolate(along)]))
    if not reach:
        return [], None

    dist = nx.single_source_dijkstra_path_length(graph, start, cutoff=limit, weight="w")
    for u, v, geom in edges:
        length = geom.length
        a = max(0, limit - dist[u]) if u in dist else 0
        b = max(0, limit - dist[v]) if v in dist else 0
        if a + b >= length:
            reach.append(geom)
            continue
        if a > 0:
            reach.append(substring(geom, 0, a))
        if b > 0:
            reach.append(substring(geom, length - b, length))
    reach = [g for g in reach if g.length > 0.01]

    area = shapely.union_all([g.buffer(cfg["street_buffer_m"], quad_segs=4) for g in reach])
    area = area.intersection(shapely.union_all([p.buffer(limit, quad_segs=64) for p in sources]))
    area = shapely.union_all([
        shapely.Polygon(part.exterior, [h for h in part.interiors
                                        if shapely.Polygon(h).area > cfg["fill_holes_under_m2"]])
        for part in getattr(area, "geoms", [area]) if part.geom_type == "Polygon"])
    return reach, area
