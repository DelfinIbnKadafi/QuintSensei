from flask import Flask, jsonify, request
from dotenv import *
import os
import random
from pathlib import Path
import sys

app = Flask(__name__)

load_dotenv()

parent_dir = str(Path(__file__).resolve().parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
from tts.kokoro_tts import KokoroTTS

tts_key = os.getenv(("TTS_KEY"))
tts = KokoroTTS()

tts.load()

@app.route('/createtts', methods=['POST'])
def CreateTTS():
	data = request.get_json(silent=True) # {"tts_key": x, "text": text}

	if data and "tts_key" in data:
		if data["tts_key"] != tts_key:
			return jsonify({"code": 401}), 401
		if "text" not in data:
			return jsonify({"code": 400}), 400
		
		file_name = "none.wav"

		if "output" not in data:
			file_code = random.randint(100, 999)
			file_name = f"../tts/output/{file_code}.wav"
		else:
			file_name = data["output"]

		speed_voice = 1.0

		if "speed" in data:
			speed_voice = data["speed"]

		tts.generate(text=data["text"], output_path=file_name, voice="af_heart", speed=speed_voice)
		return jsonify({"code": 200, "output": file_name}), 200
	else:
		return jsonify({"code": 400}), 400

if __name__ == "__main__":
	app.run(host="0.0.0.0", port=7637, debug=False)

tts.unload()