"""Pronunciation via edge-tts for TT-Translation."""

from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

# Map DeepL-style language codes to a good edge-tts voice
VOICE_MAP = {
    "DE": "de-DE-KatjaNeural",
    "EN-US": "en-US-JennyNeural",
    "EN-GB": "en-GB-SoniaNeural",
    "EN": "en-US-JennyNeural",
    "FR": "fr-FR-DeniseNeural",
    "IT": "it-IT-ElsaNeural",
    "ES": "es-ES-ElviraNeural",
    "PT-PT": "pt-PT-RaquelNeural",
    "PT-BR": "pt-BR-FranciscaNeural",
    "PT": "pt-PT-RaquelNeural",
    "NL": "nl-NL-ColetteNeural",
    "PL": "pl-PL-ZofiaNeural",
    "RU": "ru-RU-SvetlanaNeural",
}


def voice_for(lang: str) -> str:
    """Return an edge-tts voice name for the given language code."""
    if not lang:
        return VOICE_MAP["EN"]
    key = lang.upper()
    if key in VOICE_MAP:
        return VOICE_MAP[key]
    base = key.split("-")[0]
    return VOICE_MAP.get(base, VOICE_MAP["EN"])


def speak(text: str, lang: str = "DE", rate: str = "+0%") -> None:
    """
    Speak `text` in the language `lang` using edge-tts.
    `rate` is a string like "-25%" or "+0%".
    """
    if not text or not text.strip():
        return

    voice = voice_for(lang)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp = Path(f.name)

    try:
        asyncio.run(_speak_async(text.strip(), voice, tmp, rate=rate))
        _trim_leading_silence(tmp)
        _play(tmp)
    finally:
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass


async def _speak_async(text: str, voice: str, outfile: Path, rate: str = "+0%") -> None:
    import edge_tts
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(outfile))


def _trim_leading_silence(path: Path) -> None:
    """Remove leading silence that edge-tts sometimes adds."""
    try:
        from pydub import AudioSegment
        from pydub.silence import detect_leading_silence
        seg = AudioSegment.from_mp3(path)
        lead = detect_leading_silence(seg, silence_threshold=-40)
        if lead > 80:
            seg[lead:].export(str(path), format="mp3")
    except Exception:
        pass


def _play(path: Path) -> None:
    """Play an audio file with a simple platform-specific command."""
    import platform
    import subprocess

    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(["afplay", str(path)], check=False)
        elif system == "Windows":
            subprocess.run(
                ["powershell", "-c", f"(New-Object Media.SoundPlayer '{path}').PlaySync()"],
                check=False,
            )
        else:
            for player in ("ffplay", "mpg123", "mpv", "paplay", "aplay"):
                if subprocess.run(["which", player], capture_output=True).returncode == 0:
                    if player == "ffplay":
                        subprocess.run(["ffplay", "-nodisp", "-autoexit", str(path)], check=False)
                    else:
                        subprocess.run([player, str(path)], check=False)
                    return
            subprocess.run(["xdg-open", str(path)], check=False)
    except Exception:
        pass
