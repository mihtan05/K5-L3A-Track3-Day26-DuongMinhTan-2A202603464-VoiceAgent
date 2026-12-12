"""Đo latency mỗi lượt: observer ghi vào transcript, lệnh ``voice-agent latency`` tổng hợp."""

from __future__ import annotations

import asyncio
import time
from types import SimpleNamespace

import pytest
from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.bot import config_line, make_latency_observer
from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.transcript import TranscriptLogger, latency_stats, read_transcript


def write_session(log_dir, name, secs, config=None):
    log = TranscriptLogger(name, log_dir=log_dir)
    if config:
        log.write("config", config)
    log.write("user", "xin chào")
    for s in secs:
        log.write("latency", f"{s}s", secs=s)
    return log.path


async def push(observer, frame):
    node = SimpleNamespace(name="test")
    await observer.on_push_frame(
        FramePushed(node, node, frame, FrameDirection.DOWNSTREAM, timestamp=0)
    )
    await asyncio.sleep(0.05)  # Pipecat chạy event handler trong task riêng


def test_latency_stats_mean_and_p90():
    assert latency_stats([float(n) for n in range(10, 0, -1)]) == (5.5, 9.0)


def test_latency_stats_single_turn():
    assert latency_stats([1.5]) == (1.5, 1.5)


async def test_observer_measures_from_real_end_of_speech(tmp_path):
    """Gồm cả thời gian chờ VAD: mốc là lúc ngừng nói, không phải lúc VAD kết luận."""
    log = TranscriptLogger("s", log_dir=tmp_path)
    observer = make_latency_observer(log)
    await push(observer, VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=time.time() - 1.0))
    await push(observer, BotStartedSpeakingFrame())
    rows = read_transcript(log.path)
    assert [r["role"] for r in rows] == ["latency"]
    assert rows[0]["secs"] == pytest.approx(1.25, abs=0.15)


async def test_greeting_is_not_a_latency_turn(tmp_path):
    log = TranscriptLogger("s", log_dir=tmp_path)
    await push(make_latency_observer(log), BotStartedSpeakingFrame())
    assert not log.path.exists()


def test_config_line_has_no_key(base_env):
    line = config_line(load_config(base_env))
    assert "stop_secs=0.2" in line and "gpt-4.1-mini" in line
    assert "API_KEY" not in line and "sk-" not in line


def test_cli_expands_glob_and_reports_each_session(tmp_path, capsys):
    """PowerShell không tự bung ``*`` nên CLI phải tự làm."""
    write_session(tmp_path, "a", [1.0, 2.0], config="vad: stop_secs=0.2")
    write_session(tmp_path, "b", [3.0])  # transcript cũ, không có dòng config
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "stop_secs=0.2" in out and "1.50" in out and "3.00" in out


def test_cli_session_without_turns(tmp_path, capsys):
    path = write_session(tmp_path, "c", [])
    assert main(["latency", str(path)]) == 1
    assert "chưa có lượt nào" in capsys.readouterr().out


def test_cli_no_matching_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co-*.jsonl")]) == 1
    assert "Không tìm thấy" in capsys.readouterr().out
