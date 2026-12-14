import base64
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from frontend.services.local_speech import make_local_audio


def test_offline_audio_passes_text_through_stdin_and_returns_wav():
    audio = b"RIFF\x04\x00\x00\x00WAVE"
    response = SimpleNamespace(returncode=0, stdout=base64.b64encode(audio).decode())
    with patch("frontend.services.local_speech.sys.platform", "win32"), \
         patch("frontend.services.local_speech.subprocess.run", return_value=response) as run:
        assert make_local_audio("Private case details", "English") == audio
    assert "Private case details" not in " ".join(run.call_args.args[0])
    assert json.loads(run.call_args.kwargs["input"]) == {"text": "Private case details", "language": "en"}


def test_missing_language_voice_is_reported_clearly():
    response = SimpleNamespace(returncode=3, stdout="")
    with patch("frontend.services.local_speech.sys.platform", "win32"), \
         patch("frontend.services.local_speech.subprocess.run", return_value=response):
        with pytest.raises(RuntimeError, match="No offline Hindi voice"):
            make_local_audio("परीक्षण", "Hindi")


def test_audio_player_is_shown_after_preparing_it():
    sample = b"RIFF\x04\x00\x00\x00WAVE"
    with patch("frontend.components.speech.sys.platform", "win32"), \
         patch("frontend.components.speech.make_local_audio", return_value=sample) as render:
        page = AppTest.from_string(
            "from frontend.components.speech import read_answer\nread_answer('Review the source.', 'English', key='test_voice')"
        ).run()
        page.button(key="test_voice_prepare").click().run()
    assert not page.exception
    assert page.get("audio")
    render.assert_called_once_with("Review the source.", "English")
