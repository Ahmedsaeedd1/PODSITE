"""
Kokoro TTS service for speech synthesis.
Takes text and voice, returns numpy audio array at configured sample rate.
"""

import os
import numpy as np
import soundfile as sf
from pathlib import Path

from backend.config import settings


# Global pipeline instance (load once, reuse across calls)
_pipeline = None


def _get_pipeline():
    """Get or create the Kokoro TTS pipeline singleton."""
    global _pipeline
    if _pipeline is None:
        from kokoro import KPipeline
        _pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    return _pipeline


def get_voice_for_speaker(speaker: int) -> str:
    """
    Get the Kokoro voice name for a given speaker number.

    Args:
        speaker: 1 or 2

    Returns:
        Voice string (e.g., 'af_heart' or 'am_liam')
    """
    if speaker == 1:
        return settings.kokoro_voice_speaker1
    elif speaker == 2:
        return settings.kokoro_voice_speaker2
    else:
        raise ValueError(f"Invalid speaker number: {speaker}. Must be 1 or 2.")


def synthesize(text: str, voice: str) -> np.ndarray:
    """
    Synthesize speech from text using Kokoro TTS.

    Args:
        text: The text to speak.
        voice: Kokoro voice name (e.g., 'af_heart', 'am_liam').

    Returns:
        numpy array of audio samples at KOKORO_SAMPLE_RATE.
    """
    pipeline = _get_pipeline()
    sample_rate = settings.kokoro_sample_rate

    all_audio = []
    for result in pipeline(text, voice=voice, speed=1.0):
        # Result has .audio attribute (numpy array) and .text attribute
        audio = result.audio
        if audio is not None:
            all_audio.append(audio)

    if not all_audio:
        raise RuntimeError(f"TTS produced no audio for text: '{text[:50]}...'")

    # Concatenate all audio segments
    return np.concatenate(all_audio)


def synthesize_to_file(text: str, voice: str, output_path: Path) -> int:
    """
    Synthesize speech and save to a WAV file.

    Args:
        text: The text to speak.
        voice: Kokoro voice name.
        output_path: Path to save the WAV file.

    Returns:
        Number of audio samples written.
    """
    audio = synthesize(text, voice)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_path), audio, settings.kokoro_sample_rate)
    return len(audio)