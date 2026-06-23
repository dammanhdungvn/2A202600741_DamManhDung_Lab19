# Data Model Design: GraphRAG Pipeline

This document defines the data structures used in the indexing, storage, retrieval, and evaluation stages of the GraphRAG pipeline.

## 1. Document Chunk

Represents a text slice from the raw document corpus.

```json
{
  "chunk_id": "doc_1_chunk_0",
  "text": "The electric vehicle market in the United States has grown from a few thousand vehicles in 2010...",
  "source_doc": "doc_1.txt",
  "embedding": [0.012, -0.045, 0.312, "..."]
}
```

## 2. Entity (Node)

Represents a distinct object extracted from the text.

```json
{
  "id": "openai",
  "name": "OpenAI",
  "type": "Company",
  "properties": {
    "description": "An artificial intelligence research laboratory founded in 2015.",
    "source_chunks": ["doc_1_chunk_2", "doc_3_chunk_1"]
  }
}
```

## 3. Relationship (Edge)

Represents a directed or undirected connection between two entities.

```json
{
  "source": "openai",
  "target": "sam_altman",
  "type": "FOUNDED_BY",
  "properties": {
    "description": "Sam Altman is one of the co-founders of OpenAI.",
    "source_chunks": ["doc_1_chunk_2"]
  }
}
```

## 4. Graph Serialization Schema

The entire NetworkX graph is stored in a JSON file with the following format:

```json
{
  "nodes": [
    {
      "id": "openai",
      "name": "OpenAI",
      "type": "Company",
      "description": "An artificial intelligence research laboratory founded in 2015."
    }
  ],
  "links": [
    {
      "source": "openai",
      "target": "sam_altman",
      "type": "FOUNDED_BY",
      "description": "Sam Altman is one of the co-founders of OpenAI."
    }
  ]
}
```

## 5. Evaluation & Benchmark Result

Records the query, responses, and metrics from the benchmark runner.

```json
{
  "question": "Who founded OpenAI and in what year?",
  "flat_rag": {
    "answer": "OpenAI was founded in 2015 by Sam Altman and Elon Musk.",
    "latency_seconds": 1.24,
    "input_tokens": 1250,
    "output_tokens": 85
  },
  "graph_rag": {
    "answer": "OpenAI was founded in 2015 by Sam Altman and Elon Musk, among others.",
    "latency_seconds": 1.56,
    "input_tokens": 1400,
    "output_tokens": 92
  }
}
```
