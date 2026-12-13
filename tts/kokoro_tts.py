import gc
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from abc import ABC, abstractmethod

class BaseTTS(ABC):
    @abstractmethod
    def load(self) -> None:
        pass

    @abstractmethod
    def unload(self) -> None:
        pass

    @abstractmethod
    def generate(
        self,
        text: str,
        output_path: str | Path,
        voice: str | None = None,
        speed: float = 1.0
    ) -> dict:
        pass

class KokoroTTS(BaseTTS):
    SAMPLE_RATE = 24000

    def __init__(self, voice_config_path: str | Path = "../tts/config.json"):
        self.pipeline = None
        self.voice_config_path = Path(voice_config_path)
        self.default_voice = None

    def load(self) -> None:
        if self.pipeline is not None:
            return

        with self.voice_config_path.open("r", encoding="utf-8") as config_file:
            config = json.load(config_file)

        self.default_voice = config.get("voice_model")
        if not isinstance(self.default_voice, str) or not self.default_voice.strip():
            raise ValueError(
                f"The JSON config {self.voice_config_path} must contain a non-empty 'voice' value"
            )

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
        voice: str | None = None,
        speed: float = 1.0
    ) -> dict:

        if self.pipeline is None:
            raise RuntimeError("TTS engine is not loaded")

        if not text.strip():
            raise ValueError("Text cannot be empty")

        voice = voice or self.default_voice
        if not voice:
            raise RuntimeError("No voice configured; set 'voice' in the JSON config")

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
