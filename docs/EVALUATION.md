# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (20/20)
```

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | mấy giờ là hết hạn nộp vậy | TODO | TODO | TODO | TODO |
| 2 | em nộp trễ thì có xin gia hạn được không | TODO | TODO | TODO | TODO |
| 3 | nop bai len dau | TODO | TODO | TODO | TODO |
| 4 | một nhóm được mấy bạn | TODO | TODO | TODO | TODO |
| 5 | tên repo phải đặt sao cho đúng | TODO | TODO | TODO | TODO |
| 6 | lỡ đặt tên repo sai thì trừ bao nhiêu | TODO | TODO | TODO | TODO |
| 7 | trong video phải quay những tình huống gì | TODO | TODO | TODO | TODO |
| 8 | up video lên google drive hay youtube | TODO | TODO | TODO | TODO |
| 9 | dung chat gpt lam bai co bi cam khong | TODO | TODO | TODO | TODO |
| 10 | bịa số liệu đo độ trễ thì sao | TODO | TODO | TODO | TODO |
| 11 | em lỡ đẩy key lên github rồi | TODO | TODO | TODO | TODO |
| 12 | bài này chấm điểm theo những tiêu chí nào | TODO | TODO | TODO | TODO |
| 13 | làm bài nâng cao được thêm mấy điểm | TODO | TODO | TODO | TODO |
| 14 | cần thử bao nhiêu cấu hình khi tuning | TODO | TODO | TODO | TODO |
| 15 | lab này làm trong bao lâu | TODO | TODO | TODO | TODO |
| 16 | giá vàng hôm nay bao nhiêu *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 17 | thời tiết Hà Nội ngày mai *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 18 | căng tin trường bán món gì ngon *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 19 | học phí học kỳ này bao nhiêu *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 20 | điểm thi giữa kỳ môn này khi nào có *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 15 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

1. **Retrieval: heading thiếu từ người dùng hay nói.** Bản nháp đầu đạt 84% (16/19). Ba câu trượt:

   | Câu hỏi | Kết quả sai | Sửa heading |
   | --- | --- | --- |
   | mấy giờ là hết hạn nộp vậy | Lấy nhầm mục gia hạn nộp muộn | Thêm "mấy giờ", "hết hạn" |
   | dung chat gpt lam bai co bi cam khong | Không tìm thấy, vì "ChatGPT" viết liền là một từ khác "chat gpt" | Viết "Chat GPT", thêm "bị cấm" |
   | bài này chấm điểm theo những tiêu chí nào | Không tìm thấy | Thêm "được chấm điểm theo tiêu chí" |

   Đã sửa ở knowledge base, giữ nguyên câu hỏi, rồi thêm một câu ngoài phạm vi: 20/20. Cách sửa này
   chỉ vá từng cách nói. Từ đồng nghĩa chưa có trong heading vẫn có thể trượt; muốn xử lý tận gốc
   cần tìm kiếm bằng embedding.
2. **LLM nhỏ không gọi tool.** Thử bằng chữ 6 câu với `qwen2.5:3b` và `qwen2.5:7b` trên Ollama, cùng
   prompt và tool của agent: cả hai không gọi `search_knowledge` lần nào. Chúng báo "chưa có thông tin"
   với câu có trong tài liệu; bản 3B còn tự bịa các bước xử lý khi lộ key. Nguyên nhân là model bỏ qua
   quy tắc trong prompt, không phải lỗi retrieval. Cách xử lý: chọn LLM gọi tool ổn định và kiểm tra
   dòng `tool=search_knowledge` trong log trước khi đánh giá bằng giọng nói.
   Thử tiếp trên Groq, vẫn bằng chữ, đủ 20 câu:

   | Model và prompt | Gọi tool | Lấy đúng mục hoặc từ chối đúng ở bước tìm kiếm |
   | --- | ---: | --- |
   | `qwen/qwen3.8-27b`, prompt gốc | 6/20 | Loại: 3 câu lỗi gọi tool, bịa mẫu tên repo |
   | `openai/gpt-oss-120b`, prompt gốc | 20/20 | 17/20. Model tự chèn "Lab Day 26" vào query nên trượt câu 3, 4, 15 |
   | `openai/gpt-oss-120b`, yêu cầu chép nguyên văn query | 18/20 | Hết trượt, nhưng câu 10 và 11 (kể tình huống, không phải câu hỏi) không gọi tool |
   | `openai/gpt-oss-120b`, thêm quy tắc cho câu kể tình huống | 20/20 | 20/20, chạy hai lượt |

   Còn tồn tại: ở câu 9 và 11 model đôi khi vẫn thêm ý ngoài tài liệu (ví dụ "tạo key mới").
3. **Whisper tự bịa chữ khi gặp đoạn tiếng ngắn hoặc tiếng ồn.** Phiên baseline `b9df6991` có 3 lượt
   Whisper ghi "Hãy subscribe cho kênh La La School Để không bỏ lỡ những video hấp dẫn". Một lượt
   trong đó làm mất câu trả lời về lộ API key vì hệ thống tưởng người dùng nói chen. Ba phiên
   sau không gặp lại, chưa rõ vì sao. Chưa có bản sửa trong code: thử riêng Whisper với đoạn ồn và
   im lặng thì nó vẫn bịa chữ, nên rủi ro còn. Đề xuất: bỏ qua đoạn nói quá ngắn.

## 5. Bài nâng cao C: đo latency trước và sau

Cùng một phiên, so cách bấm giờ tay (trước) với observer (sau).

| Lượt | Bấm giờ tay (s) | Observer (s) | Chênh lệch (s) |
| --- | ---: | ---: | ---: |
| 1 | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO |
| 4 | TODO | TODO | TODO |
| 5 | TODO | TODO | TODO |

Nhận xét: TODO
