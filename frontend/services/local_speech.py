"""Optional offline Windows speech generation for browsers without speech output."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path


_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$request = [Console]::In.ReadToEnd() | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voice = $speaker.GetInstalledVoices() | Where-Object {
        $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq $request.language
    } | Select-Object -First 1
    if (-not $voice) { exit 3 }
    $speaker.SelectVoice($voice.VoiceInfo.Name)
    $speaker.Rate = -1
    $audio = New-Object System.IO.MemoryStream
    try {
        $speaker.SetOutputToWaveStream($audio)
        $speaker.Speak([string]$request.text)
        $speaker.SetOutputToNull()
        [Console]::Out.Write([Convert]::ToBase64String($audio.ToArray()))
    } finally { $audio.Dispose() }
} finally { $speaker.Dispose() }
"""


def make_local_audio(text: str, language: str) -> bytes:
    """Render complete text to WAV in memory without sending it to a provider."""
    if sys.platform != "win32":
        raise RuntimeError("Offline Windows speech is available only on Windows.")
    lang = {"English": "en", "Hindi": "hi", "Kannada": "kn"}.get(language)
    if not lang or not text.strip():
        raise RuntimeError("There is no supported answer to read aloud.")
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    command = base64.b64encode(_SCRIPT.encode("utf-16le")).decode("ascii")
    try:
        result = subprocess.run(
            [str(powershell), "-NoLogo", "-NoProfile", "-NonInteractive", "-EncodedCommand", command],
            input=json.dumps({"text": text, "language": lang}, ensure_ascii=True),
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90,
            check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode == 3:
            raise RuntimeError(f"No offline {language} voice is installed on this computer.")
        if result.returncode:
            raise RuntimeError("The Windows voice could not prepare audio.")
        audio = base64.b64decode(result.stdout.strip(), validate=True)
        if not audio.startswith(b"RIFF") or audio[8:12] != b"WAVE":
            raise ValueError("Invalid WAV output")
        return audio
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        raise RuntimeError("The Windows voice could not prepare audio.") from exc
