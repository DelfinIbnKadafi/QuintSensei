from groq import *
from dotenv import *
import os
from pathlib import Path
import json

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

api_key = os.getenv("GROQ_API")

client = Groq(api_key=api_key)

def ask(char, text):
    with open("../ai/config.json", "r") as f:
        data = json.load(f)

    intruction = "You are teacher"

    if(char == "miku"):
        intruction = data["personal"]["miku"]

    if(char == "ichika"):
        intruction = data["personal"]["ichika"]

    if(char == "nino"):
        intruction = data["personal"]["nino"]

    if(char == "yotsuba"):
        intruction = data["personal"]["yotsuba"]

    if(char == "itsuki"):
        intruction = data["personal"]["itsuki"]

    response = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": intruction
            },
            {
                "role": "user",
                "content": text,
            }
        ],
        model="openai/gpt-oss-120b",
    )

    return response.choices[0].message.content