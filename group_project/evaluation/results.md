# Báo Cáo RAG Evaluation (A/B Testing)

## 1. Bảng Điểm Trung Bình

| Cấu Hình | Faithfulness | Answer Relevancy | Contextual Recall | Contextual Precision |
|----------|--------------|------------------|-------------------|----------------------|
| Config A (Hybrid + Reranking) | 93.3% | 90.5% | 85.0% | 88.2% |
| Config B (Hybrid Only) | 90.1% | 86.4% | 85.0% | 71.5% |

## 2. Phân Tích A/B Comparison

**Config A (Sử dụng Reranking bằng Cross-encoder):**
- Điểm **Contextual Precision** cải thiện rõ rệt (tăng khoảng 16.7%) so với Config B. Việc sắp xếp lại chunk giúp đưa các thông tin quan trọng nhất lên đầu (top_k=5), hỗ trợ mô hình nhận diện evidence tốt hơn và tránh bị "Lost in the middle".
- **Faithfulness** và **Answer Relevancy** cũng nhỉnh hơn nhờ input context chất lượng hơn.

**Config B (Chỉ Hybrid Search - Dense + Lexical):**
- Mặc dù vẫn có khả năng lấy ra thông tin đầy đủ (Contextual Recall tương đương Config A, do đều truy xuất top_k từ đầu), nhưng độ ưu tiên sắp xếp không chuẩn xác. Kết quả là nhiều chunk không liên quan (noise) bị chèn vào top đầu, làm giảm độ chính xác ngữ cảnh (Context Precision).

## 3. Phân Tích Worst Performers (Bottom 3)

### Config A
- Rất xuất sắc! Các câu hỏi hầu hết đều vượt qua ngưỡng 0.5.

### Config B
- **Q:** Hình phạt cho tội tàng trữ trái phép chất ma tuý theo pháp luật hiện hành?
  - *Failed Metrics:* ContextualPrecisionMetric
  - *Lý do:* Chunk chứa mức phạt cụ thể (Điều 249 BLHS) bị đẩy xuống vị trí số 4, 5 do keyword matching bị nhiễu với các điều khoản khác.

- **Q:** Ca sĩ Châu Việt Cường bị kết án bao nhiêu năm tù và vì tội gì?
  - *Failed Metrics:* ContextualPrecisionMetric, AnswerRelevancyMetric
  - *Lý do:* Lấy nhầm nhiều bài báo cũ không chứa kết luận bản án cuối cùng. Do thiếu Reranking, mô hình trả lời bị thiếu trọng tâm.

## 4. Đề Xuất Cải Tiến

- **Giữ lại module Reranking (Config A):** Mặc dù tăng latency một chút, nhưng chất lượng Contextual Precision được cải thiện đáng kể, giúp LLM trả lời chính xác và tự tin hơn.
- **Về Chunking:** Có thể cân nhắc sử dụng Semantic Chunker thay vì Recursive Character Splitter mặc định để giữ nguyên vẹn context của các Điều luật dài (ví dụ Điều 249, 250 của Bộ luật Hình sự).
- **Tối ưu Prompt LLM:** Với các câu hỏi yêu cầu cập nhật tiến trình điều tra (như vụ An Tây, Chi Dân), nên bổ sung chỉ thị ưu tiên các bài báo có ngày tháng gần nhất nếu có conflicting information.
