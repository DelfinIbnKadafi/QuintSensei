from pathlib import Path
from urllib.parse import urlsplit
import json
import os
import threading

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
AI_CONFIG_PATH = BASE_DIR / "ai" / "config.json"
TTS_OUTPUT_DIR = (BASE_DIR / "tts" / "output").resolve()
RVC_OUTPUT_DIR = (BASE_DIR / "rvc" / "output").resolve()

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

ALLOWED_CHARACTERS = {"miku"}
MAX_PROMPT_LENGTH = 4000
REQUEST_TIMEOUT = (10, 300)

_rvc_lock = threading.Lock()
_loaded_rvc_target = None


class ServiceError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def normalize_endpoint(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ServiceError(label + " endpoint is required.", 400)

    endpoint = value.strip().rstrip("/")
    try:
        parts = urlsplit(endpoint)
        valid_port = parts.port is None or 1 <= parts.port <= 65535
    except ValueError:
        valid_port = False
        parts = None

    if (
        parts is None
        or parts.scheme not in {"http", "https"}
        or not parts.netloc
        or not valid_port
        or parts.username
        or parts.password
        or parts.query
        or parts.fragment
    ):
        raise ServiceError(label + " endpoint must be a valid HTTP or HTTPS base URL.", 400)

    return endpoint


def validate_api_key(value, label):
    if not isinstance(value, str) or len(value) < 16 or not value.isascii():
        raise ServiceError(label + " API key must contain at least 16 ASCII characters.", 400)
    return value


def post_service_json(endpoint, route, payload, label):
    try:
        response = requests.post(
            endpoint + "/" + route.lstrip("/"),
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise ServiceError(
            label + " backend could not be reached. Check its endpoint and make sure it is running."
        ) from exc

    try:
        result = response.json()
    except ValueError as exc:
        raise ServiceError(label + " backend returned an invalid response.") from exc

    if (
        response.status_code != 200
        or not isinstance(result, dict)
        or result.get("code") != 200
    ):
        if response.status_code == 401 or (
            isinstance(result, dict) and result.get("code") == 401
        ):
            message = label + " API key was rejected. Check the key in Settings."
        else:
            message = label + " backend returned an error (HTTP " + str(response.status_code) + ")."
        raise ServiceError(message)

    return result


def resolve_output_file(value, output_dir, label):
    if not isinstance(value, str) or not value.strip():
        raise ServiceError(label + " backend did not return an output file.")

    try:
        path = Path(value)
        if not path.is_absolute():
            path = BACKEND_DIR / path
        path = path.resolve()
    except (OSError, RuntimeError, ValueError) as exc:
        raise ServiceError(label + " backend returned an invalid output path.") from exc

    if (
        not path.is_relative_to(output_dir)
        or path.suffix.lower() != ".wav"
        or not path.is_file()
    ):
        raise ServiceError(
            label + " output file was not found in this project's output directory. "
            "Make sure the connector, TTS, and RVC services share the project files."
        )

    return path


def generate_ai_response(character, prompt):
    api_key = os.getenv("GROQ_API")
    if not api_key:
        raise ServiceError("GROQ_API is missing from the project-root .env file.", 500)

    try:
        with AI_CONFIG_PATH.open("r", encoding="utf-8") as config_file:
            config = json.load(config_file)

        instruction = config["personal"][character]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ServiceError("The AI character configuration could not be loaded.", 500) from exc

    try:
        from groq import Groq

        client = Groq(api_key=api_key, timeout=120.0)
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": instruction},
                {"role": "user", "content": prompt},
            ],
            model="openai/gpt-oss-120b",
        )
        answer = response.choices[0].message.content
    except Exception as exc:
        app.logger.exception("AI response generation failed")
        raise ServiceError("AI request failed. Check GROQ_API and your network connection.", 502) from exc

    if not isinstance(answer, str) or not answer.strip():
        raise ServiceError("The AI returned an empty response.")

    return answer.strip()


def convert_with_rvc(endpoint, api_key, character, tts_file):
    global _loaded_rvc_target

    target = (endpoint, character)
    input_file = os.path.relpath(tts_file, BACKEND_DIR)
    auth = {"rvc_key": api_key}

    with _rvc_lock:
        if _loaded_rvc_target != target:
            post_service_json(
                endpoint,
                "/loadmodelrvc",
                {**auth, "model": character},
                "RVC",
            )
            _loaded_rvc_target = target

        try:
            result = post_service_json(
                endpoint,
                "/creatervc",
                {**auth, "input_file": input_file},
                "RVC",
            )
        except ServiceError:
            _loaded_rvc_target = None
            raise

    return result


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required."}), 400

    prompt = data.get("text")
    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify({"error": "Enter a question before sending."}), 400
    prompt = prompt.strip()
    if len(prompt) > MAX_PROMPT_LENGTH:
        return jsonify({"error": "The question is too long. Keep it under 4,000 characters."}), 400

    character = data.get("character", "miku")
    if not isinstance(character, str) or character not in ALLOWED_CHARACTERS:
        return jsonify({"error": "That character is not available yet."}), 400

    try:
        tts_endpoint = normalize_endpoint(data.get("tts_endpoint"), "TTS")
        rvc_endpoint = normalize_endpoint(data.get("rvc_endpoint"), "RVC")
        tts_key = validate_api_key(data.get("tts_api_key"), "TTS")
        rvc_key = validate_api_key(data.get("rvc_api_key"), "RVC")

        answer = generate_ai_response(character, prompt)

        tts_result = post_service_json(
            tts_endpoint,
            "/createtts",
            {"tts_key": tts_key, "text": answer, "speed": 1.0},
            "TTS",
        )
        tts_file = resolve_output_file(
            tts_result.get("output"),
            TTS_OUTPUT_DIR,
            "TTS",
        )

        rvc_result = convert_with_rvc(
            rvc_endpoint,
            rvc_key,
            character,
            tts_file,
        )
        rvc_file = resolve_output_file(
            rvc_result.get("output"),
            RVC_OUTPUT_DIR,
            "RVC",
        )

        return jsonify({
            "text": answer,
            "character": character,
            "audio_url": "/api/audio/" + rvc_file.name,
        })

    except ServiceError as exc:
        return jsonify({"error": str(exc)}), exc.status


@app.get("/api/audio/<filename>")
def get_audio(filename):
    if filename != Path(filename).name or not filename.lower().endswith(".wav"):
        return jsonify({"error": "Invalid audio file."}), 404

    audio_path = (RVC_OUTPUT_DIR / filename).resolve()
    if not audio_path.is_relative_to(RVC_OUTPUT_DIR) or not audio_path.is_file():
        return jsonify({"error": "Audio file not found."}), 404

    response = send_from_directory(
        RVC_OUTPUT_DIR,
        filename,
        mimetype="audio/wav",
        as_attachment=False,
        conditional=True,
    )
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    port = int(os.getenv("QUINTSENSEI_PORT", "7770"))
    print("QuintSensei frontend and connector: http://127.0.0.1:" + str(port))
    print("Keep the TTS and RVC services running in their own Python environments.")
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
