import json
from pathlib import Path

from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk


client = Elasticsearch("http://localhost:9200")
if not client.ping():
    raise ConnectionError("Elasticsearch is not reachable at http://localhost:9200")

project_dir = Path(__file__).resolve().parent.parent
documents_path = (
    project_dir
    / "Συλλογή IR2026"
    / "extracted"
    / "IR2026"
    / "documents.jsonl"
)

all_json_data = []

with documents_path.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            json_data = json.loads(line)
            all_json_data.append(json_data)

print("Number of documents:", len(all_json_data))

index_name = "ir2026_phase1"

if client.indices.exists(index=index_name):
    print(f"Deleting existing index: {index_name}")
    client.indices.delete(index=index_name)

settings = {
    "number_of_shards": 1,
    "number_of_replicas": 0,
}

mapping = {
    "properties": {
        "title": {
            "type": "text",
            "analyzer": "english",
            "similarity": "BM25",
        },
        "text": {
            "type": "text",
            "analyzer": "english",
            "similarity": "BM25",
        },
    }
}

client.indices.create(
    index=index_name,
    settings=settings,
    mappings=mapping,
)

documents = []

for doc in all_json_data:
    documents.append({
        "_index": index_name,
        "_id": doc["_id"],
        "_source": {
            "title": doc.get("title", ""),
            "text": doc.get("text", ""),
        },
    })

success, _ = bulk(
    client,
    documents,
    refresh=True,
)

print("Successfully indexed documents:", success)

indexed_count = client.count(index=index_name)["count"]
print("Documents in the index:", indexed_count)