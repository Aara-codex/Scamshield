
from faster_whisper import WhisperModel
from pathlib import Path
import tempfile
import os

# Load the speech recognition model
model = WhisperModel("base", device="cpu", compute_type="int8")


def transcribe_audio(audio_file):
    suffix = Path(audio_file.filename or "audio.wav").suffix.lower()

    if suffix not in [".mp3", ".wav", ".webm"]:
        raise ValueError("Unsupported audio format. Use MP3, WAV or WebM.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:
            temp_path = temp_file.name

            while True:
                chunk = audio_file.file.read(1024 * 1024)
                if not chunk:
                    break

                temp_file.write(chunk)

        segments, info = model.transcribe(temp_path)

        transcript = " ".join(
            segment.text.strip() for segment in segments
        ).strip()

        if not transcript:
            raise ValueError("No speech detected in the audio.")

        return {
            "transcript": transcript,
            "language": info.language,
            "status": "success"
        }

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
