# QuintSensei

A cozy, interactive learning nook featuring characters from *The Quintessential Quintuplets*.

## How it works?

Ask a question and settle in: the AI router sends it to the backend, where Kokoro TTS (`af_heart`) gives the reply a warm voice. RVC (Retrieval-based Voice Conversion) then transforms the audio into a Nakano sisters-style voice. The frontend plays the reply alongside an animation.

## Installation

### Text to Speech

Settle in, brew your favorite drink, and let Kokoro give your teachers a warm, welcoming voice.

#### 1. Create a cozy little workspace

Make sure Python 3.12 is ready for you. [Install it here](https://www.python.org/downloads/release/python-31210).

Snuggle into the `text-to-speech` folder, then create and enter a virtual environment:

```bash
python -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### 2. Gather the essentials

With your cozy workspace ready, gather everything Kokoro needs:

```bash
pip install -r requirements.txt
```

#### 3. Give Kokoro a quick hello

Run a test and let Kokoro settle in. This may download the files it needs the first time:

```bash
python test-tts.py
```
You also hear the test of text to speech in ``text-to-speech/output`` (Is not Nakano voice, just tts).

### License

MIT License.
