# Phase 1 — Baseline BM25

## Purpose

This folder contains a reproducible Phase 1 implementation for duplicate-question
retrieval using Elasticsearch and BM25. The collection is not copied here.

## Configuration

- Index: `ir2026_phase1`
- Document fields: `title`, `text`
- Analyzer: Elasticsearch `english` analyzer
- Similarity: BM25
- Query: `multi_match` across `title^2` and `text`
- Run depths: 20, 30, and 50

## Run

1. Start Elasticsearch at `http://localhost:9200`.
2. Install the Python client:
   `python -m pip install elasticsearch==9.5.1`
3. Create the index and index all documents:
   `python Phase1/phase1_ir.py all`
4. Evaluate the three ranked runs:
   `python Phase1/evaluate_phase1.py`

## Outputs

- `output/phase1_top20.txt`
- `output/phase1_top30.txt`
- `output/phase1_top50.txt`
- `output/phase1_top*.trec_eval.txt`

## TREC format

Each run line is:

`query_id 0 document_id rank score phase1_bm25`
