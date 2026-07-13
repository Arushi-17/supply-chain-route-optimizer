
import json
import random
import math

random.seed(42)

NUM_PLANTS = 12  # first 12 cities in the list below are "manufacturing plants"

# Real (lat, lon) coordinates for each city
CITY_COORDS = {
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Nagpur": (21.1458, 79.0882),
    "Delhi": (28.7041, 77.1025),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Kanpur": (26.4499, 80.3319),
    "Patna": (25.5941, 85.1376),
    "Kolkata": (22.5726, 88.3639),
    "Bhubaneswar": (20.2961, 85.8245),
    "Raipur": (21.2514, 81.6296),
    "Ranchi": (23.3441, 85.3096),
    "Ahmedabad": (23.0225, 72.5714),
    "Surat": (21.1702, 72.8311),
    "Vadodara": (22.3072, 73.1812),
    "Hyderabad": (17.3850, 78.4867),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Kochi": (9.9312, 76.2673),
    "Visakhapatnam": (17.6868, 83.2185),
    "Guwahati": (26.1445, 91.7362),
    "Chandigarh": (30.7333, 76.7794),
    "Ludhiana": (30.9010, 75.8573),
    "Agra": (27.1767, 78.0081),
    "Varanasi": (25.3176, 82.9739),
    "Nashik": (19.9975, 73.7898),
    "Aurangabad": (19.8762, 75.3433),
    "Jodhpur": (26.2389, 73.0243),
    "Udaipur": (24.5854, 73.7125),
    "Amritsar": (31.6340, 74.8723),
    "Dehradun": (30.3165, 78.0322),
    "Shimla": (31.1048, 77.1734),
    "Mysuru": (12.2958, 76.6394),
    "Madurai": (9.9252, 78.1198),
    "Trichy": (10.7905, 78.7047),
    "Warangal": (17.9689, 79.5941),
    "Gwalior": (26.2183, 78.1828),
    "Jabalpur": (23.1815, 79.9864),
    "Rourkela": (22.2604, 84.8536),
    "Durgapur": (23.5204, 87.3119),
    "Siliguri": (26.7271, 88.3953),
    "Meerut": (28.9845, 77.7064),
    "Jamshedpur": (22.8046, 86.2029),
    "Bilaspur": (22.0797, 82.1409),
    "Bikaner": (28.0229, 73.3119),
    "Ajmer": (26.4499, 74.6399),
    "Solapur": (17.6599, 75.9064),
}

CITY_NAMES = list(CITY_COORDS.keys())
NUM_NODES = len(CITY_NAMES)
AVG_OUT_DEGREE = 4


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance between two lat/lon points, in km."""
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def generate_graph():
    nodes = []
    for i, name in enumerate(CITY_NAMES):
        lat, lon = CITY_COORDS[name]
        node_type = "plant" if i < NUM_PLANTS else "distribution_center"
        nodes.append({
            "id": i,
            "name": name,
            "type": node_type,
            "lat": lat,
            "lon": lon,
        })

    edges = []
    edge_set = set()

    def add_edge(u, v):
        if u == v or (u, v) in edge_set:
            return
        dist = haversine_km(nodes[u]["lat"], nodes[u]["lon"], nodes[v]["lat"], nodes[v]["lon"])
        traffic_cost = round(random.uniform(0.8, 3.5), 2)
        edges.append({
            "source": u,
            "target": v,
            "distance_km": round(dist, 2),
            "traffic_cost": traffic_cost,
            "weight": round(dist * traffic_cost, 2),
        })
        edge_set.add((u, v))

    for i in range(NUM_NODES):
        dists = []
        for j in range(NUM_NODES):
            if i == j:
                continue
            d = haversine_km(nodes[i]["lat"], nodes[i]["lon"], nodes[j]["lat"], nodes[j]["lon"])
            dists.append((d, j))
        dists.sort()
        k = AVG_OUT_DEGREE + random.randint(-1, 2)
        for _, j in dists[:max(2, k)]:
            add_edge(i, j)
            add_edge(j, i)  # bidirectional routes (trucks return)

    for _ in range(15):
        u, v = random.sample(range(NUM_NODES), 2)
        add_edge(u, v)

    return {"nodes": nodes, "edges": edges}


if __name__ == "__main__":
    graph = generate_graph()
    with open("graph.json", "w") as f:
        json.dump(graph, f, indent=2)
    print(f"Generated {len(graph['nodes'])} nodes, {len(graph['edges'])} edges -> graph.json")