import json
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

from graph_data import generate_graph
from dijkstra import SupplyChainGraph

app = Flask(__name__)
CORS(app)

GRAPH_PATH = os.path.join(os.path.dirname(__file__), "graph.json")

if not os.path.exists(GRAPH_PATH):
    graph_json = generate_graph()
    with open(GRAPH_PATH, "w") as f:
        json.dump(graph_json, f, indent=2)
else:
    with open(GRAPH_PATH) as f:
        graph_json = json.load(f)

sc_graph = SupplyChainGraph(graph_json)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "nodes": len(sc_graph.nodes), "edges": len(sc_graph.raw_edges)})


@app.route("/nodes")
def nodes():
    return jsonify(list(sc_graph.nodes.values()))


@app.route("/edges")
def edges():
    return jsonify(sc_graph.raw_edges)


@app.route("/route")
def route():
    source = request.args.get("source", type=int)
    target = request.args.get("target", type=int)
    if source is None or target is None:
        return jsonify({"error": "source and target query params required"}), 400
    if source not in sc_graph.nodes or target not in sc_graph.nodes:
        return jsonify({"error": "invalid node id"}), 400

    result = sc_graph.shortest_path(source, target)
    if result is None:
        return jsonify({"error": "no path found between these nodes"}), 404
    return jsonify(result)


@app.route("/reroute", methods=["POST"])
def reroute():
    data = request.get_json(force=True)
    source = data.get("source")
    target = data.get("target")
    bottleneck_edge = data.get("bottleneck_edge")
    multiplier = data.get("multiplier", 5.0)

    if source is None or target is None:
        return jsonify({"error": "source and target are required"}), 400
    if source not in sc_graph.nodes or target not in sc_graph.nodes:
        return jsonify({"error": "invalid node id"}), 400

    if bottleneck_edge:
        sc_graph.apply_bottleneck(bottleneck_edge["source"], bottleneck_edge["target"], multiplier)

    result = sc_graph.shortest_path(source, target)
    if result is None:
        return jsonify({"error": "no path found after applying bottleneck"}), 404
    return jsonify(result)


@app.route("/reset-edge", methods=["POST"])
def reset_edge():
    data = request.get_json(force=True)
    source = data.get("source")
    target = data.get("target")
    if source is None or target is None:
        return jsonify({"error": "source and target are required"}), 400
    sc_graph.reset_edge(data["source"], data["target"])
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(port=5000)  # or debug=os.environ.get("FLASK_ENV") == "development"