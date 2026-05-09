import heapq

def build_graph(edges):
    graph = {}
    for edge in edges:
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

        path = path + [node]
        visited.add(node)

        if node == end:
            return cost, path

        for neighbor, weight in graph.get(node, []):
            heapq.heappush(pq, (cost + weight, neighbor, path))

    return None, []