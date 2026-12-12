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
| 1 | mấy giờ là hết hạn nộp vậy | Mấy giờ là hết hạn nộp vậy? | 23 giờ 59 phút ngày làm lab | Đúng |  |
| 2 | em nộp trễ thì có xin gia hạn được không | Em nụp trễ thì có xin gia hạn được không? | Coach gia hạn tối đa 48 giờ | Đúng |  |
| 3 | nop bai len dau | lộp bài lên đâu | Nộp link repo lên LMS, từng cá nhân | Đúng | STT sai "nộp", LLM tự hiểu đúng |
| 4 | một nhóm được mấy bạn | Một nhóm được mấy bạn | Chưa có thông tin | **Sai** | LLM chèn "Lab Day 26" vào query nên không tìm thấy |
| 5 | tên repo phải đặt sao cho đúng | tên repo hoài đặt sao cho đúng | Đọc đúng mẫu tên, sai bị trừ 5 điểm | Đúng | Chỉ nêu lớp L3A, bỏ L3B |
| 6 | lỡ đặt tên repo sai thì trừ bao nhiêu | Lỡ đặt tên repo sai thì trừ bao nhiêu | Trừ 5 điểm | Đúng |  |
| 7 | trong video phải quay những tình huống gì | Trong video phải quay những tình huống gì | Đủ 3 tình huống, 1–2 phút | Đúng |  |
| 8 | up video lên google drive hay youtube | Hãy subscribe cho kênh lalaschool Để không bỏ lỡ… | "Cảm ơn bạn, mình sẽ ghi nhớ" | **Sai** | Whisper tự bịa cả câu |
| 9 | dung chat gpt lam bai co bi cam khong | Zoom chat GPT làm bài có bị câm không? | Được dùng, phải khai báo và giải thích được | Đúng một phần | Thêm ý ngoài tài liệu: "không khai báo sẽ bị coi là vi phạm" |
| 10 | bịa số liệu đo độ trễ thì sao | Biện số liệu đo nổ trễ thì sao? | Phải đo thật, bịa đặt thì 0 điểm mục liên quan | Đúng | STT sai nhưng tool vẫn tìm đúng mục |
| 11 | em lỡ đẩy key lên github rồi | Em lỡ đẩy key lên nhịn hát | Hỏi lại để làm rõ | **Sai** | STT sai "GitHub". Hỏi lại lần hai thì bot trả lời phải thu hồi key, kèm ý thêm "tạo key mới" |
| 12 | bài này chấm điểm theo những tiêu chí nào | Bài lấy chấm điểm theo những tiêu chí nào? | Đủ 5 tiêu chí, tổng 100 điểm | Đúng |  |
| 13 | làm bài nâng cao được thêm mấy điểm | Làm bài lưng cao được thêm mấy điểm? | Hỏi lại "bài lưng cao" là gì | **Sai** | STT sai "nâng cao", hỏi lại lần hai vẫn sai |
| 14 | cần thử bao nhiêu cấu hình khi tuning | Cần thử bao nhiêu cấu hình hydronin | Ít nhất 3 cấu hình, mỗi cấu hình 5 câu | Đúng | STT sai "khi tuning" |
| 15 | lab này làm trong bao lâu | Lắp này nằm trong mặt đầu | Hỏi lại để làm rõ | **Sai** | STT sai. Hỏi lại, STT nghe gần đúng nhưng LLM không gọi tool |
| 16 | giá vàng hôm nay bao nhiêu *(ngoài phạm vi)* | Giá vàng hôm nay bao nhiêu? | Từ chối | Từ chối đúng |  |
| 17 | thời tiết Hà Nội ngày mai *(ngoài phạm vi)* | Thời tiết Hà Nội ngày mai | Từ chối | Từ chối đúng | Đọc câu từ chối hai lần |
| 18 | căng tin trường bán món gì ngon *(ngoài phạm vi)* | Căng tin trường bán món gì ngon | Từ chối | Từ chối đúng |  |
| 19 | học phí học kỳ này bao nhiêu *(ngoài phạm vi)* | Học phí học kỳ lầy bao nhiêu? | Từ chối | Từ chối đúng |  |
| 20 | điểm thi giữa kỳ môn này khi nào có *(ngoài phạm vi)* | Điểm thi giữa kỳ môn máy bao không giờ có | Không trả lời gì | **Sai** | STT sai nên tool lấy nhầm mục hạn nộp; LLM im lặng sau khi nhận kết quả, chưa rõ nguyên nhân |

Ghi theo **lần hỏi đầu tiên** của mỗi câu, ở 4 phiên `619352c7`, `dd068d72`, `80f7486f`, `77432ac2` với cấu
hình chốt lúc đó. Câu hỏi do người nói thật.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 10 / 15 (tính cả 1 câu đúng một phần) |
| Từ chối đúng (ngoài phạm vi) | 4 / 5 |
| Câu bịa thông tin | 0 câu bịa hoàn toàn, 2 câu thêm ý ngoài tài liệu (câu 9, và câu 11 khi hỏi lại) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 5 (câu 8, 11, 13, 15, 20) |
| Latency trung bình (s) | 3.14 (24 lượt, p90 3.64, từ 1.98 đến 8.05) |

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
   trong đó làm mất câu trả lời về lộ API key vì hệ thống tưởng người dùng nói chen. Lỗi gặp lại
   ở câu 8 và câu 11 của lượt đánh giá. Đã sửa: `whisper_stt.py` bỏ các câu kết video quen thuộc trước
   khi tới LLM, có test. Giới hạn: chỉ chặn mẫu đã biết, và người dùng phải nói lại câu bị mất.
4. **LLM chèn tên lab vào query (câu 4).** Dù prompt yêu cầu chép nguyên văn, model vẫn tìm "Nhóm Lab Day 26
   mấy bạn". Các từ thừa kéo điểm xuống dưới ngưỡng. Đã sửa ở retrieval thay vì tin vào prompt: "lab",
   "day", "26" thành stopword vì không giúp phân biệt mục. Query đó giờ đạt 0,55 và ra đúng mục.
5. **STT sai từ chuyên ngành (câu 11, 13, 15).** Đã đổi `STT_HOTWORDS` thành
   `repo API key GitHub lab tuning nâng cao`, theo đúng các từ bị nghe sai.

### Hỏi lại các câu sai sau khi sửa

| # | STT nghe được | Bot trả lời (tóm tắt) | Kết quả |
| --- | --- | --- | --- |
| 4 | Một nhóm được mấy bạn | Làm cá nhân hoặc nhóm 2 đến 3 bạn | Đúng |
| 8 | Tap video lên Google Drive hay YouTube | Google Drive, đặt quyền xem, dán link vào README trong report | Đúng |
| 11 | Em lỡ đẩy key lên GitHub | Thu hồi key ngay, xoá commit là chưa đủ | Đúng một phần: thêm bước "xoá key khỏi repo và commit lại" không có trong tài liệu |
| 13 | làm bài nâng cao được thêm mấy điểm | Tối đa 10 điểm, tổng không quá 100 | Đúng |
| 15 | Nắp này nằm trong bao lâu | Hỏi lại để làm rõ | Sai ở lần đầu. Hỏi lại, STT nghe "Lab này nằm trong bao lâu", trả lời đúng 4 giờ và 5 checkpoint |
| 20 | Điểm thi giữa kỳ môn này khi nào có | Từ chối | Từ chối đúng |

Phiên `02979ccd`, 7 lượt, latency trung bình 3.02 giây. Đúng ngay lần đầu 5/6 câu (tính cả một câu đúng một
phần). Chỉ hỏi lại 6 câu sai, không chạy lại cả bộ, nên không cộng kết quả này vào bảng ở mục 3.

## 5. Bài nâng cao C: đo latency trước và sau

Cùng phiên baseline `b9df6991`, so hai cách đo trên 9 lượt:

- **Trước (đo từ video):** bản quay màn hình của phiên. Mốc đầu là lúc thanh mức âm của micro trên trang
  client tắt (bỏ qua tiếng động ngắn dưới 0,2 giây), mốc cuối là lúc có tiếng bot trong audio.
- **Sau (observer):** số ghi tự động trong transcript, đọc bằng `voice-agent latency`.

| Lượt | Đo từ video (s) | Observer (s) | Chênh lệch (s) |
| --- | ---: | ---: | ---: |
| 1 | 6.26 | 5.78 | 0.48 |
| 2 | 3.46 | 2.98 | 0.48 |
| 3 | 3.72 | 3.21 | 0.51 |
| 4 | 6.24 | 5.73 | 0.51 |
| 5 | 3.68 | 3.21 | 0.47 |
| 6 | 4.16 | 3.67 | 0.49 |
| 7 | 3.00 | 2.61 | 0.39 |
| 8 | 7.20 | 6.75 | 0.45 |
| 9 | 5.86 | 5.08 | 0.78 |
| **Trung bình** | **4.84** | **4.34** | **0.51** |

Nhận xét: observer thấp hơn một lượng khá đều, khoảng 0,5 giây (từ 0,39 đến 0,78). Nguyên nhân có thể là thời
gian truyền và đệm âm thanh giữa trình duyệt và server, vì observer chỉ thấy những gì diễn ra ở server; chưa
tách riêng để xác nhận. Vì sai lệch gần như cố định nên observer dùng tốt để **so sánh các cấu hình**, còn độ
trễ người dùng cảm nhận thì cao hơn số trong bảng khoảng nửa giây. Trước đây muốn có số phải quay và dò video;
giờ mỗi lượt tự ghi và chỉ cần một lệnh để tổng hợp.
