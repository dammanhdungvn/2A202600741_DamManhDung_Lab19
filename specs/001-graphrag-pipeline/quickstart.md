# Quickstart: Microsoft GraphRAG Pipeline

This guide outlines how to configure, index, and query the Tech Company Corpus using Microsoft GraphRAG.

## 1. Setup Microsoft GraphRAG Workspace

Initialize the workspace:

```bash
uv run graphrag init --root ./graphrag_workspace
```

This generates `settings.yaml` under `./graphrag_workspace`.

## 2. Configuration (`settings.yaml`)

We configure the Qwen endpoint:

```yaml
llm:
  api_key: ${QWEN_API_KEY}
  type: openai_chat
  model: qwen3-vl-flash-2025-10-15
  api_base: https://dashscope-intl.aliyuncs.com/compatible-mode/v1

embeddings:
  llm:
    api_key: ${QWEN_API_KEY}
    type: openai_embedding
    model: text-embedding-v3
    api_base: https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```

## 3. Running the Pipeline

### Step 1: Clean and Prepare Dataset

Clean the raw corpus files and copy them to the workspace input directory:

```bash
uv run python run.py clean --dataset ./dataset --output ./graphrag_workspace/input
```

### Step 2: Run Indexing

Run the Microsoft GraphRAG indexing process:

```bash
uv run graphrag index --root ./graphrag_workspace
```

### Step 3: Run Visualization

Generate the visual graph representation from Parquet outputs:

```bash
uv run python run.py visualize --workspace ./graphrag_workspace --output ./specs/001-graphrag-pipeline/graph_visualization.png
```

### Step 4: Run Benchmark Evaluation

Run the benchmark suite:

```bash
uv run python run.py evaluate --questions ./specs/001-graphrag-pipeline/questions.json
```
