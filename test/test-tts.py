from pathlib import Path
import sys

project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from tts.kokoro_tts import KokoroTTS

tts = KokoroTTS()

try:
    print("[TTS] Loading Kokoro...")
    tts.load()

    print("[TTS] Generating audio...")

    result = tts.generate(
        text="Hello! Welcome to QuintSensei. "
             "Today, we are going to learn something interesting.",
        output_path="../tts/output/test.wav",
        speed=1.0
    )

    print("[TTS] Generation completed!")
    print(result)

finally:
    tts.unload()
    print("[TTS] Unloaded.")