import random
from flask_cors import CORS
from flask import Flask, jsonify, request
import heapq

app = Flask(__name__)
CORS(app)

# GRAPH CLASS 

class Graph:
    def __init__(self):
        self.graph = {}

    def add_edge(self, u, v, weight):
        if u not in self.graph:
            self.graph[u] = []
        if v not in self.graph:
            self.graph[v] = []
        self.graph[u].append((v, weight))
        self.graph[v].append((u, weight))  

    def dijkstra(self, start, end):
        pq = [(0, start)]
        distances = {node: float('inf') for node in self.graph}
        previous = {node: None for node in self.graph}
        distances[start] = 0

        while pq:
            current_distance, current_node = heapq.heappop(pq)

            if current_node == end:
                break

            for neighbor, weight in self.graph[current_node]:
                distance = current_distance + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (distance, neighbor))

        # Path Reconstruction
        path = []
        current = end
        while current:
            path.append(current)
            current = previous[current]
        path.reverse()

        return distances[end], path
    
    def a_star(self, start, end):
    # Simple heuristic: 0 
    

     open_set = [(0, start)]
     g_cost = {node: float('inf') for node in self.graph}
     f_cost = {node: float('inf') for node in self.graph}
     previous = {node: None for node in self.graph}

     g_cost[start] = 0
     f_cost[start] = 0

     while open_set:
        _, current = heapq.heappop(open_set)

        if current == end:
            break

        for neighbor, weight in self.graph[current]:
            tentative_g = g_cost[current] + weight

            if tentative_g < g_cost[neighbor]:
                previous[neighbor] = current
                g_cost[neighbor] = tentative_g
                f_cost[neighbor] = tentative_g  # heuristic = 0
                heapq.heappush(open_set, (f_cost[neighbor], neighbor))

    # Path reconstruction
     path = []
     current = end
     while current:
        path.append(current)
        current = previous[current]
     path.reverse()

     return g_cost[end], path


# SAMPLE CITY 

graph = Graph()

graph.add_edge("Central", "Egmore", 4)
graph.add_edge("Central", "Guindy", 7)
graph.add_edge("Egmore", "Guindy", 1)
graph.add_edge("Egmore", "Alandur", 5)
graph.add_edge("Guindy", "Alandur", 2)
graph.add_edge("Alandur", "Airport", 3)
graph.add_edge("Guindy", "Velachery", 6)


# API ROUTE 

@app.route("/route", methods=["GET"])
def get_route():
    source = request.args.get("source")
    destination = request.args.get("destination")

    if source not in graph.graph or destination not in graph.graph:
        return jsonify({"error": "Invalid stop name"}), 400

    algorithm = request.args.get("algo", "dijkstra")
    traffic_mode = request.args.get("traffic", "off")
    # Simulate traffic 
    original_graph = graph.graph.copy()

    if traffic_mode == "on":
     for node in graph.graph:
        updated_edges = []
        for neighbor, weight in graph.graph[node]:
            traffic_multiplier = random.uniform(1.2, 1.8)
            new_weight = round(weight * traffic_multiplier, 1)
            updated_edges.append((neighbor, new_weight))
        graph.graph[node] = updated_edges

    if algorithm == "astar":
     distance, path = graph.a_star(source, destination)
    else:
     distance, path = graph.dijkstra(source, destination)

    speed_kmph = 30  #  average bus speed(assume)

    estimated_time_hours = distance / speed_kmph
    estimated_time_minutes = round(estimated_time_hours * 60)
    graph.graph=original_graph
    
    return jsonify({
    "source": source,
    "destination": destination,
    "total_distance_km": distance,
    "estimated_time_minutes": estimated_time_minutes,
    "optimal_route": path
})


if __name__ == "__main__":
    app.run(debug=True)