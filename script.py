# ================================
# FILE: main.py
# ================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from datetime import datetime
import heapq

# ================================
# DATABASE CONNECTION
# ================================

client = MongoClient("mongodb://localhost:27017")

db = client["network_db"]

nodes_collection = db["nodes"]
edges_collection = db["edges"]
history_collection = db["history"]

# ================================
# FASTAPI INIT
# ================================

app = FastAPI(title="Network Route Optimization API")


# ================================
# REQUEST MODELS
# ================================

class Node(BaseModel):
    name: str


class Edge(BaseModel):
    source: str
    destination: str
    latency: float


class RouteRequest(BaseModel):
    source: str
    destination: str


# ================================
# GRAPH HELPER FUNCTIONS
# ================================

def build_graph(edges):
    graph = {}

    for edge in edges:
        src = edge["source"]
        dst = edge["destination"]
        latency = edge["latency"]

        if src not in graph:
            graph[src] = []

        # Add directed edge
        graph[src].append((dst, latency))

    return graph


def shortest_path(graph, start, end):
    priority_queue = [(0, start, [])]
    visited = set()

    while priority_queue:

        current_cost, current_node, path = heapq.heappop(priority_queue)

        if current_node in visited:
            continue

        visited.add(current_node)

        path = path + [current_node]

        # Destination reached
        if current_node == end:
            return current_cost, path

        # Visit neighbors
        for neighbor, weight in graph.get(current_node, []):

            if neighbor not in visited:
                heapq.heappush(
                    priority_queue,
                    (
                        current_cost + weight,
                        neighbor,
                        path
                    )
                )

    return None, []


# ================================
# ROOT API
# ================================

@app.get("/")
def home():
    return {
        "message": "Network Route Optimization API Running"
    }


# ================================
# ADD NODE
# ================================

@app.post("/nodes")
def add_node(node: Node):

    # Check duplicate
    existing = nodes_collection.find_one({"name": node.name})

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Node already exists"
        )

    result = nodes_collection.insert_one({
        "name": node.name
    })

    return {
        "id": str(result.inserted_id),
        "name": node.name
    }


# ================================
# GET ALL NODES
# ================================

@app.get("/nodes")
def get_nodes():

    nodes = list(
        nodes_collection.find({}, {"_id": 0})
    )

    return nodes


# ================================
# ADD EDGE
# ================================

@app.post("/edges")
def add_edge(edge: Edge):

    # Validate latency
    if edge.latency <= 0:
        raise HTTPException(
            status_code=400,
            detail="Latency must be greater than 0"
        )

    # Validate source node
    source_exists = nodes_collection.find_one({
        "name": edge.source
    })

    # Validate destination node
    destination_exists = nodes_collection.find_one({
        "name": edge.destination
    })

    if not source_exists or not destination_exists:
        raise HTTPException(
            status_code=400,
            detail="Source or destination node not found"
        )

    # Check duplicate edge
    duplicate = edges_collection.find_one({
        "source": edge.source,
        "destination": edge.destination
    })

    if duplicate:
        raise HTTPException(
            status_code=400,
            detail="Edge already exists"
        )

    result = edges_collection.insert_one({
        "source": edge.source,
        "destination": edge.destination,
        "latency": edge.latency
    })

    return {
        "id": str(result.inserted_id),
        "source": edge.source,
        "destination": edge.destination,
        "latency": edge.latency
    }


# ================================
# GET ALL EDGES
# ================================

@app.get("/edges")
def get_edges():

    edges = list(
        edges_collection.find({}, {"_id": 0})
    )

    return edges


# ================================
# SHORTEST ROUTE API
# ================================

@app.post("/routes/shortest")
def get_shortest_route(request: RouteRequest):

    # Validate source node
    source_exists = nodes_collection.find_one({
        "name": request.source
    })

    # Validate destination node
    destination_exists = nodes_collection.find_one({
        "name": request.destination
    })

    if not source_exists or not destination_exists:
        raise HTTPException(
            status_code=400,
            detail="Invalid source or destination node"
        )

    # Get all edges
    edges = list(
        edges_collection.find({}, {"_id": 0})
    )

    # Build graph
    graph = build_graph(edges)

    # Find shortest path
    total_latency, path = shortest_path(
        graph,
        request.source,
        request.destination
    )

    # No path exists
    if not path:
        raise HTTPException(
            status_code=404,
            detail=f"No path exists between {request.source} and {request.destination}"
        )

    # Save history
    history_collection.insert_one({
        "source": request.source,
        "destination": request.destination,
        "total_latency": total_latency,
        "path": path,
        "created_at": datetime.utcnow()
    })

    return {
        "total_latency": total_latency,
        "path": path
    }


# ================================
# ROUTE HISTORY
# ================================

@app.get("/routes/history")
def get_route_history(
    source: str = None,
    destination: str = None,
    limit: int = 10
):

    query = {}

    if source:
        query["source"] = source

    if destination:
        query["destination"] = destination

    history = list(
        history_collection.find(
            query,
            {"_id": 0}
        ).limit(limit)
    )

    return history


# ================================
# DELETE NODE
# ================================

@app.delete("/nodes/{node_name}")
def delete_node(node_name: str):

    result = nodes_collection.delete_one({
        "name": node_name
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Node not found"
        )

    # Delete related edges
    edges_collection.delete_many({
        "$or": [
            {"source": node_name},
            {"destination": node_name}
        ]
    })

    return {
        "message": f"{node_name} deleted successfully"
    }


# ================================
# DELETE EDGE
# ================================

@app.delete("/edges")
def delete_edge(source: str, destination: str):

    result = edges_collection.delete_one({
        "source": source,
        "destination": destination
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Edge not found"
        )

    return {
        "message": "Edge deleted successfully"
    }