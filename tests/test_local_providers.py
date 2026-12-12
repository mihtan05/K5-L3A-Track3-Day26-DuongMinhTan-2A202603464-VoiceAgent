"""STT whisper và TTS piper chạy trên máy, không cần API key."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from voice_agent.cli import main
from voice_agent.config import ConfigError, load_config


@pytest.fixture
def local_env(base_env):
    return {
        **base_env,
        "STT_PROVIDER": "whisper",
        "TTS_PROVIDER": "piper",
        "TTS_VOICE": "vi_VN-vais1000-medium",
    }


def test_local_providers_need_no_extra_key(local_env):
    cfg = load_config(local_env)
    cfg.validate()
    assert cfg.model_for("stt") == "small"
    assert "whisper:small" in cfg.summary()["stt"]


def test_piper_rejects_cloud_voice(local_env):
    with pytest.raises(ConfigError, match="TTS_VOICE với piper"):
        load_config({**local_env, "TTS_VOICE": "marin"}).validate()


def test_check_online_skips_local_providers(local_env, monkeypatch, capsys):
    for key, value in local_env.items():
        monkeypatch.setenv(key, value)
    pinged = []
    monkeypatch.setattr(
        "voice_agent.cli.ping_provider", lambda cfg, p: pinged.append(p) or (True, "key hợp lệ")
    )
    assert main(["check", "--online"]) == 0
    assert pinged == ["openai"]


def test_whisper_service_uses_configured_model_and_language(local_env, monkeypatch):
    whisper = pytest.importorskip("pipecat.services.whisper.stt")
    from voice_agent.services import build_stt

    loaded = []
    monkeypatch.setattr(
        whisper, "WhisperModel", lambda name, **kw: loaded.append(name) or SimpleNamespace()
    )
    stt = build_stt(load_config({**local_env, "STT_MODEL": "medium"}))
    assert loaded == ["medium"]
    assert stt._settings.language == "vi"


def test_piper_service_uses_voice_and_speed(local_env, monkeypatch):
    piper = pytest.importorskip("pipecat.services.piper.tts")
    from voice_agent.services import build_tts

    monkeypatch.setattr(piper, "download_voice", lambda *a, **kw: None)
    monkeypatch.setattr(piper.PiperVoice, "load", lambda path, **kw: path)
    tts = build_tts(load_config({**local_env, "TTS_SPEED": "1.25"}))
    assert tts._voice.name == "vi_VN-vais1000-medium.onnx"
    assert tts._settings.length_scale == pytest.approx(0.8)  # nhanh hơn = âm tiết ngắn hơn


def test_whisper_receives_hotwords(local_env, monkeypatch):
    whisper = pytest.importorskip("pipecat.services.whisper.stt")
    from voice_agent.services import build_stt

    monkeypatch.setattr(whisper, "WhisperModel", lambda name, **kw: SimpleNamespace())
    assert build_stt(load_config(local_env))._settings.hotwords is None
    stt = build_stt(load_config({**local_env, "STT_HOTWORDS": "repo GitHub"}))
    assert stt._settings.hotwords == "repo GitHub"


def test_hotwords_shown_in_summary(local_env):
    cfg = load_config({**local_env, "STT_HOTWORDS": "repo GitHub"})
    assert "repo GitHub" in cfg.summary()["stt"]


@pytest.mark.parametrize(
    ("heard", "expected"),
    [
        ("Hãy subscribe cho kênh La La School Để không bỏ lỡ những video hấp dẫn", []),
        ("Cảm ơn các bạn đã theo dõi và hẹn gặp lại.", []),
        ("Up video lên Google Drive hay YouTube?", ["Up video lên Google Drive hay YouTube?"]),
        ("Cảm ơn bạn, hẹn gặp lại", ["Cảm ơn bạn, hẹn gặp lại"]),
    ],
)
async def test_whisper_hallucinations_are_dropped(local_env, monkeypatch, heard, expected):
    whisper = pytest.importorskip("pipecat.services.whisper.stt")
    from voice_agent.services import build_stt

    segment = SimpleNamespace(text=heard, no_speech_prob=0.0)
    model = SimpleNamespace(transcribe=lambda audio, **kw: ([segment], None))
    monkeypatch.setattr(whisper, "WhisperModel", lambda name, **kw: model)
    stt = build_stt(load_config(local_env))
    frames = [f async for f in stt.run_stt(b"\x00\x00" * 160)]
    assert [f.text.strip() for f in frames] == expected
