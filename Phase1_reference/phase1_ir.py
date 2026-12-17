import argparse
import json
from pathlib import Path

from elasticsearch import Elasticsearch, helpers


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "Συλλογή IR2026" / "extracted" / "IR2026"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
INDEX_NAME = "ir2026_phase1"


def read_jsonl(path):
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def load_documents():
    for document in read_jsonl(DATA_DIR / "documents.jsonl"):
        yield {
            "_index": INDEX_NAME,
            "_id": document["_id"],
            "_source": {
                "title": document.get("title", ""),
                "text": document.get("text", ""),
            },
        }


def create_index(client):
    if client.indices.exists(index=INDEX_NAME):
        client.indices.delete(index=INDEX_NAME)

    client.indices.create(
        index=INDEX_NAME,
        settings={
            "number_of_shards": 1,
            "number_of_replicas": 0,
            "analysis": {
                "analyzer": {
                    "english_default": {
                        "type": "english",
                    }
                }
            },
        },
        mappings={
            "properties": {
                "title": {
                    "type": "text",
                    "analyzer": "english_default",
                    "similarity": "BM25",
                },
                "text": {
                    "type": "text",
                    "analyzer": "english_default",
                    "similarity": "BM25",
                },
            }
        },
    )


def index_documents(client):
    success, errors = helpers.bulk(
        client,
        load_documents(),
        chunk_size=1000,
        request_timeout=120,
        refresh=True,
    )
    if errors:
        raise RuntimeError(f"Elasticsearch indexing errors: {errors}")
    print(f"Indexed {success} documents")


def run_queries(client):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    queries = list(read_jsonl(DATA_DIR / "queries.jsonl"))

    run_handles = {
        depth: (OUTPUT_DIR / f"phase1_top{depth}.txt").open(
            "w", encoding="utf-8"
        )
        for depth in (20, 30, 50)
    }

    try:
        for query in queries:
            response = client.search(
                index=INDEX_NAME,
                size=50,
                track_total_hits=False,
                query={
                    "multi_match": {
                        "query": query["text"],
                        "fields": ["title^2", "text"],
                        "type": "best_fields",
                    }
                },
            )

            hits = response["hits"]["hits"]
            for depth, handle in run_handles.items():
                for rank, hit in enumerate(hits[:depth], start=1):
                    handle.write(
                        f"{query['_id']} 0 {hit['_id']} {rank} "
                        f"{hit['_score']:.8f} phase1_bm25\n"
                    )
    finally:
        for handle in run_handles.values():
            handle.close()

    print(f"Wrote ranked runs for {len(queries)} queries")


def main():
    parser = argparse.ArgumentParser(description="Phase 1 BM25 Elasticsearch pipeline")
    parser.add_argument(
        "command",
        choices=("create-index", "index", "search", "all"),
    )
    args = parser.parse_args()

    client = Elasticsearch("http://localhost:9200")
    if not client.ping():
        raise RuntimeError("Elasticsearch is not reachable at http://localhost:9200")

    if args.command in ("create-index", "all"):
        create_index(client)
    if args.command in ("index", "all"):
        index_documents(client)
    if args.command in ("search", "all"):
        run_queries(client)


if __name__ == "__main__":
    main()
