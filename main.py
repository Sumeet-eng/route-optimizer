from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import heapq

app = FastAPI()

# ===================================
# IN-MEMORY STORAGE
# ===================================

nodes = []
edges = []
history = []

# ===================================
# MODELS
# ===================================

class Node(BaseModel):
    name: str


class Edge(BaseModel):
    source: str
    destination: str
    latency: float


class RouteRequest(BaseModel):
    source: str
    destination: str


# ===================================
# GRAPH FUNCTIONS
# ===================================

def build_graph(edges_list):

    graph = {}

    for edge in edges_list:

        src = edge["source"]
        dst = edge["destination"]
        latency = edge["latency"]

        if src not in graph:
            graph[src] = []

        graph[src].append((dst, latency))

    return graph


def shortest_path(graph, start, end):

    pq = [(0, start, [])]

    visited = set()

    while pq:

        cost, node, path = heapq.heappop(pq)

        if node in visited:
            continue

        visited.add(node)

        path = path + [node]

        if node == end:
            return cost, path

        for neighbor, weight in graph.get(node, []):

            heapq.heappush(
                pq,
                (
                    cost + weight,
                    neighbor,
                    path
                )
            )

    return None, []


# ===================================
# HOME
# ===================================

@app.get("/")
def home():

    return {
        "message": "Network Route Optimization API Running"
    }


# ===================================
# ADD NODE
# ===================================

@app.post("/nodes")
def add_node(node: Node):

    for existing_node in nodes:

        if existing_node["name"] == node.name:

            raise HTTPException(
                status_code=400,
                detail="Node already exists"
            )

    nodes.append({
        "name": node.name
    })

    return {
        "message": "Node added successfully",
        "node": node.name
    }


# ===================================
# GET NODES
# ===================================

@app.get("/nodes")
def get_nodes():

    return nodes


# ===================================
# ADD EDGE
# ===================================

@app.post("/edges")
# @app.post("/edges")
def add_edge(edge: Edge):

    if edge.latency <= 0:

        raise HTTPException(
            status_code=400,
            detail="Latency must be greater than 0"
        )

    source_exists = any(
        n["name"] == edge.source for n in nodes
    )

    destination_exists = any(
        n["name"] == edge.destination for n in nodes
    )

    if not source_exists or not destination_exists:

        raise HTTPException(
            status_code=400,
            detail="Source or destination node missing"
        )

    # =========================
    # DUPLICATE EDGE CHECK
    # =========================

    duplicate_edge = any(
        e["source"] == edge.source and
        e["destination"] == edge.destination
        for e in edges
    )

    if duplicate_edge:

        raise HTTPException(
            status_code=400,
            detail="Duplicate edge not allowed"
        )

    # =========================
    # ADD EDGE
    # =========================

    edges.append({
        "source": edge.source,
        "destination": edge.destination,
        "latency": edge.latency
    })

    return {
        "message": "Edge added successfully"
    }


# ===================================
# GET EDGES
# ===================================

@app.get("/edges")
def get_edges():

    return edges


# ===================================
# SHORTEST ROUTE
# ===================================

@app.post("/routes/shortest")
def get_shortest_route(request: RouteRequest):

    graph = build_graph(edges)

    total_latency, path = shortest_path(
        graph,
        request.source,
        request.destination
    )

    if not path:

        raise HTTPException(
            status_code=404,
            detail="No path found"
        )

    history.append({
        "source": request.source,
        "destination": request.destination,
        "total_latency": total_latency,
        "path": path,
        "created_at": str(datetime.utcnow())
    })

    return {
        "total_latency": total_latency,
        "path": path
    }


# ===================================
# ROUTE HISTORY
# ===================================

@app.get("/routes/history")
def get_history():

    return history