import requests
from dotenv import *
import os
import os
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

tts_key = os.getenv(("TTS_KEY"))

try:
    data = {
        "tts_key": tts_key,
        "text": "Hello, my best boy, your mom is in here baby, ummm! my boy, will you marry me when you grow up?",
        "output": "../tts/output/test.wav",
        "speed": 0.6
    }

    host = input("Input TTS backend (e.g http://localhost:7777): ")

    result = requests.post(f"{host}/createtts", json=data).json()

    if result["code"] == 401:
        print("Error Code 401")
    elif result["code"] == 400:
        print("Error Code 400")
    elif result["code"] == 200:
        print("Output :", result["output"])
finally:
    print("Test post done")