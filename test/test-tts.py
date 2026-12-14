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

    inpt_text = input("Text : ")
    inpt_speed = float(input("Speed : "))

    print("[TTS] Generating audio...")

    result = tts.generate(
        text=inpt_text,
        output_path="../tts/output/test.wav",
        speed=inpt_speed
    )

    print("[TTS] Generation completed!")
    print(result)

finally:
    tts.unload()
    print("[TTS] Unloaded.")