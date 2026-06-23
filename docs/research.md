## 2.1. Quy trình xử lý dữ liệu đồ thị

### 1. Entity Extraction: LLM phân biệt Node và thuộc tính như thế nào?

Trong GraphRAG, LLM thường được dùng để biến văn bản phi cấu trúc thành dạng có cấu trúc: **entity / node**, **relationship / edge**, và **attribute / property**. Microsoft GraphRAG mô tả pipeline của họ là dùng LLM để trích xuất dữ liệu có cấu trúc từ văn bản phi cấu trúc; bước xây dựng chỉ mục thường bắt đầu bằng việc tạo entity knowledge graph từ tài liệu nguồn. ([GitHub][1])

Quy tắc thực tế:

| Thành phần               | Cách hiểu                                                                   | Ví dụ                                                                |
| ------------------------ | --------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| **Node / Entity**        | Một đối tượng có thể tồn tại độc lập, có thể được nối với entity khác       | `Giảng viên`, `Môn học`, `Chương học`, `Khái niệm`, `Thuật toán BFS` |
| **Attribute / Property** | Thông tin mô tả entity, không nên đứng riêng nếu không cần truy vấn độc lập | `tên`, `mô tả`, `số tín chỉ`, `độ khó`, `ngôn ngữ`, `nguồn tài liệu` |
| **Relationship / Edge**  | Quan hệ có nghĩa giữa hai entity                                            | `Môn học CONTAINS Chương`, `BFS PREREQUISITE_OF Graph Traversal`     |

Ví dụ từ một câu:

> “Môn Trí tuệ nhân tạo có 3 tín chỉ và bao gồm chủ đề Search Algorithms.”

Có thể trích xuất thành:

```text
Node:
- Course: "Trí tuệ nhân tạo"
- Topic: "Search Algorithms"

Attribute:
- Course.name = "Trí tuệ nhân tạo"
- Course.credits = 3

Relationship:
- Course("Trí tuệ nhân tạo") CONTAINS Topic("Search Algorithms")
```

Điểm quan trọng: **không phải danh từ nào cũng là node**. Một thông tin nên là node khi nó cần được liên kết, tìm kiếm, suy luận hoặc truy vấn độc lập. Nếu nó chỉ mô tả một node khác, nó nên là attribute.

---

### 2. Graph Construction: Vì sao Deduplication quan trọng?

**Deduplication** là bước hợp nhất các node/edge trùng hoặc gần trùng. Trong đồ thị tri thức, cùng một entity có thể xuất hiện dưới nhiều tên khác nhau:

```text
"AI"
"Artificial Intelligence"
"Trí tuệ nhân tạo"
"TTNT"
```

Nếu không khử trùng lặp, hệ thống có thể tạo ra 4 node khác nhau cho cùng một khái niệm. Điều này gây ra 4 vấn đề lớn:

1. **Graph bị phân mảnh**: quan hệ bị chia ra nhiều node, làm BFS hoặc graph traversal bỏ sót thông tin.
2. **Kết quả truy vấn sai hoặc thiếu**: hỏi về “AI” nhưng dữ liệu nằm ở node “Artificial Intelligence”.
3. **Tăng chi phí lưu trữ và truy vấn**: nhiều node/edge dư thừa làm graph lớn giả tạo.
4. **Giảm chất lượng reasoning**: LLM nhận context rời rạc, khó tổng hợp chính xác.

Trong GraphRAG, graph index đóng vai trò như một “bản đồ” của dữ liệu. Nếu bản đồ có nhiều điểm trùng tên nhưng không được nối lại, retrieval sẽ kém chính xác. Các nghiên cứu GraphRAG thường nhấn mạnh việc xây dựng graph index từ entity và relationship để hỗ trợ truy vấn/phân tích quan hệ thay vì chỉ dựa vào đoạn văn bản rời rạc. ([arXiv][2])

Một chiến lược deduplication cơ bản:

```text
Bước 1: Chuẩn hóa tên
- lowercase
- bỏ dấu câu
- chuẩn hóa viết tắt nếu có dictionary

Bước 2: So khớp gần đúng
- string similarity
- embedding similarity
- alias matching

Bước 3: Dùng LLM kiểm tra entity giống nhau hay không
- "AI" và "Artificial Intelligence" có cùng entity không?

Bước 4: Merge node
- giữ canonical_name
- lưu aliases
- hợp nhất attributes
- hợp nhất relationships
```

Ví dụ node sau khi merge:

```json
{
  "id": "concept_artificial_intelligence",
  "type": "Concept",
  "name": "Artificial Intelligence",
  "aliases": ["AI", "Trí tuệ nhân tạo", "TTNT"],
  "description": "Field of computer science focused on intelligent systems"
}
```

---

### 3. Query Answering: BFS khác gì vector search thông thường?

**Vector search** tìm các đoạn/chunk/entity có embedding gần nhất với câu hỏi. Nó mạnh khi câu hỏi có nội dung gần về mặt ngữ nghĩa với tài liệu. Nhưng nó thường yếu ở các câu hỏi cần đi qua nhiều quan hệ, ví dụ: “Chủ đề nào là prerequisite của phần này?”, “Khái niệm này liên quan đến bài nào?”, “Từ môn học A đi đến kỹ năng B qua những bước nào?”

**BFS — Breadth-First Search** là thuật toán duyệt đồ thị theo từng “lớp” quan hệ: từ node xuất phát, duyệt các node hàng xóm ở khoảng cách 1, rồi khoảng cách 2, rồi khoảng cách 3. NetworkX hỗ trợ nhiều thuật toán graph, và bản thân NetworkX là thư viện Python dùng để tạo, thao tác và nghiên cứu cấu trúc/mạng lưới phức tạp. ([NetworkX][3])

So sánh ngắn gọn:

| Tiêu chí        | Vector Search                       | BFS / Graph Traversal                               |
| --------------- | ----------------------------------- | --------------------------------------------------- |
| Đơn vị tìm kiếm | Chunk hoặc embedding vector         | Node và edge                                        |
| Cơ chế          | Gần nhau trong không gian embedding | Liên kết trực tiếp/gián tiếp trong graph            |
| Mạnh ở          | Tìm đoạn văn liên quan ngữ nghĩa    | Multi-hop reasoning, prerequisite, dependency, path |
| Yếu ở           | Có thể bỏ sót quan hệ cấu trúc      | Cần graph được xây tốt                              |
| Ví dụ           | “Tìm đoạn nói về BFS”               | “BFS liên quan đến những topic nào trong 2 bước?”   |

Ví dụ:

```text
Câu hỏi:
"Muốn học Graph Neural Network thì cần học những gì trước?"

Vector search:
- Tìm các đoạn có chữ hoặc ý gần với "Graph Neural Network"

BFS:
- Bắt đầu từ node "Graph Neural Network"
- Đi theo edge PREREQUISITE_OF hoặc REQUIRES
- Lấy các node liên quan:
  - Graph Theory
  - Linear Algebra
  - Neural Network
  - Message Passing
```

Trong GraphRAG thực tế, thường không chọn một trong hai mà kết hợp:

```text
Query → Vector Search tìm seed nodes → BFS/Graph Traversal mở rộng context → LLM tổng hợp câu trả lời
```

Cách này tận dụng được cả **semantic similarity** của vector search và **structural reasoning** của graph traversal.

---

## 2.2. Tìm hiểu công cụ

### 1. NetworkX

**NetworkX** là thư viện Python để tạo, thao tác và phân tích graph/network. Tài liệu chính thức mô tả NetworkX là package dùng cho “creation, manipulation, and study” của các mạng phức tạp. ([NetworkX][4])

Phù hợp cho:

```text
- Prototype GraphRAG nhỏ
- Thử nghiệm BFS, DFS, shortest path, centrality
- Dễ debug vì graph nằm trong memory
- Dễ visualize bằng matplotlib hoặc export sang file
```

Ví dụ đơn giản:

```python
import networkx as nx

G = nx.DiGraph()

G.add_node("Graph Neural Network", type="Topic")
G.add_node("Graph Theory", type="Concept")
G.add_node("Neural Network", type="Concept")

G.add_edge("Graph Theory", "Graph Neural Network", relation="PREREQUISITE_OF")
G.add_edge("Neural Network", "Graph Neural Network", relation="PREREQUISITE_OF")

prerequisites = list(G.predecessors("Graph Neural Network"))
print(prerequisites)
```

Nên dùng NetworkX ở giai đoạn đầu vì sinh viên dễ kiểm tra graph bằng code Python, không cần vận hành database riêng.

---

### 2. Neo4j

**Neo4j** là graph database chuẩn công nghiệp. Neo4j dùng **property graph model**, trong đó node và relationship có thể có label/type và properties. Ngôn ngữ truy vấn chính là **Cypher**, được Neo4j mô tả là ngôn ngữ truy vấn khai báo cho property graph database. ([Graph Database & Analytics][5])

Phù hợp cho:

```text
- Graph lớn hơn, cần lưu trữ bền vững
- Query phức tạp bằng Cypher
- Visualize graph bằng Neo4j Browser / Bloom
- Tích hợp production backend
- Cần index, constraint, transaction
```

Ví dụ Cypher:

```cypher
CREATE (ai:Course {name: "Trí tuệ nhân tạo", credits: 3})
CREATE (search:Topic {name: "Search Algorithms"})
CREATE (ai)-[:CONTAINS]->(search);
```

Query prerequisite:

```cypher
MATCH (pre)-[:PREREQUISITE_OF]->(topic {name: "Graph Neural Network"})
RETURN pre.name;
```

So sánh nhanh với NetworkX:

| Tiêu chí   | NetworkX                            | Neo4j                |
| ---------- | ----------------------------------- | -------------------- |
| Mục tiêu   | Prototype, research, algorithm test | Database production  |
| Lưu trữ    | In-memory                           | Persistent database  |
| Query      | Python API                          | Cypher               |
| Scale      | Nhỏ đến trung bình                  | Trung bình đến lớn   |
| Dễ bắt đầu | Rất dễ                              | Cần setup DB         |
| Visualize  | Tự làm / matplotlib                 | Neo4j Browser, Bloom |

Khuyến nghị: **bắt đầu bằng NetworkX**, sau đó khi schema ổn định thì chuyển sang **Neo4j**.

---

### 3. NodeRAG

**NodeRAG** là framework GraphRAG mã nguồn mở tập trung vào graph-centric RAG. Trang GitHub mô tả NodeRAG là hệ thống RAG dựa trên heterogeneous graph; paper NodeRAG cũng trình bày framework này như một cách tổ chức GraphRAG bằng các node không đồng nhất để cải thiện indexing, retrieval và question answering. ([GitHub][6])

Điểm đáng chú ý:

```text
- Xây dựng trên hướng graph-based RAG
- Dùng heterogeneous graph structure
- Hỗ trợ tích hợp graph algorithms vào workflow RAG
- Mục tiêu là cải thiện retrieval, explainability và multi-hop QA
```

Trong bối cảnh sinh viên, NodeRAG phù hợp để:

```text
- Tham khảo kiến trúc GraphRAG hiện đại
- Học cách tổ chức node/entity/document/chunk trong cùng graph
- Prototype nhanh nếu project cần graph retrieval
- So sánh với cách tự xây bằng NetworkX
```

Tuy nhiên, cần lưu ý: NodeRAG là framework nghiên cứu/mã nguồn mở mới hơn Neo4j và NetworkX. Vì vậy, nên dùng nó để học và thử nghiệm, còn nếu làm hệ thống ổn định thì vẫn nên hiểu rõ graph schema, extraction pipeline và retrieval logic thay vì phụ thuộc hoàn toàn vào framework.

---

## Checklist sinh viên cần trả lời trước khi code

### A. Entity Extraction

Sinh viên cần trả lời được:

```text
1. Entity type nào sẽ có trong graph?
   Ví dụ: Course, Chapter, Topic, Concept, Algorithm, LearningOutcome, Reference

2. Attribute nào gắn vào từng entity?
   Ví dụ: name, description, difficulty, source_page, source_file

3. Relationship nào cần hỗ trợ?
   Ví dụ: CONTAINS, PREREQUISITE_OF, RELATED_TO, EXPLAINS, ASSESSED_BY

4. Prompt extraction trả về JSON schema như thế nào?
```

Ví dụ JSON schema:

```json
{
  "entities": [
    {
      "id": "string",
      "type": "Course | Chapter | Topic | Concept | Algorithm",
      "name": "string",
      "attributes": {
        "description": "string",
        "source": "string"
      }
    }
  ],
  "relationships": [
    {
      "source": "entity_id",
      "target": "entity_id",
      "type": "CONTAINS | PREREQUISITE_OF | RELATED_TO",
      "evidence": "text span from source"
    }
  ]
}
```

---

### B. Graph Construction

Sinh viên cần trả lời được:

```text
1. Node key là gì?
   Ví dụ: normalized_name + type

2. Có alias dictionary không?
   Ví dụ: AI = Artificial Intelligence = Trí tuệ nhân tạo

3. Khi 2 node trùng thì merge thế nào?
   - giữ attributes nào?
   - cộng dồn source evidence?
   - merge relationships ra sao?

4. Edge có trọng số không?
   Ví dụ: confidence_score, frequency, source_count

5. Có lưu provenance không?
   Ví dụ: entity/edge lấy từ file nào, trang nào, đoạn nào
```

---

### C. Query Answering

Sinh viên cần trả lời được:

```text
1. Query sẽ tìm seed node bằng cách nào?
   - keyword search
   - vector search
   - entity linking bằng LLM

2. Sau khi có seed node, mở rộng graph mấy hop?
   - 1-hop cho câu hỏi đơn giản
   - 2-hop hoặc 3-hop cho prerequisite/multi-hop reasoning

3. Edge type nào được phép duyệt?
   Ví dụ: với câu hỏi prerequisite, chỉ duyệt PREREQUISITE_OF / REQUIRES

4. Context đưa vào LLM gồm gì?
   - node descriptions
   - relationships
   - source chunks
   - evidence text

5. Trả lời có cần citation/provenance không?
```

---

## Lộ trình thực hành đề xuất

### Giai đoạn 1: Prototype với NetworkX

```text
Input PDF/Text
→ Chunking
→ LLM Entity/Relation Extraction
→ Deduplication
→ Build NetworkX graph
→ BFS / shortest path / neighbor retrieval
→ LLM answer
```

Mục tiêu: sinh viên hiểu graph hoạt động thế nào.

---

### Giai đoạn 2: Thêm Vector Search

```text
Question
→ Embed question
→ Vector search lấy seed chunks/entities
→ Map sang graph nodes
→ BFS mở rộng context
→ LLM answer
```

Mục tiêu: kết hợp semantic retrieval và graph traversal.

---

### Giai đoạn 3: Chuyển sang Neo4j

```text
NetworkX graph
→ Export nodes/edges
→ Import Neo4j
→ Query bằng Cypher
→ Tích hợp backend API
```

Mục tiêu: tiến gần hơn production.

---

### Giai đoạn 4: Thử NodeRAG

```text
So sánh:
- Tự xây NetworkX GraphRAG
- NodeRAG framework
- Neo4j-backed GraphRAG
```

Mục tiêu: đánh giá trade-off giữa tự kiểm soát pipeline và dùng framework có sẵn.

---

## Kết luận ngắn

Sinh viên cần hiểu rằng GraphRAG không chỉ là “RAG + graph database”. Phần quan trọng nhất là **thiết kế graph schema**, **trích xuất entity/relation chính xác**, **deduplicate tốt**, và **truy vấn đúng kiểu câu hỏi**. NetworkX phù hợp để học và prototype, Neo4j phù hợp khi cần graph database thật, còn NodeRAG là framework đáng tham khảo để triển khai GraphRAG hiện đại dựa trên heterogeneous graph.

[1]: https://github.com/microsoft/graphrag?utm_source=chatgpt.com "microsoft/graphrag: A modular graph-based Retrieval- ..."
[2]: https://arxiv.org/abs/2404.16130?utm_source=chatgpt.com "A Graph RAG Approach to Query-Focused Summarization"
[3]: https://networkx.org/documentation/stable/reference/index.html?utm_source=chatgpt.com "Reference — NetworkX 3.6.1 documentation"
[4]: https://networkx.org/?utm_source=chatgpt.com "NetworkX — NetworkX documentation"
[5]: https://neo4j.com/docs/cypher-manual/current/introduction/?utm_source=chatgpt.com "Introduction - Cypher Manual"
[6]: https://github.com/Terry-Xu-666/NodeRAG?utm_source=chatgpt.com "Terry-Xu-666/NodeRAG"

