"""Speech-to-text and text-to-speech utilities (preserving voice.py functionality)."""

from __future__ import annotations

import io
import tempfile

import speech_recognition as sr
from gtts import gTTS
from pydub import AudioSegment


def speech_to_text(audio_bytes: bytes) -> tuple[str, str]:
    """Convert recorded microphone bytes to text. Returns (text, error_message)."""
    recognizer = sr.Recognizer()
    audio_file = io.BytesIO(audio_bytes)

    wav_io: io.BytesIO | None = None
    try:
      audio_segment = AudioSegment.from_file(audio_file, format="webm")
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
    except Exception:
        # Fallback if incoming bytes are already WAV and ffmpeg/avconv is unavailable
        audio_file.seek(0)
        wav_io = audio_file

    try:
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)
        return text, ""
    except sr.UnknownValueError:
        return "", "Could not understand audio clearly. Please speak closer to the microphone."
    except Exception as exc:
        return "", f"Speech recognition failed: {exc}"


def speak_text(text: str, lang: str = "en") -> str:
    """Synthesize text to an MP3 file path using gTTS."""
    cleaned = text.replace("*", "").replace("#", "").strip()
    if len(cleaned) > 1200:
        cleaned = cleaned[:1200]
    tts = gTTS(cleaned or "No response text available.", lang=lang)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)
    return temp_file.name
