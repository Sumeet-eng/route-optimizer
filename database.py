from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["network_db"]

nodes_collection = db["nodes"]
edges_collection = db["edges"]
history_collection = db["history"]
print(nodes_collection)