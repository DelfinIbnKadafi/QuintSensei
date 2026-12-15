import os
from pathlib import Path
import json
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")


def post_json(url, data):
    try:
        response = requests.post(url, json=data, timeout=300)
    except requests.RequestException as exc:
        print(f"RVC request failed: {exc}")
        return None

    try:
        result = response.json()
    except ValueError:
        print(f"RVC backend returned invalid JSON (HTTP {response.status_code}).")
        return None

    if response.status_code != 200 or not isinstance(result, dict) or result.get("code") != 200:
        code = result.get("code") if isinstance(result, dict) else None
        print(f"RVC request failed (code {code or response.status_code}).")
        return None
    output = result.get("output")
    if output is not None and (not isinstance(output, str) or not output):
        print("RVC backend response included an invalid output path.")
        return None
    return result


def main():
    rvc_key = os.getenv("RVC_KEY")
    if not rvc_key:
        print("RVC_KEY is not set in the project-root .env file.")
        return 1

    with open("../backend/config.json", "r") as j:
        ahhh = json.load(j)

    host = f"http://{ahhh['rvc']['host']}:{ahhh['rvc']['port']}"
    if not host:
        print("An RVC backend URL is required.")
        return 1

    model = input("RVC model [default miku]: ").strip() or "miku"
    inpt = input("Input file (e.g ../tts/output/test.wav): ")
    auth_data = {"rvc_key": rvc_key}
    loaded = post_json(
        f"{host}/loadmodelrvc",
        {**auth_data, "model": model}
    )
    if loaded is None:
        return 1

    result = post_json(
        f"{host}/creatervc",
        {**auth_data, "input_file": inpt}
    )
    if result is None:
        return 1

    output = result.get("output")
    if not isinstance(output, str) or not output:
        print("RVC backend response did not include an output path.")
        return 1

    print("Output :", output)
    print("Test POST completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

