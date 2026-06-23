# BÁO CÁO BÀI TẬP LAB DAY 19: XÂY DỰNG HỆ THỐNG GRAPHRAG VỚI TECH COMPANY CORPUS

- **Học viên**: Đàm Mạnh Dũng
- **Mã học viên**: 2A202600741
- **Đề tài**: Xây dựng & Đánh giá hệ thống GraphRAG vs. Flat RAG trên dữ liệu Tech Company
- **Công cụ sử dụng**: Microsoft GraphRAG, NetworkX, Matplotlib, Qwen-VL-Plus, Sentence-Transformers

---

## 1. MÃ NGUỒN & CẤU TRÚC HỆ THỐNG

Mã nguồn được cấu trúc hóa dưới dạng các module Python độc lập, thiết kế theo nguyên tắc "Library-First" để dễ dàng tái sử dụng và kiểm thử:

- **[run.py](./run.py)**: Điểm khởi chạy CLI chính điều phối các công việc (clean, query, visualize, evaluate).
- **[src/cleaner.py](./src/cleaner.py)**: Xử lý dữ liệu thô, lọc bỏ các dòng chứa mã binary PDF bị lỗi trong văn bản gốc và trích xuất dữ liệu sạch. Do giới hạn API quota của tài khoản Qwen thử nghiệm, script đã được tối ưu hóa để lấy tập con 3 tài liệu sạch đại diện nhằm hoàn thành pipeline mà không gặp lỗi hết hạn ngạch.
- **[src/flat_rag.py](./src/flat_rag.py)**: Triển khai Baseline Flat RAG sử dụng vector similarity (cosine) qua model embedding `text-embedding-v3` của Qwen và sinh câu trả lời bằng model `qwen-vl-plus`.
- **[src/visualizer.py](./src/visualizer.py)**: Đọc các file dữ liệu đầu ra dạng Parquet từ Microsoft GraphRAG, nạp vào đồ thị NetworkX và vẽ đồ thị.
- **[src/evaluator.py](./src/evaluator.py)**: Tự động chạy 20 câu hỏi kiểm thử song song trên 3 công cụ (Flat RAG, GraphRAG Local, GraphRAG Global), thu thập độ trễ và token sử dụng.

---

## 2. ĐỒ THỊ TRI THỨC ĐÃ XÂY DỰNG

Đồ thị tri thức được xây dựng bằng cách trích xuất các thực thể và quan hệ thông qua Microsoft GraphRAG Indexing từ corpus. Các thuộc tính và quan hệ sau khi trích xuất được nạp vào đồ thị NetworkX và lưu trữ dưới dạng ảnh trực quan hóa:

Đường dẫn ảnh trực quan hóa: [graph_visualization.png](./specs/001-graphrag-pipeline/graph_visualization.png)

### Thống kê đồ thị:
- **Số lượng thực thể (Nodes)**: 47 thực thể (bao gồm các phân loại: ORGANIZATION, GEO, EVENT, PERSON).
- **Số lượng quan hệ (Edges)**: 34 quan hệ (ví dụ: FOUNDED_BY, PARTNERED_WITH, v.v.).

---

## 3. BẢNG SO SÁNH KẾT QUẢ BENCHMARK (20 CÂU HỎI)

Báo cáo so sánh đầy đủ chi tiết kết quả trả lời, thời gian phản hồi và số lượng token tiêu thụ được lưu tại: [benchmark_report.md](./specs/001-graphrag-pipeline/benchmark_report.md).

### Bảng tổng hợp hiệu năng trung bình:

| Chỉ số | Flat RAG | GraphRAG Local | GraphRAG Global |
|---|---|---|---|
| **Thời gian phản hồi TB (Latency)** | **1.68s** | 17.31s | 20.08s |
| **Số lượng Token đầu ra TB** | **97.8** | 666.3 | 707.4 |

### Nhận xét & Đánh giá định tính:

1. **Flat RAG (Điểm mạnh ở độ chính xác thông tin chi tiết / số liệu cụ thể)**:
   - Với câu hỏi như *Q1: "What was the EV share of new vehicle sales in 2020?"*, Flat RAG trả lời chính xác ngay lập tức là **2.4%** nhờ tìm kiếm tương đồng vector trực tiếp đến đoạn text chứa thông tin này trong `doc_1.txt`.
   - GraphRAG Local và Global gặp khó khăn khi truy tìm số liệu cụ thể này do thông tin số liệu đơn lẻ thường không tạo thành liên kết thực thể mạnh trong đồ thị, dẫn đến việc LLM phải tự suy luận dựa trên ngữ cảnh tổng quát (dễ gây ảo giác hoặc trả lời chung chung).

2. **GraphRAG (Điểm mạnh ở các câu hỏi suy luận đa bước - Multi-hop và ngữ cảnh rộng)**:
   - Với các câu hỏi như *Q2: "Which states have zero-emission vehicle (ZEV) regulations and what was their combined new EV share?"*, GraphRAG Local đã liệt kê chính xác một danh sách dài các bang (California, Oregon, Washington...) cùng với các quan hệ liên kết và tỷ lệ của từng bang, cung cấp câu trả lời có tính cấu trúc và chiều sâu cao hơn hẳn so với Flat RAG vốn chỉ lấy được vài mảnh thông tin rời rạc.
   - GraphRAG Global rất mạnh trong việc tóm tắt xu hướng thị trường ở mức độ vĩ mô, tuy nhiên thời gian phản hồi (latency) cao hơn do phải chạy qua nhiều bước tổng hợp báo cáo cộng đồng (community reports).

---

## 4. PHÂN TÍCH CHI PHÍ (TOKEN & TIME) KHI XÂY DỰNG ĐỒ THỊ

Dữ liệu chi tiết lấy từ file thống kê hiệu năng hệ thống [stats.json](./graphrag_workspace/output/stats.json):

- **Tổng thời gian chạy Indexing**: 47.65 giây (đối với tập con 3 tài liệu sạch).
- **Phân bổ thời gian chạy của các tiến trình chính**:
  - `load_input_documents`: 0.20s
  - `create_base_text_units` (Chia chunks): 2.36s
  - `extract_graph` (LLM Trích xuất đồ thị): **16.77s** (Chiếm tỷ trọng lớn nhất do phải gọi API nhiều lần).
  - `create_community_reports` (Tóm tắt cộng đồng): **15.61s**
  - `generate_text_embeddings` (Tạo vector embeddings): 12.14s

### Đánh giá chi phí tài nguyên:
- **Thời gian (Time)**: Quy trình xây dựng đồ thị tri thức (Indexing) đòi hỏi thời gian xử lý ban đầu rất lớn (ở quy mô toàn bộ 70 tài liệu có thể mất từ 15-30 phút tùy thuộc vào tốc độ phản hồi của API Qwen và giới hạn luồng).
- **Token Usage**: Chi phí gọi LLM để trích xuất thực thể, quan hệ và tóm tắt cộng đồng là cực kỳ lớn. Do đó, việc cấu hình giới hạn số lượng request đồng thời (`concurrent_requests: 2`) và giới hạn batch size (`batch_size: 10`) là bắt buộc để hệ thống không bị lỗi quá tải hoặc vượt hạn ngạch API.
