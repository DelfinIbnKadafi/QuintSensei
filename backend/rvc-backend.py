from flask import Flask, jsonify, request
from dotenv import load_dotenv
import hmac
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
TTS_OUTPUT_DIR = (BASE_DIR / "tts" / "output").resolve()
RVC_OUTPUT_DIR = (BASE_DIR / "rvc" / "output").resolve()
load_dotenv(BASE_DIR / ".env")

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

rvc_key = os.getenv("RVC_KEY")
if not rvc_key or len(rvc_key) < 16 or not rvc_key.isascii():
    raise RuntimeError("RVC_KEY must be configured with at least 16 characters")

from rvc.rvc_python import MODEL_PATHS, RVC

rvc = RVC()


def resolve_tts_input(value):
    if not isinstance(value, str) or not value.strip():
        return None

    try:
        input_path = Path(value)
        if not input_path.is_absolute():
            input_path = BACKEND_DIR / input_path
        input_path = input_path.resolve()
    except (OSError, RuntimeError, ValueError):
        return None

    if (
        not input_path.is_relative_to(TTS_OUTPUT_DIR)
        or input_path.suffix.lower() != ".wav"
        or not input_path.is_file()
    ):
        return None
    return input_path


@app.route("/loadmodelrvc", methods=["POST"])
def LoadRVC():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or "rvc_key" not in data:
        return jsonify({"code": 400}), 400
    supplied_key = data["rvc_key"]
    if (
        not isinstance(supplied_key, str)
        or not supplied_key.isascii()
        or not hmac.compare_digest(supplied_key, rvc_key)
    ):
        return jsonify({"code": 401}), 401
    model = data.get("model")
    if not isinstance(model, str) or model not in MODEL_PATHS:
        return jsonify({"code": 400}), 400

    rvc.load(model=model)
    return jsonify({"code": 200}), 200


@app.route("/creatervc", methods=["POST"])
def CreateRVC():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or "rvc_key" not in data:
        return jsonify({"code": 400}), 400
    supplied_key = data["rvc_key"]
    if (
        not isinstance(supplied_key, str)
        or not supplied_key.isascii()
        or not hmac.compare_digest(supplied_key, rvc_key)
    ):
        return jsonify({"code": 401}), 401
    input_path = resolve_tts_input(data.get("input_file"))
    if input_path is None:
        return jsonify({"code": 400}), 400
    output_path = RVC_OUTPUT_DIR / f"{uuid4().hex}.wav"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output = os.path.relpath(output_path, BACKEND_DIR)
    rvc.generate(input_file=str(input_path), output_file=str(output_path))
    return jsonify({"code": 200, "output": output}), 200


if __name__ == "__main__":
    with (Path(__file__).resolve().parent / "config.json").open("r", encoding="utf-8") as f:
        config = json.load(f)["rvc"]
    print(f"Backend RVC run on {config['host']}:{config['port']}")
    app.run(host=config["host"], port=config["port"], debug=False)
