from kokoro_tts import KokoroTTS

tts = KokoroTTS()

try:
    print("[TTS] Loading Kokoro...")
    tts.load()

    print("[TTS] Generating audio...")

    result = tts.generate(
        text="Hello! Welcome to QuintSensei. "
             "Today, we are going to learn something interesting.",
        output_path="output/test.wav",
        voice="af_heart",
        speed=1.0
    )

    print("[TTS] Generation completed!")
    print(result)

finally:
    tts.unload()
    print("[TTS] Unloaded.")