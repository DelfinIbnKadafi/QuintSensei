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
        text="Hello, Delfin. I love you. "
             "Will you date with me? Please, if you reject it, i will kiss you.",
        output_path="../tts/output/test.wav",
        speed=0.5
    )

    print("[TTS] Generation completed!")
    print(result)

finally:
    tts.unload()
    print("[TTS] Unloaded.")