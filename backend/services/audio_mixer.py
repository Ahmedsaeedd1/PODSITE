"""
Audio mixing service using Pydub.
Loads segment WAVs, inserts silence between turns, concatenates, exports final WAV.
"""

from pathlib import Path
from pydub import AudioSegment

from backend.config import settings


def mix_segments(segments_dir: Path, output_path: Path) -> Path:
    """
    Load all segment WAVs in order, insert silence between each,
    concatenate into one AudioSegment, and export the final WAV.

    Args:
        segments_dir: Directory containing segment_*.wav files.
        output_path: Where to save the final mixed WAV.

    Returns:
        Path to the final mixed WAV file.
    """
    pause_ms = settings.audio_pause_between_segments_ms
    sample_rate = settings.kokoro_sample_rate

    # Create silence segment
    silence = AudioSegment.silent(duration=pause_ms)

    combined = AudioSegment.empty()

    # Find all segment files and sort them alphabetically
    # (segment_0000.wav, segment_0001.wav, etc.)
    segment_files = sorted(segments_dir.glob("segment_*.wav"))
    num_segments = len(segment_files)

    for i, segment_path in enumerate(segment_files):
        segment = AudioSegment.from_wav(str(segment_path))

        # Append segment
        combined += segment

        # Append silence after each segment except the last
        if i < num_segments - 1:
            combined += silence

    # Export final WAV
    output_path.parent.mkdir(parents=True, exist_ok=True)
    combined = combined.set_frame_rate(sample_rate)
    combined = combined.set_channels(1)  # Mono output
    combined.export(str(output_path), format="wav")

    return output_path