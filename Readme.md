# Supply Chain Route Optimizer

A logistics routing tool that computes shortest-cost delivery paths across a
weighted directed graph of manufacturing plants and distribution centers,
using **Dijkstra's Algorithm implemented from scratch**.

## Features

- Dijkstra's Algorithm from scratch (binary min-heap, no libraries)
- 50-node weighted graph based on real Indian city coordinates
- Dynamic re-routing — simulates a live disruption and recomputes the
  optimal path around it
- Interactive Leaflet.js map showing the route and any bottlenecked edges
- Flask REST API backend

## API Endpoints

| Method | Endpoint      | Description                          |
|--------|---------------|---------------------------------------|
| GET    | `/route`      | `?source=<id>&target=<id>` — shortest path |
| POST   | `/reroute`    | Simulates a bottleneck, recomputes path |
| GET    | `/nodes` `/edges` | Raw graph data                    |


## Design Note

Edge weight = `distance_km × traffic_cost`, so the cheapest route isn't
always the shortest one. Dijkstra was chosen over A* because the cost
function isn't purely geographic — a naive distance heuristic could break
A*'s optimality guarantee, while Dijkstra guarantees the correct answer
regardless.