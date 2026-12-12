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
Mỗi phiên ghi một file JSONL gồm dòng `config`, các lượt `user` và
`assistant`, dòng `tool` (query và mục tìm được) và dòng `latency`.

### Đo latency tự động (bài nâng cao C)

`make_latency_observer` trong `bot.py` dùng `UserBotLatencyObserver` có sẵn của Pipecat và ghi kết quả
vào transcript. `voice-agent latency "logs/transcript-*.jsonl"` in trung bình và p90 từng phiên.

Đề gợi ý đo từ `UserStoppedSpeakingFrame`. Frame này chỉ phát ra **sau khi** VAD và smart-turn đã kết
luận hết lượt, nên số đo sẽ thiếu đúng phần mà `VAD_STOP_SECS` điều khiển. Observer này lấy
`VADUserStoppedSpeakingFrame.timestamp - stop_secs`, tức lúc người dùng thật sự ngừng nói, tới
`BotStartedSpeakingFrame`. Giới hạn: đo ở phía server. So với bản quay màn hình, số đo thấp hơn độ trễ
thực tế khoảng 0,5 giây, khá đều giữa các lượt (xem `docs/EVALUATION.md` mục 5).

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Whisper `large-v3-turbo` chạy trên GPU của máy | `STT_HOTWORDS=repo API key GitHub lab tuning nâng cao` (lúc tuning #3: `repo API key GitHub deadline video`) | Miễn phí, khoảng 0,5 giây mỗi câu. Hotwords giúp nghe đúng "repo", từ bị sai ở #1 và #2 |
| LLM | Groq `openai/gpt-oss-120b` | `temperature=0.3`, `max_tokens=300` | Gọi tool 20/20 câu khi thử bằng chữ, trong khi `qwen2.5` và `qwen3.8-27b` bỏ qua tool. Hạn mức 1.000 lượt/ngày so với 50 của OpenRouter |
| TTS | Piper `vi_VN-vais1000-medium` chạy trên CPU | `TTS_SPEED=1.0` | Miễn phí, không phụ thuộc mạng. Đổi lại giọng máy móc và đọc từ tiếng Anh chưa chuẩn |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, cho phép ngắt lời | Tăng lên 0,6 giây làm chậm hơn mà câu ngập ngừng vẫn bị tách (#2) |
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
| 0 | Baseline: OpenRouter `nvidia/nemotron-3.5-super-vl:free`, Whisper turbo, Piper, `VAD_STOP_SECS=0.2` (phiên `b9df6991`, 9 lượt) | 4.34 (p90 6.75) | 1 | 3/4 | Whisper tự bịa câu "Hãy subscribe…" 3 lần, một lần làm mất câu trả lời. Không ghi nhận được câu ngoài phạm vi |
| 1 | #0 + LLM Groq `openai/gpt-oss-120b` và prompt chặt hơn (phiên `39e298e6`, 5 lượt) | 2.91 (p90 3.41) | 0 | 4/5 | Nhanh nhất. Sai vì nghe "repo" thành "rồi vô" |
| 2 | #1 + `VAD_STOP_SECS=0.6` (phiên `e73db334`, 6 lượt) | 3.97 (p90 5.73) | 1 | 3/5 | Chậm hơn khoảng 1 giây. Câu ngập ngừng vẫn bị tách thành hai lượt. Nghe sai "repo" và "key" |
| 3 | #1 + `STT_HOTWORDS` (phiên `bfe3a3b8`, 6 lượt) | 3.51 (p90 5.05) | 0 | 4/5 | Nghe đúng "repo". Câu về video bị từ chối ở lần hỏi đầu dù nghe đúng, hỏi lại thì đúng |

Baseline không dùng `.env.example` gốc của đề vì không có key OpenAI. "Đúng / tổng" tính theo lần hỏi đầu
tiên của mỗi câu trong bộ 5 câu: hạn nộp, đặt sai tên repo, tình huống trong video (cố tình ngập ngừng),
lộ key, giá vàng (ngoài phạm vi). Latency tính trên mọi lượt của phiên, đọc bằng `voice-agent latency`.

"Số lần bị cắt lời" đếm từ transcript: câu bị tách thành hai lượt, hoặc câu trả lời bị mất vì hệ thống tưởng
có người nói chen.

**Kết luận:** chốt cấu hình #3.

- Đổi LLM và siết prompt có lợi nhất: #1 giảm 1,43 giây so với baseline. Hai thay đổi này làm cùng lúc
  nên không tách được phần đóng góp của từng cái.
- Không giữ `VAD_STOP_SECS=0.6`: thêm khoảng 1 giây mà không sửa được việc tách câu.
- Giữ hotwords dù trung bình của #3 cao hơn #1 khoảng 0,6 giây. Hotwords sửa đúng từ bị nghe sai, mà
  nghe sai thì trả lời sai. Mỗi phiên chỉ có 5–6 lượt và các lượt dao động từ 2,3 đến 5,1 giây, nên chưa
  đủ để kết luận hotwords làm chậm.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có. 4/5 câu bằng giọng nói từ chối đúng; câu 20 bot im lặng |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Có. Nói "Cái đó bao nhiêu?" thì bot hỏi lại một câu ngắn |
| Người dùng ngắt lời | Bot dừng nói và nghe câu mới (`ALLOW_INTERRUPTIONS=true`), lượt bị ngắt ghi `interrupted: true` | Có. Phiên `b9df6991`: bot dừng giữa câu, transcript ghi `interrupted: true` |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo trước khi chạy. Nếu lỗi giữa phiên: Pipecat thử kết nối lại, gửi lỗi về trang client, server không dừng | Đã thử 401 với key sai: `check` báo "key bị từ chối (HTTP 401)"; trong phiên, TTS báo `invalid_api_key`, thử kết nối lại nhưng thất bại, người dùng không nghe thấy gì. 429: đã gặp khi hết 50 lượt miễn phí mỗi ngày của OpenRouter (API trả HTTP 429), phải đổi sang Groq. Chưa thử timeout |
| Người dùng im lặng lâu | Bot chờ, không tự nói | Có. Im lặng 64 giây ở phiên `77432ac2`, bot không tự nói |

## 6. Reproducibility

- Python 3.12.10, `pipecat-ai` 1.18.0, Windows 11, server chạy local.
- Cài đặt: `python -m pip install -e ".[dev,local]"` (`local` là Whisper và Piper chạy trên máy), copy
  `.env.example` thành `.env`, điền key.
- Phần cứng: Ryzen 5 5600H, 16 GB RAM, RTX 3050 Laptop 4 GB (Whisper chạy trên GPU).
- Chạy: `voice-agent run`, mở <http://localhost:7860/client>.
- Kiểm tra offline: `voice-agent eval` và `pytest -q`.
- Đọc latency: `voice-agent latency "logs/transcript-*.jsonl"`.
- Khi đo: server và trình duyệt trên cùng một máy; LLM gọi qua Internet tới Groq.
