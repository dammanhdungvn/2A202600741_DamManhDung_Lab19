# Lab Day 19: Xây dựng hệ thống GraphRAG với Tech Company Corpus

Dự án này triển khai, cấu hình và so sánh hiệu năng giữa hệ thống **Flat RAG** truyền thống và hệ thống **Microsoft GraphRAG** dựa trên đồ thị tri thức (Knowledge Graph) sử dụng bộ dữ liệu **Tech Company Corpus**.

Hệ thống sử dụng các API tương thích OpenAI của **Alibaba Cloud Model Studio (Qwen)** cho cả tác vụ tạo văn bản (`qwen-vl-plus`) và sinh vector nhúng (`text-embedding-v3`).

---

## 1. Cấu trúc thư mục dự án

```text
├── dataset/                     # Bộ dữ liệu thô (70 tài liệu thô)
├── graphrag_workspace/          # Không gian làm việc của Microsoft GraphRAG
│   ├── input/                   # Dữ liệu sạch đầu vào sau khi Cleaner xử lý
│   ├── settings.yaml            # Cấu hình LLM & Embeddings cho Qwen API
│   └── .env                     # Cấu hình API key của Qwen cho GraphRAG
├── src/                         # Mã nguồn cốt lõi của dự án
│   ├── cleaner.py               # Lọc sạch file lỗi và chọn tập mẫu đại diện
│   ├── flat_rag.py              # Baseline Flat RAG truyền thống
│   ├── visualizer.py            # Trích xuất dữ liệu Parquet sang đồ thị NetworkX & Matplotlib
│   └── evaluator.py             # Script chạy đánh giá benchmark 20 câu hỏi
├── specs/                       # Tài liệu thiết kế Spec Kit
│   └── 001-graphrag-pipeline/
│       ├── graph_visualization.png  # Đồ thị tri thức được trực quan hóa
│       └── benchmark_report.md      # Kết quả so sánh Flat RAG vs. GraphRAG
├── .env                         # Khai báo biến môi trường API Qwen ở thư mục gốc
├── run.py                       # CLI điều khiển chính của dự án
├── requirements.txt             # Danh sách thư viện Python cần thiết
└── README.md                    # Hướng dẫn chạy dự án này
```

---

## 2. Cấu hình biến môi trường (`.env`)

Tạo file `.env` ở thư mục gốc (và sao chép vào `graphrag_workspace/.env`):

```ini
QWEN_API_KEY=sk-ws-your-api-key-here
QWEN_MODEL_NAME=qwen-flash-2025-07-28
QWEN_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```

---

## 3. Hướng dẫn chạy dự án từng bước

### Bước 1: Cài đặt môi trường và thư viện
Sử dụng công cụ quản lý package `uv` để cài đặt môi trường và các thư viện trong `requirements.txt`:

```bash
# Tạo virtual environment (nếu chưa có)
uv venv

# Kích hoạt môi trường ảo
source .venv/bin/activate  # Trên Linux/macOS
# Hoặc: .venv\Scripts\activate  # Trên Windows

# Cài đặt thư viện
uv pip install -r requirements.txt
```

### Bước 2: Dọn dẹp và chuẩn bị dữ liệu
Lọc sạch nhiễu và copy tập mẫu dữ liệu (3 tài liệu EV sạch đại diện để tiết kiệm quota API thử nghiệm) vào không gian làm việc của GraphRAG:

```bash
uv run python run.py clean
```

### Bước 3: Chạy tiến trình Indexing của GraphRAG
Tiến hành phân tích tài liệu, trích xuất thực thể, tạo quan hệ và xây dựng báo cáo cộng đồng:

```bash
uv run graphrag index --root ./graphrag_workspace
```

*Nhật ký chạy Indexing thành công:*
```text
Starting pipeline with workflows: load_input_documents, create_base_text_units, create_final_documents, extract_graph, finalize_graph, extract_covariates, create_communities, create_final_text_units, create_community_reports, generate_text_embeddings
Workflow complete: load_input_documents
Workflow complete: create_base_text_units
Workflow complete: create_final_documents
Workflow complete: extract_graph
Workflow complete: finalize_graph
Workflow complete: extract_covariates
Workflow complete: create_communities
Workflow complete: create_final_text_units
Workflow complete: create_community_reports
Workflow complete: generate_text_embeddings
Pipeline complete
```

### Bước 4: Trực quan hóa đồ thị tri thức
Đọc các file output Parquet của GraphRAG, sinh đồ thị bằng NetworkX và xuất thành file hình ảnh:

```bash
uv run python run.py visualize
```
Ảnh đồ thị tri thức sẽ được xuất ra file: [specs/001-graphrag-pipeline/graph_visualization.png](./specs/001-graphrag-pipeline/graph_visualization.png)

*Nhật ký trực quan hóa đồ thị thành công:*
```text
Loading parquet files...
Adding 47 nodes...
Adding 34 edges...
Rendering visualization plot...
Visualization saved to ./specs/001-graphrag-pipeline/graph_visualization.png
```

### Bước 5: Truy vấn RAG (Query)
Bạn có thể thử truy vấn trực tiếp bằng một trong ba công cụ thông qua CLI:

```bash
# Sử dụng Flat RAG truyền thống
uv run python run.py query --engine flat "What was the EV share of new vehicle sales in 2020?"

# Sử dụng GraphRAG Local Search
uv run python run.py query --engine local "What ZEV regulations do states have?"

# Sử dụng GraphRAG Global Search
uv run python run.py query --engine global "Summarize the key findings on U.S. EV policies."
```

*Ví dụ Nhật ký phản hồi từ hệ thống RAG:*

- **Flat RAG Output:**
  ```text
  Loading Flat RAG index from cache...

  --- Flat RAG Answer ---
  The EV share of new vehicle sales in 2020 was approximately 2.4%.
  ```

- **GraphRAG Local Search Output:**
  ```text
  --- GraphRAG Local Answer (59.57s) ---
  The United States has seen a significant push toward zero-emission vehicles (ZEVs) as states implement various regulations to promote the adoption of electric vehicles (EVs). These regulations are part of broader efforts to reduce greenhouse gas emissions, improve air quality, and transition to cleaner transportation solutions. Below is an overview of the ZEV regulations currently in place across several U.S. states, based on available data and general knowledge...
  ```

### Bước 6: Chạy đánh giá Benchmark 20 câu hỏi
Chạy tự động kiểm thử 20 câu hỏi để so sánh trực quan hiệu năng (độ trễ, token phản hồi, độ bao phủ câu trả lời) giữa 3 engine:

```bash
uv run python run.py evaluate
```
Kết quả báo cáo so sánh chi tiết được lưu trữ tại file: [specs/001-graphrag-pipeline/benchmark_report.md](./specs/001-graphrag-pipeline/benchmark_report.md)
Báo cáo tóm tắt tổng hợp cũng được cập nhật đầy đủ tại [report.md](./report.md).
