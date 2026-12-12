"""Whisper chạy trên máy, bỏ các câu Whisper tự bịa khi gặp tiếng ồn hoặc đoạn nói quá ngắn."""

from __future__ import annotations

import re

from loguru import logger
from pipecat.frames.frames import TranscriptionFrame
from pipecat.services.whisper.stt import WhisperSTTService

# Câu kết video YouTube có trong dữ liệu huấn luyện; đã gặp thật trong transcript.
# shortcut: chỉ chặn các mẫu đã biết, cần lọc theo độ dài/năng lượng âm thanh nếu gặp mẫu mới.
HALLUCINATION = re.compile(r"subscribe cho kênh|các bạn đã theo dõi|hẹn gặp lại các bạn", re.I)


class FilteredWhisperSTTService(WhisperSTTService):
    async def run_stt(self, audio: bytes):
        async for frame in super().run_stt(audio):
            if isinstance(frame, TranscriptionFrame) and HALLUCINATION.search(frame.text):
                logger.info("Bỏ câu Whisper tự bịa: {!r}", frame.text)
                continue
            yield frame
