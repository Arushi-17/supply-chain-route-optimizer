import heapq
from collections import defaultdict


class SupplyChainGraph:
    def __init__(self, graph_json):
        self.nodes = {n["id"]: n for n in graph_json["nodes"]}
        self.raw_edges = graph_json["edges"]
        self.adj = defaultdict(list)  # node_id -> [(neighbor_id, weight, edge_ref)]
        self._build_adjacency()

    def _build_adjacency(self):
        self.adj.clear()
        for e in self.raw_edges:
            self.adj[e["source"]].append((e["target"], e["weight"], e))

    def apply_bottleneck(self, source, target, multiplier):
        """Simulate a real-time disruption: spike the cost of one edge."""
        for e in self.raw_edges:
            if e["source"] == source and e["target"] == target:
                e["weight"] = round(e["distance_km"] * e["traffic_cost"] * multiplier, 2)
                e["bottleneck"] = True
        self._build_adjacency()

    def reset_edge(self, source, target):
        for e in self.raw_edges:
            if e["source"] == source and e["target"] == target:
                e["weight"] = round(e["distance_km"] * e["traffic_cost"], 2)
                e.pop("bottleneck", None)
        self._build_adjacency()

    def dijkstra(self, start, end=None):
        dist = {node_id: float("inf") for node_id in self.nodes}
        prev = {node_id: None for node_id in self.nodes}
        dist[start] = 0
        visited = set()
        heap = [(0, start)]

        while heap:
            d, u = heapq.heappop(heap)
            if u in visited:
                continue
            visited.add(u)

            if end is not None and u == end:
                break

            for v, weight, _edge in self.adj[u]:
                if v in visited:
                    continue
                new_dist = d + weight
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(heap, (new_dist, v))

        return dist, prev

    def shortest_path(self, start, end):
        dist, prev = self.dijkstra(start, end)
        if dist[end] == float("inf"):
            return None  # unreachable

        path = []
        node = end
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()

        hops = []
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            edge = next(e for e in self.raw_edges if e["source"] == u and e["target"] == v)
            hops.append(edge)

        return {
            "path": path,
            "path_names": [self.nodes[n]["name"] for n in path],
            "total_cost": dist[end],
            "total_distance_km": round(sum(h["distance_km"] for h in hops), 2),
            "hops": hops,
            "bottlenecks": [h for h in hops if h.get("bottleneck")],
        }