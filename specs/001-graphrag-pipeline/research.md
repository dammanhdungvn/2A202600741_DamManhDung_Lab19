# Research & Technical Decisions: Microsoft GraphRAG

## 1. Core Framework

- **Decision**: **Microsoft GraphRAG**
- **Rationale**: Standardized framework implementing advanced entity-relationship parsing, community summaries, and localized/global multi-hop querying logic. Fulfills the user's explicit preference.
- **Backend Model Setup**:
  - LLM: `qwen3-vl-flash-2025-10-15` via OpenAI compatible compatibility mode endpoint.
  - Embeddings: `text-embedding-v3` via OpenAI compatible compatibility mode endpoint.

## 2. Text Preprocessing (Cleaner)

- **Decision**: Strip binary PDF noise (regex matching `stream...endstream`, binary bytes, etc.) from `dataset/*.txt` and export clean `.txt` files to `graphrag_workspace/input/`.
- **Rationale**: Prevents feeding binary noise into GraphRAG chunking and Qwen API.

## 3. Visualization

- **Decision**: Read `.parquet` files from Microsoft GraphRAG outputs (specifically `create_final_nodes.parquet` and `create_final_relationships.parquet`) after indexing. Load into **NetworkX** digraph and render using **Matplotlib** into `graph_visualization.png`.
- **Rationale**: Fulfills the requirement to provide visual knowledge graph representation of the extracted corpus.

## 4. Evaluation Strategy

- **Flat RAG**: Setup custom script `src/flat_rag.py` using Qwen embeddings for semantic search over chunks, fetching top $K$ chunks, and querying Qwen.
- **GraphRAG**: Invoke `graphrag query` using both `local` and `global` search methods.
- **Benchmark**: Query 20 questions against Flat RAG, GraphRAG Local Search, and GraphRAG Global Search, recording latency and answer quality in `benchmark_report.md`.
