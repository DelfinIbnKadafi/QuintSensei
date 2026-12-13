import gc
from pathlib import Path

import numpy as np
import soundfile as sf

from base import BaseTTS

class KokoroTTS(BaseTTS):

    SAMPLE_RATE = 24000

    def __init__(self):
        self.pipeline = None

    def load(self) -> None:
        if self.pipeline is not None:
            return

        from kokoro import KPipeline

        self.pipeline = KPipeline(lang_code="a")

    def unload(self) -> None:
        if self.pipeline is None:
            return

        del self.pipeline
        self.pipeline = None

        gc.collect()

    def generate(
        self,
        text: str,
        output_path: str | Path,
        voice: str = "af_heart",
        speed: float = 1.0
    ) -> dict:

        if self.pipeline is None:
            raise RuntimeError("TTS engine is not loaded")

        if not text.strip():
            raise ValueError("Text cannot be empty")

        if not 0.5 <= speed <= 2.0:
            raise ValueError("Speed must be between 0.5 and 2.0")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio_chunks = []

        generator = self.pipeline(
            text,
            voice=voice,
            speed=speed
        )

        for _, _, audio in generator:
            audio_chunks.append(np.asarray(audio))

        if not audio_chunks:
            raise RuntimeError("Kokoro generated no audio")

        audio = np.concatenate(audio_chunks)

        sf.write(
            output_path,
            audio,
            self.SAMPLE_RATE,
            subtype="PCM_16"
        )

        return {
            "path": str(output_path),
            "sample_rate": self.SAMPLE_RATE,
            "duration": len(audio) / self.SAMPLE_RATE,
            "voice": voice
        }
