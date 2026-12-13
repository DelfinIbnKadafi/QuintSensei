from flask import Flask, jsonify, request
from dotenv import *
import os
from kokoro_tts import KokoroTTS
import random

app = Flask(__name__)

load_dotenv()

tts_key = os.getenv(("TTS_KEY"))
tts = KokoroTTS()

tts.load()

@app.route('/createtts', methods=['POST'])
def CreateTTS():
	data = request.get_json(silent=True) # {"tts_key": x, "text": text}

	if data and "tts_key" in data:
		if data["tts_key"] != tts_key:
			return jsonify({"code": 401})
		if "text" not in data:
			return jsonify({"code": 400})
		file_code = random.randint(100, 999)
		file_name = f"output/{file_code}.wav"
		tts.generate(text=data["text"], output_path=file_name, voice="af_heart", speed=1.0)
		return jsonify({"code": 200, "output": file_name})
	else:
		return jsonify({"code": 400})

	return jsonify({"code": 400})

if __name__ == "__main__":
	app.run(host="0.0.0.0", port=7637, debug=True)

tts.unload()