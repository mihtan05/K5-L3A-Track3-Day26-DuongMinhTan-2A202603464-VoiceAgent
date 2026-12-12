# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

**Domain:** quy định của Lab Day 26 Voice Agent (README, CHECKPOINTS, RULES, RUBRIC, SUBMISSION).
**Người dùng:** học viên K5 đang làm lab, cần hỏi nhanh mà không phải mở năm file.
**Phạm vi:** hạn nộp, gia hạn, đặt tên repo, video demo, thang điểm, bonus, dùng AI, lộ key, yêu cầu
của knowledge base, eval và tuning. **Ngoài phạm vi:** mọi thứ khác (học phí, điểm thi, tin tức,
thời tiết) thì từ chối.

```mermaid
flowchart LR
    U(["Học viên"]) -->|giọng nói| T1["WebRTC in"]
    T1 --> STT["STT"]
    STT --> UA["User aggregator<br/>Silero VAD + smart-turn"]
    UA --> LLM["LLM"]
    LLM <-->|search_knowledge| KB[("knowledge/faq.md<br/>18 mục")]
    LLM --> TTS["TTS"]
    TTS --> T2["WebRTC out"] -->|giọng nói| U
    T2 --> AA["Assistant aggregator"]
    UA -.->|user| LOG[("logs/transcript-*.jsonl")]
    AA -.->|assistant| LOG
    OBS["UserBotLatencyObserver"] -.->|latency| LOG
```

Một phiên trong `bot.py`: âm thanh vào qua WebRTC, STT chuyển thành chữ, user aggregator dùng VAD và
smart-turn để quyết định khi nào hết lượt, LLM gọi `search_knowledge` rồi trả lời, TTS đọc ra loa.
Mỗi phiên ghi một file JSONL gồm dòng `config`, các lượt `user` và `assistant`, và dòng `latency`.

### Đo latency tự động (bài nâng cao C)

`make_latency_observer` trong `bot.py` dùng `UserBotLatencyObserver` có sẵn của Pipecat và ghi kết quả
vào transcript. `voice-agent latency "logs/transcript-*.jsonl"` in trung bình và p90 từng phiên.

Đề gợi ý đo từ `UserStoppedSpeakingFrame`. Frame này chỉ phát ra **sau khi** VAD và smart-turn đã kết
luận hết lượt, nên số đo sẽ thiếu đúng phần mà `VAD_STOP_SECS` điều khiển. Observer này lấy
`VADUserStoppedSpeakingFrame.timestamp - stop_secs`, tức lúc người dùng thật sự ngừng nói, tới
`BotStartedSpeakingFrame`. Giới hạn: đo ở phía server, chưa gồm thời gian mạng và bộ đệm loa của
trình duyệt.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | TODO | TODO | TODO |
| LLM | TODO | TODO | TODO |
| TTS | TODO | TODO | TODO |
| VAD / turn-taking | TODO | TODO | TODO |
| Knowledge base | 18 mục, soạn từ 5 tài liệu của đề | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Ngưỡng 0.2 tách được 15 câu trong phạm vi (điểm thấp nhất 0.26) và 5 câu ngoài phạm vi (dưới 0.2) |

## 3. Grounding và an toàn

- **System prompt** (`prompts.py`) bắt buộc gọi `search_knowledge` trước mọi câu hỏi kiến thức, chỉ dùng
  thông tin tool trả về, tối đa 3 câu ngắn, không markdown hay ký hiệu vì câu trả lời được đọc thành
  tiếng. Chào hỏi và cảm ơn thì không gọi tool. Câu mơ hồ thì hỏi lại một câu ngắn.
- **Không tìm thấy:** mục nào có điểm dưới `KB_MIN_SCORE` bị loại. Khi không còn mục nào, tool trả
  `found=false` cùng danh sách rỗng, nên LLM không có dữ liệu để suy diễn và phải nói "Xin lỗi, mình
  chưa có thông tin này trong tài liệu."
- **Giới hạn:** tìm kiếm theo từ khoá có thể trả `found=true` cho mục chỉ trùng vài từ. Lúc đó việc từ
  chối phụ thuộc vào quy tắc "chỉ dùng thông tin tool trả về" trong prompt, không được code bảo đảm.
- **Không đưa kiến thức vào persona.** Mọi dữ kiện nằm trong `knowledge/faq.md`.
- **Log:** chỉ ghi chữ của từng lượt, cấu hình và latency. Không ghi âm thanh. `config_line` loại mọi
  trường API key, kể cả dạng đã che, và có test. `logs/*` và `.env` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | Bot dừng nói và nghe câu mới (`ALLOW_INTERRUPTIONS=true`), lượt bị ngắt ghi `interrupted: true` | TODO |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo trước khi chạy. Nếu lỗi giữa phiên: Pipecat thử kết nối lại, gửi lỗi về trang client, server không dừng | Đã thử 401 với key sai: `check` báo "key bị từ chối (HTTP 401)"; trong phiên, TTS báo `invalid_api_key`, thử kết nối lại nhưng thất bại, người dùng không nghe thấy gì. 429: đã gặp khi hết 50 lượt miễn phí mỗi ngày của OpenRouter (API trả HTTP 429), phải đổi sang Groq. Chưa thử timeout |
| Người dùng im lặng lâu | Bot chờ, không tự nói | TODO |

## 6. Reproducibility

- Python 3.12.10, `pipecat-ai` 1.18.0, Windows 11, server chạy local.
- Cài đặt: `python -m pip install -e ".[dev,local]"` (`local` là Whisper và Piper chạy trên máy), copy
  `.env.example` thành `.env`, điền key.
- Phần cứng: Ryzen 5 5600H, 16 GB RAM, RTX 3050 Laptop 4 GB (Whisper chạy trên GPU).
- Chạy: `voice-agent run`, mở <http://localhost:7860/client>.
- Kiểm tra offline: `voice-agent eval` và `pytest -q`.
- Đọc latency: `voice-agent latency "logs/transcript-*.jsonl"`.
- Mạng và tai nghe/micro khi đo: TODO
