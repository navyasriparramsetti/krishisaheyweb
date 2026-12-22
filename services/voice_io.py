"""Speech-to-text and text-to-speech utilities (preserving voice.py functionality)."""

from __future__ import annotations

import io
import tempfile

import speech_recognition as sr
from gtts import gTTS
from pydub import AudioSegment


def speech_to_text(audio_bytes: bytes, language: str = "en-IN") -> tuple[str, str]:
    """Convert recorded microphone bytes to text. Returns (text, error_message)."""
    if not audio_bytes:
        return "", "No audio was recorded. Please try again."

    try:
        # Name the WAV format so pydub can read it without FFmpeg.
        is_wav = audio_bytes[:4] == b"RIFF" and audio_bytes[8:12] == b"WAVE"
        segment = AudioSegment.from_file(
            io.BytesIO(audio_bytes), format="wav" if is_wav else None
        )
        # Normalise to 16 kHz, mono, 16-bit PCM WAV.
        segment = segment.set_frame_rate(16000).set_channels(1).set_sample_width(2)
        wav_io = io.BytesIO()
        segment.export(wav_io, format="wav")
        wav_io.seek(0)
    except Exception as exc:
        return "", f"Audio conversion failed (check that FFmpeg is installed): {exc}"

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language=language)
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

