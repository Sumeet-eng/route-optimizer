from fastapi import FastAPI, HTTPException
from datetime import datetime

from database import nodes_collection, edges_collection, history_collection
from models import Node, Edge, RouteRequest
from utils import build_graph, shortest_path

app = FastAPI()