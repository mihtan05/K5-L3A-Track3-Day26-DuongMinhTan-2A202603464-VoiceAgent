# Hoàn thành Lab Day 26 Voice Agent — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Đủ CP1–CP5 và một bài nâng cao (C: đo latency), `voice-agent submission-check` báo "Sẵn sàng nộp bài", CI xanh, link repo nộp trên LMS.

**Architecture:** Giữ nguyên pipeline Pipecat. Thay dữ liệu (`knowledge/faq.md`, `eval/questions.json`) và thêm một lớp mỏng: `UserBotLatencyObserver` có sẵn của Pipecat ghi latency vào transcript JSONL, lệnh `voice-agent latency` tổng hợp. Làm bài C trước CP4 vì nó tạo ra số đo cho bảng tuning.

**Tech Stack:** Python 3.12, `pipecat-ai` 1.18.x, pytest, ruff.

**Spec:** [README](../../../README.md), [CHECKPOINTS](../../../CHECKPOINTS.md), [RUBRIC](../../../RUBRIC.md), [RULES](../../../RULES.md), [SUBMISSION](../../../SUBMISSION.md), [bài nâng cao](../../advanced/README.md).

## Tiến độ theo checkpoint

| Task | Checkpoint | Ai làm | Cần API key? |
| --- | --- | --- | :---: |
| 1. Môi trường | CP1 | Claude | Không |
| 2. Knowledge base và bộ eval | CP2, CP3 | Claude, bạn đọc duyệt | Không |
| 3. Đo latency tự động | Nâng cao C | Claude | Không |
| 4. Phần tài liệu không cần số đo | CP5 | Claude | Không |
| 5. Baseline bằng giọng nói | CP1 | **Bạn nói**, Claude đọc log | **Có** |
| 6. Tuning | CP4 | **Bạn nói**, Claude tổng hợp | **Có** |
| 7. Đánh giá bằng giọng nói | CP5 | **Bạn nói**, Claude tổng hợp | **Có** |
| 8. Video và nộp bài | CP5 | **Bạn quay và nộp** | **Có** |

Task 1–4 làm được ngay. Task 5–8 bị chặn cho tới khi có key.

## Global Constraints

- Số latency, transcript, kết quả đánh giá **phải đo thật, không để AI tạo ra**. Ô nào chưa đo thì giữ `TODO`.
- KB ≥ 15 mục; eval ≥ 15 câu, ≥ 3 câu `"expect": null`; retrieval ≥ 80%.
- Tuning ≥ 3 cấu hình, mỗi cấu hình cùng ≥ 5 câu.
- Không commit `.env`, API key, file ghi âm, video, `logs/*`. Không in key ra màn hình hay log.
- `KB_MIN_SCORE` giữ 0.2: CI chạy eval với mặc định, không đọc `.env`.
- Python `>=3.11,<3.15`; ruff line-length 100; không thêm dependency.
- Lệnh chạy bằng PowerShell trong venv (`.\.venv\Scripts\Activate.ps1`).
- Làm trên nhánh `lab-day26`, merge vào `main` ở Task 8.

## Review Focus

1. PowerShell không tự bung `logs/transcript-*.jsonl`: lệnh `latency` phải tự bung (Task 3).
2. Phiên kết nối rồi thoát, không có lượt nào: báo rõ, không crash (Task 3).
3. Chỉ có một lượt đo: p90 bằng chính giá trị đó (Task 3).
4. Câu chào của bot không phải một lượt trả lời: không tính latency (Task 3).
5. Dòng cấu hình ghi vào transcript không được chứa key, kể cả key đã che (Task 3).

---

### Task 1: Môi trường (CP1, phần offline)

**Files:** không sửa file nào được track.

- [ ] **Step 1:** `git switch -c lab-day26`
- [ ] **Step 2:** `py -3.12 -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -e ".[dev]"; Copy-Item .env.example .env`
- [ ] **Step 3:** `ruff check .; pytest -q`. Expected: tất cả pass trước khi sửa gì. Nếu fail thì dừng và tìm nguyên nhân.

### Task 2: Knowledge base và bộ eval (CP2, CP3)

Domain: quy định của chính Lab Day 26, người dùng là học viên. Bản dưới đây đã chạy thử với `run_eval`: 18 mục, 20 câu, **20/20**. Bản nháp trước đó đạt 16/19 (84%); ba câu trượt vì heading thiếu từ người dùng hay nói ("hết hạn", "Chat GPT", "chấm điểm"). Sửa heading, không sửa câu hỏi. Ghi lại làm ví dụ lỗi retrieval ở Task 7.

**Files:**
- Modify: `knowledge/faq.md`, `eval/questions.json` (thay toàn bộ)
- Modify: `.env.example` và `.env` (ba dòng `AGENT_*`)

- [ ] **Step 1: Thay `knowledge/faq.md`**

```markdown
# Knowledge base — Quy định Lab Day 26 Voice Agent

Nguồn: README.md, CHECKPOINTS.md, RULES.md, RUBRIC.md và SUBMISSION.md của đề bài.

## Hạn nộp bài (deadline) là mấy giờ, khi nào hết hạn?
Hạn nộp là 23 giờ 59 phút ngày làm lab, theo giờ Việt Nam.

## Có được gia hạn nộp muộn không?
Coach có thể gia hạn tối đa 48 giờ. Bài nộp sau thời gian đó được xử lý theo quy định của coach và chương trình.

## Nộp bài ở đâu, ai phải nộp?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả khi làm nhóm. Ai không nộp trên LMS thì được tính là chưa nộp bài.

## Làm nhóm tối đa mấy người?
Bạn có thể làm cá nhân hoặc làm nhóm từ 2 đến 3 người. Bài nhóm dùng chung một repo của trưởng nhóm và phải điền đủ file TEAM.

## Đặt tên repo theo mẫu nào?
Bài cá nhân đặt tên gồm K5, lớp L3A hoặc L3B, Track3, Day26, họ tên, mã số sinh viên và VoiceAgent, ngăn cách bằng dấu gạch ngang. Họ tên viết không dấu, không khoảng trắng. Bài nhóm thay họ tên và mã số bằng tên nhóm.

## Đặt sai tên repo bị trừ mấy điểm?
Đặt sai tên repo bị trừ 5 điểm.

## Video demo cần có những gì?
Video quay màn hình có tiếng, dài 1 đến 2 phút, có đủ ba tình huống: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối và một lần ngắt lời bot.

## Tải video demo lên đâu và đặt quyền xem thế nào?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link vào file README trong thư mục report. Không đưa file video vào repo.

## Thiếu link video demo thì mất điểm thế nào?
Không có link video, hoặc link không mở được, thì mục demo end-to-end được 0 điểm. Mục này có 25 điểm.

## Có bị cấm dùng AI như Chat GPT hay Claude không?
Được dùng công cụ AI để viết code và tài liệu, nhưng phải khai báo đã dùng công cụ nào cho phần nào. Bạn cũng phải giải thích được mọi phần mình nộp.

## Số liệu latency và transcript bịa đặt bị xử lý thế nào?
Số liệu latency, transcript và kết quả đánh giá phải đo thật. Nếu bịa đặt, các mục dùng số liệu đó bị 0 điểm.

## Lỡ commit API key lên GitHub thì làm sao?
Hãy thu hồi key đó ngay ở trang của nhà cung cấp, vì chỉ xoá commit là chưa đủ. Commit API key hoặc file môi trường làm mục chất lượng repo bị 0 điểm.

## Bài lab được chấm điểm theo tiêu chí, thang điểm nào?
Tổng 100 điểm bắt buộc. Demo end-to-end 25 điểm, grounding 25 điểm, tuning có số liệu 20 điểm, tài liệu kiến trúc và đánh giá 15 điểm, chất lượng repo 15 điểm.

## Bonus bài nâng cao được cộng bao nhiêu điểm?
Bonus tối đa 10 điểm, cần làm ít nhất một bài nâng cao có code, test mới và số liệu trước sau. Tổng điểm sau khi cộng không vượt quá 100.

## Knowledge base cần tối thiểu bao nhiêu mục?
Knowledge base cần tối thiểu 15 mục, lấy từ tài liệu thật của một lĩnh vực bạn chọn.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
Cần ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi. Độ chính xác tìm kiếm phải đạt từ 80 phần trăm trở lên.

## Phần tuning phải thử mấy cấu hình?
Cần thử ít nhất 3 cấu hình, mỗi cấu hình hỏi cùng ít nhất 5 câu, rồi ghi latency đo thật và kết luận chọn cấu hình nào.

## Thời lượng làm lab và các checkpoint là bao lâu?
Lab kéo dài 4 giờ, chia thành 5 checkpoint. Cài đặt 30 phút, viết knowledge base 60 phút, bộ đánh giá 40 phút, tuning 60 phút, đánh giá bằng giọng nói và nộp bài 50 phút.
```

- [ ] **Step 2: Thay `eval/questions.json`**

```json
[
  {"question": "mấy giờ là hết hạn nộp vậy", "expect": "Hạn nộp bài (deadline) là mấy giờ, khi nào hết hạn?"},
  {"question": "em nộp trễ thì có xin gia hạn được không", "expect": "Có được gia hạn nộp muộn không?"},
  {"question": "nop bai len dau", "expect": "Nộp bài ở đâu, ai phải nộp?"},
  {"question": "một nhóm được mấy bạn", "expect": "Làm nhóm tối đa mấy người?"},
  {"question": "tên repo phải đặt sao cho đúng", "expect": "Đặt tên repo theo mẫu nào?"},
  {"question": "lỡ đặt tên repo sai thì trừ bao nhiêu", "expect": "Đặt sai tên repo bị trừ mấy điểm?"},
  {"question": "trong video phải quay những tình huống gì", "expect": "Video demo cần có những gì?"},
  {"question": "up video lên google drive hay youtube", "expect": "Tải video demo lên đâu và đặt quyền xem thế nào?"},
  {"question": "dung chat gpt lam bai co bi cam khong", "expect": "Có bị cấm dùng AI như Chat GPT hay Claude không?"},
  {"question": "bịa số liệu đo độ trễ thì sao", "expect": "Số liệu latency và transcript bịa đặt bị xử lý thế nào?"},
  {"question": "em lỡ đẩy key lên github rồi", "expect": "Lỡ commit API key lên GitHub thì làm sao?"},
  {"question": "bài này chấm điểm theo những tiêu chí nào", "expect": "Bài lab được chấm điểm theo tiêu chí, thang điểm nào?"},
  {"question": "làm bài nâng cao được thêm mấy điểm", "expect": "Bonus bài nâng cao được cộng bao nhiêu điểm?"},
  {"question": "cần thử bao nhiêu cấu hình khi tuning", "expect": "Phần tuning phải thử mấy cấu hình?"},
  {"question": "lab này làm trong bao lâu", "expect": "Thời lượng làm lab và các checkpoint là bao lâu?"},
  {"question": "giá vàng hôm nay bao nhiêu", "expect": null},
  {"question": "thời tiết Hà Nội ngày mai", "expect": null},
  {"question": "căng tin trường bán món gì ngon", "expect": null},
  {"question": "học phí học kỳ này bao nhiêu", "expect": null},
  {"question": "điểm thi giữa kỳ môn này khi nào có", "expect": null}
]
```

- [ ] **Step 3: Đổi danh tính agent trong `.env.example` và `.env`**

```text
AGENT_NAME=Trợ giảng Day 26
AGENT_GREETING=Chào bạn, mình là trợ giảng ảo của Lab Day 26. Bạn muốn hỏi gì về quy định và cách nộp bài?
AGENT_PERSONA=Bạn thân thiện, nói ngắn gọn như một trợ giảng. Bạn hỗ trợ học viên về quy định, cách chấm điểm và cách nộp bài Lab Day 26.
```

- [ ] **Step 4:** `voice-agent eval` → `Retrieval accuracy: 100% (20/20)`. `pytest -q` → pass.
- [ ] **Step 5: Bạn duyệt** 18 mục, đối chiếu với tài liệu gốc. Bạn phải giải thích được từng mục (RULES mục 1).
- [ ] **Step 6:** `git add knowledge eval .env.example; git commit -m "Add Day 26 lab rules knowledge base and eval set"`

### Task 3: Đo latency tự động (nâng cao C)

Dùng `pipecat.observers.user_bot_latency_observer.UserBotLatencyObserver`, không viết observer mới. Nó tính từ lúc người dùng **thật sự** ngừng nói (`VADUserStoppedSpeakingFrame.timestamp - stop_secs`) tới `BotStartedSpeakingFrame`. Nếu tính từ `UserStoppedSpeakingFrame` như gợi ý của đề thì sẽ bỏ sót thời gian chờ VAD, và tuning `VAD_STOP_SECS` sẽ không hiện ra trong số đo. Ghi lý do này vào `ARCHITECTURE.md`.

**Files:**
- Modify: `src/voice_agent/bot.py`, `src/voice_agent/transcript.py`, `src/voice_agent/cli.py`
- Create: `tests/test_latency.py`
- Modify: `README.md` (thêm lệnh vào mục "Lệnh offline hữu ích")

**Interfaces (Produces):**
- `transcript.latency_stats(values: list[float]) -> tuple[float, float]`: (trung bình, p90 nearest-rank: phần tử thứ `ceil(0.9*n)` sau khi sắp xếp).
- `bot.make_latency_observer(transcript: TranscriptLogger) -> UserBotLatencyObserver`: handler `on_latency_measured` gọi `transcript.write("latency", f"{secs:.2f}s", secs=round(secs, 3))`.
- `bot.config_line(cfg: AgentConfig) -> str`: `cfg.summary()` bỏ các khoá thuộc `API_KEY_ENV.values()`, nối bằng ` | `.
- `cli`: `voice-agent latency <path|glob> [...]`.

- [ ] **Step 1: Viết test fail trong `tests/test_latency.py`**

```python
def write_session(dir, name, secs, config=None):
    log = TranscriptLogger(name, log_dir=dir)
    log.write("user", "xin chào")
    if config:
        log.write("config", config)
    for s in secs:
        log.write("latency", f"{s}s", secs=s)
    return log.path

def test_latency_stats_mean_and_p90():
    assert latency_stats([float(n) for n in range(1, 11)]) == (5.5, 9.0)

def test_latency_stats_single_turn():
    assert latency_stats([1.5]) == (1.5, 1.5)

async def test_observer_writes_latency_from_real_end_of_speech(tmp_path):
    # push VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=time.time() - 1.0),
    # rồi BotStartedSpeakingFrame, rồi await asyncio.sleep(0.05) (handler chạy trong task)
    rows = read_transcript(log.path)
    assert rows[0]["role"] == "latency"
    assert rows[0]["secs"] == pytest.approx(1.2, abs=0.1)

async def test_greeting_is_not_a_latency_turn(tmp_path):
    # chỉ push BotStartedSpeakingFrame
    assert not log.path.exists()

def test_config_line_has_no_key(base_env):
    line = config_line(load_config(base_env))
    assert "stop_secs=0.2" in line and "gpt-4.1-mini" in line
    assert "API_KEY" not in line and "sk-" not in line

def test_cli_expands_glob_and_reports_each_session(tmp_path, capsys):
    write_session(tmp_path, "a", [1.0, 2.0], config="vad: stop_secs=0.2")
    write_session(tmp_path, "b", [3.0])          # transcript cũ, không có dòng config
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "stop_secs=0.2" in out and "1.50" in out and "3.00" in out

def test_cli_session_without_turns(tmp_path, capsys):
    path = write_session(tmp_path, "c", [])
    assert main(["latency", str(path)]) == 1
    assert "chưa có lượt nào" in capsys.readouterr().out

def test_cli_no_matching_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co-*.jsonl")]) == 1
```

Với observer, gọi thẳng `await observer.on_push_frame(FramePushed(source, destination, frame, FrameDirection.DOWNSTREAM, timestamp=0))`; `source` chỉ cần có thuộc tính `name` (dùng `SimpleNamespace`).

- [ ] **Step 2:** `pytest tests/test_latency.py -q` → FAIL vì import lỗi.
- [ ] **Step 3: Cài đặt.**
  - `bot.py`: trong `run_bot`, ghi `transcript.write("config", config_line(cfg))` ngay sau khi tạo transcript; truyền `observers=[make_latency_observer(transcript)]` vào `PipelineWorker`.
  - `cli.py`: `cmd_latency` bung từng tham số bằng `glob.glob`, in mỗi phiên một dòng (tên file, số lượt, trung bình, p90) kèm dòng config, hoặc `-` nếu không có; có nhiều phiên thì in thêm dòng tổng. Exit 1 khi không có file hoặc không có lượt nào.
- [ ] **Step 4:** `ruff check .; pytest -q` → pass.
- [ ] **Step 5:** `git add src tests README.md; git commit -m "Record per-turn latency and add voice-agent latency command"`

### Task 4: Phần tài liệu không cần số đo

**Files:** Modify `ARCHITECTURE.md`, `docs/EVALUATION.md`, `report/README.md`

- [ ] **Step 1: `ARCHITECTURE.md`.** Điền mục 1 (domain, người dùng, phạm vi; thêm observer vào sơ đồ), mục 3 (đối chiếu từng quy tắc trong `prompts.py` và `found=false` trong `tools.py`; log không ghi audio, không ghi key), mục 6 (`python --version`, `pip show pipecat-ai`, lệnh chạy). Mục 2, 4 và cột "Đã kiểm tra?" của mục 5 giữ `TODO`.
- [ ] **Step 2: `docs/EVALUATION.md`.** Điền mục 1 bằng output thật của `voice-agent eval`. Tạo sẵn 20 dòng câu hỏi ở mục 2, các cột còn lại giữ `TODO`.
- [ ] **Step 3: `report/README.md`.** Điền họ tên, MSSV, lớp L3A, domain, và khai báo Claude Code: soạn KB và eval, code đo latency, test, soạn tài liệu; số đo và giọng nói do bạn thực hiện.
- [ ] **Step 4:** `git commit -m "Document architecture, grounding and AI usage"`
- [ ] **Step 5:** Push nhánh, mở tab Actions. Hiện repo có **0 lần chạy CI**; nếu GitHub hiện nút "I understand my workflows, go ahead and enable them" thì bấm. Expected: workflow `quality` xanh.

---

## ⛔ Điểm chặn: cần API key

| Cách | Cấu hình | Ghi chú |
| --- | --- | --- |
| A (khuyên dùng) | Một `OPENAI_API_KEY` có credit | Đúng mặc định của đề. Hỏi coach xem lớp có cấp key không |
| B (không có OpenAI) | LLM qua `LLM_BASE_URL` (Groq/OpenRouter), `STT_PROVIDER=deepgram`, `TTS_PROVIDER=cartesia` | Key của endpoint đặt vào `OPENAI_API_KEY`. Deepgram Nova-3 và Cartesia đều nhận `vi`. Chưa kiểm tra mức miễn phí hiện tại |

Bạn tự dán key vào `.env`, **không gửi key vào khung chat**. Xong chạy `voice-agent check --online`, phải thấy "key hợp lệ". Nếu theo cách B, baseline trong bảng tuning là cấu hình B, ghi rõ như vậy.

### Task 5: Baseline bằng giọng nói (CP1)

Đeo tai nghe. Bộ 5 câu dùng chung cho Task 5 và 6:
1. "Mấy giờ là hết hạn nộp vậy?"
2. "Lỡ đặt tên repo sai thì trừ bao nhiêu?"
3. "Cho em hỏi… ờ… trong video phải quay những tình huống gì?" (cố tình ngập ngừng)
4. "Em lỡ đẩy key lên GitHub rồi."
5. "Giá vàng hôm nay bao nhiêu?" (ngoài phạm vi)

- [ ] **Step 1:** `voice-agent run`, mở <http://localhost:7860/client>, hỏi 5 câu, ngắt lời bot một lần.
- [ ] **Step 2:** Với cùng phiên này, bấm giờ bằng tay từng lượt. Đây là số "trước" của bài C, so với số observer đo được.
- [ ] **Step 3:** `voice-agent latency "logs/transcript-*.jsonl"` → có 5 lượt. Ghi mã phiên và vấn đề quan sát được.
- [ ] **Step 4:** Nếu bot bịa hoặc không gọi tool ở câu nào, dùng superpowers:systematic-debugging, sửa `prompts.py` hoặc heading KB, rồi chạy lại từ Step 1.

### Task 6: Tuning (CP4)

Mỗi lần đổi **một** biến, đặt bằng `$env:` (ưu tiên hơn `.env`), hỏi đủ 5 câu, xong `Remove-Item Env:<tên>`.

| # | Thay đổi | Muốn biết |
| --- | --- | --- |
| 0 | Baseline (phiên ở Task 5) | Mốc so sánh |
| 1 | `VAD_STOP_SECS=0.6` | Câu 3 còn bị cắt không, chậm thêm bao nhiêu |
| 2 | `STT_MODEL=gpt-4o-mini-transcribe` | STT nhỏ có nhanh hơn mà vẫn nghe đúng "repo", "key" không |
| 3 | `LLM_MODEL=gpt-4.1` | Model lớn chậm hơn bao nhiêu, có trả lời tốt hơn không |
| 4 | Gộp các thay đổi có lợi | Cấu hình chốt |

Theo cách B thì thay #2 và #3 bằng hai model khác của provider đó.

- [ ] **Step 1:** Chạy #1–#4. Sau mỗi phiên ghi: mã phiên, số lần bị cắt lời, số câu đúng trên 5.
- [ ] **Step 2:** Lấy latency bằng `voice-agent latency`, điền `ARCHITECTURE.md` mục 4 (kèm mã phiên) và mục 2. Kết luận phải nêu trade-off từ số đo.
- [ ] **Step 3:** Cập nhật `.env` và `.env.example` theo cấu hình chốt để người chấm chạy lại được. Trong bảng, ghi rõ giá trị của baseline vì `.env.example` đã đổi.
- [ ] **Step 4:** `pytest -q; git commit -m "Add tuning results and final configuration"`

### Task 7: Đánh giá bằng giọng nói (CP5)

- [ ] **Step 1:** Với cấu hình chốt, hỏi bằng giọng nói đủ **20 câu** trong `eval/questions.json`.
- [ ] **Step 2:** Từ transcript, điền `docs/EVALUATION.md` mục 2 và 3; xoá thông tin cá nhân. Mỗi câu đối chiếu với KB. Câu sai thì ghi sai.
- [ ] **Step 3:** Mục 4: ba lỗi đáng chú ý, phân loại STT / retrieval / prompt / TTS. Lỗi retrieval 84% → 100% ở Task 2 là lỗi thật, dùng được một mục. Thêm bảng trước/sau cho bài C (bấm tay và observer).
- [ ] **Step 4:** Kiểm tra thật từng dòng của mục 5 trong `ARCHITECTURE.md`: nói câu mơ hồ "cái đó bao nhiêu"; ngắt lời; đặt `$env:OPENAI_API_KEY="sk-invalid-test"` rồi `voice-agent check --online` (phải báo 401); im lặng 60 giây. Ghi hành vi quan sát được.
- [ ] **Step 5:** `voice-agent submission-check` → chỉ còn thiếu link video. `git commit -m "Add end-to-end voice evaluation"`

### Task 8: Video và nộp bài

- [ ] **Step 1:** Quay màn hình **có cả tiếng bot và tiếng bạn**, 1–2 phút: một câu đúng, một câu bị từ chối, một lần ngắt lời. Nghe lại trước khi tải lên.
- [ ] **Step 2:** Tải lên Google Drive, đặt quyền *Bất kỳ ai có đường liên kết*, mở thử bằng cửa sổ ẩn danh, dán link `https://drive.google.com/file/d/...` vào `report/README.md`.
- [ ] **Step 3:** `ruff check .; pytest -q; voice-agent submission-check` → "Sẵn sàng nộp bài."
- [ ] **Step 4:** `git status` và `git diff main --stat`: không có `.env`, log, audio, video.
- [ ] **Step 5:** Merge `lab-day26` vào `main`, push, đợi CI trên `main` xanh.
- [ ] **Step 6:** Nộp link repo lên LMS trước 23h59 ngày làm lab.
