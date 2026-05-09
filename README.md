# Network Route Optimization API

This project is a FastAPI-based backend service that simulates network route optimization using graph traversal and Dijkstra's shortest path algorithm.

## Features

- Add network nodes
- Add edges with latency
- Find shortest path between nodes
- Store route history
- Duplicate edge validation
- Error handling

## Tech Stack

- Python
- FastAPI
- Uvicorn

## Run Locally

### Install dependencies

pip install -r requirements.txt

### Start server

uvicorn main:app --reload

## API Documentation

Open:
http://127.0.0.1:8000/docs

## Example APIs

### Add Node

POST /nodes

{
  "name": "ServerA"
}

### Add Edge

POST /edges

{
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 10
}

### Shortest Route

POST /routes/shortest

{
  "source": "ServerA",
  "destination": "ServerD"
}

## Algorithm Used

Dijkstra’s Algorithm using Python heapq priority queue.