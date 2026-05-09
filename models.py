from pydantic import BaseModel

class Node(BaseModel):
    name: str

class Edge(BaseModel):
    source: str
    destination: str
    latency: float

class RouteRequest(BaseModel):
    source: str
    destination: str