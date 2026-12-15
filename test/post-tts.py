import requests
from dotenv import load_dotenv
import os
from pathlib import Path
import json

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

def main():
    tts_key = os.getenv("TTS_KEY")
    if not tts_key:
        print("TTS_KEY is not set in the project-root .env file.")
        return 1

    text = input("Input text to synthesize: ")
    try:
        speed = float(input("Input speech speed: "))
    except ValueError:
        print("Speech speed must be a number.")
        return 1

    data = {
        "tts_key": tts_key,
        "text": text,
        "speed": speed
    }

    with open("../backend/config.json", "r") as j:
        ahhh = json.load(j)

    host = f"http://{ahhh['tts']['host']}:{ahhh['tts']['port']}"
    if not host:
        print("A TTS backend URL is required.")
        return 1

    try:
        response = requests.post(f"{host}/createtts", json=data, timeout=300)
    except requests.RequestException as exc:
        print(f"TTS request failed: {exc}")
        return 1

    try:
        result = response.json()
    except ValueError:
        print(f"TTS backend returned invalid JSON (HTTP {response.status_code}).")
        return 1

    if response.status_code != 200 or not isinstance(result, dict) or result.get("code") != 200:
        code = result.get("code") if isinstance(result, dict) else None
        print(f"TTS request failed (code {code or response.status_code}).")
        return 1

    output = result.get("output")
    if not isinstance(output, str) or not output:
        print("TTS backend response did not include an output path.")
        return 1

    print("Output :", output)
    print("Test POST completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
