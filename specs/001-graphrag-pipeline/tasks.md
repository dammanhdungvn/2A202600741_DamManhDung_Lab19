# Tasks: Microsoft GraphRAG Pipeline

**Input**: Design documents from `/specs/001-graphrag-pipeline/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Initialize Microsoft GraphRAG workspace directory `graphrag_workspace` by running `graphrag init`
- [x] T002 Configure `.env` and `settings.yaml` under `graphrag_workspace` with the custom Qwen endpoints for LLM and embeddings
- [x] T003 Configure unified CLI parser `run.py` to support `clean`, `visualize`, `query`, and `evaluate` commands

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core dataset cleaning and processing utilities

- [x] T004 Implement clean text parser in `src/cleaner.py` to strip PDF binary data blocks (e.g. PDF objects, streams, corrupted non-ASCII bytes)
- [x] T005 [P] Create script in `src/cleaner.py` to batch clean all 70 documents from `dataset/` and save to `graphrag_workspace/input/`
- [x] T006 [P] Build a helper script to verify `.env` loading and Qwen client compatibility

---

## Phase 3: User Story 1 - Indexing & Knowledge Graph Construction (Priority: P1) 🎯 MVP

**Goal**: Clean and load dataset, run `graphrag index`, and visualize the resulting knowledge graph.

- [x] T007 [US1] Run cleaning pipeline to populate `graphrag_workspace/input/`
- [x] T008 [US1] Run Microsoft GraphRAG index command: `graphrag index --root ./graphrag_workspace` and verify successful completion of parquet logs
- [x] T009 [US1] Implement Parquet loader and NetworkX graph constructor in `src/visualizer.py`
- [x] T010 [US1] Implement NetworkX layout rendering and export to `specs/001-graphrag-pipeline/graph_visualization.png` in `src/visualizer.py`

---

## Phase 4: User Story 2 - Hybrid Querying and Multi-Hop Retrieval (Priority: P2)

**Goal**: Implement both Flat RAG baseline and GraphRAG querying pipelines.

- [x] T011 [US2] Implement local semantic similarity Flat RAG in `src/flat_rag.py` using Qwen embeddings (`text-embedding-v3`) and Qwen generation
- [x] T012 [US2] Implement GraphRAG query execution command wrapper in `run.py` supporting both local and global query methods via `graphrag query` CLI

---

## Phase 5: User Story 3 - Flat RAG vs. GraphRAG Benchmark & Evaluation (Priority: P3)

**Goal**: Compile 20 questions, run evaluations, log metrics, and export benchmark table.

- [x] T013 [US3] Compile 20 multi-hop questions based on Tech Company Corpus and save to `specs/001-graphrag-pipeline/questions.json`
- [x] T014 [US3] Implement evaluation runner script in `src/evaluator.py` to query Flat RAG, GraphRAG Local Search, and GraphRAG Global Search
- [x] T015 [US3] Run the evaluator on the 20 questions and write the formatted comparison table to `specs/001-graphrag-pipeline/benchmark_report.md`
- [x] T016 [US3] Compile the indexing cost and token statistics report

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T017 Verify all deliverables and update documentation
