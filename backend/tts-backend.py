from flask import Flask, jsonify, request
from dotenv import load_dotenv
import hmac
import json
import math
import os
from pathlib import Path
import secrets
import sys
from uuid import uuid4

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = (BASE_DIR / "tts" / "output").resolve()
load_dotenv(BASE_DIR / ".env")

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

tts_key = os.getenv("TTS_KEY")
if not tts_key or len(tts_key) < 16 or not tts_key.isascii():
    raise RuntimeError("TTS_KEY must be configured with at least 16 characters")

from tts.kokoro_tts import KokoroTTS

tts = KokoroTTS(voice_config_path=BASE_DIR / "tts" / "config.json")
tts.load()


def resolve_output_path(value):
    if not isinstance(value, str) or not value.strip():
        return None

    try:
        output_path = Path(value)
        if not output_path.is_absolute():
            output_path = BACKEND_DIR / output_path
        output_path = output_path.resolve()
    except (OSError, RuntimeError, ValueError):
        return None

    if not output_path.is_relative_to(OUTPUT_DIR) or output_path.suffix.lower() != ".wav":
        return None
    return output_path


@app.route("/createtts", methods=["POST"])
def CreateTTS():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or "tts_key" not in data:
        return jsonify({"code": 400}), 400
    supplied_key = data["tts_key"]
    if (
        not isinstance(supplied_key, str)
        or not supplied_key.isascii()
        or not hmac.compare_digest(supplied_key, tts_key)
    ):
        return jsonify({"code": 401}), 401
    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"code": 400}), 400

    speed_voice = data.get("speed", 1.0)
    if isinstance(speed_voice, bool) or not isinstance(speed_voice, (int, float)):
        return jsonify({"code": 400}), 400
    try:
        speed_voice = float(speed_voice)
    except (OverflowError, ValueError):
        return jsonify({"code": 400}), 400
    if not math.isfinite(speed_voice) or not 0.5 <= speed_voice <= 2.0:
        return jsonify({"code": 400}), 400

    file_code = uuid4().hex
    if "output" not in data:
        while True:
            file_code = secrets.randbelow(900_000_000_000) + 100_000_000_000
            output_path = resolve_output_path(str(OUTPUT_DIR / f"{file_code}.wav"))
            if not output_path.exists():
                break
    else:
        output_path = resolve_output_path(data["output"])
        if output_path is None:
            return jsonify({"code": 400}), 400

    file_name = os.path.relpath(output_path, BACKEND_DIR)
    tts.generate(text=text, output_path=output_path, voice="af_heart", speed=speed_voice)
    return jsonify({"code": 200, "output": file_name, "file_code": file_code}), 200


if __name__ == "__main__":
    with (Path(__file__).resolve().parent / "config.json").open("r", encoding="utf-8") as f:
        config = json.load(f)["tts"]
    print(f"Backend TTS run on {config['host']}:{config['port']}")
    try:
        app.run(host=config["host"], port=config["port"], debug=False)
    finally:
        tts.unload()
