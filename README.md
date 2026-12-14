# QuintSensei

A cozy, interactive learning nook featuring characters from *The Quintessential Quintuplets*.

## How It Works

Ask a question, settle in, and choose a Nakano sister to listen to. QuintSensei sends your question through the AI router to the backend, where Kokoro TTS (`af_heart`) creates a warm voice response. RVC (Retrieval-based Voice Conversion) then gives the audio a Nakano-style voice, and the frontend plays the result with an animation.

## Installation

### 1. Set Up Python

Make sure Python 3.12 is installed. You can download it from [Python 3.12.10](https://www.python.org/downloads/release/python-31210/).

Create and activate a virtual environment:

```bash
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

### 2. Set Up Text to Speech

Open the `tts/` folder:

```bash
cd tts
```

#### Create config

Copy the `config.json.example` to `config.json`.

```bash
mv config.json.example config.json
```

#### Create an API key

Generate a TTS API key:

```bash
python key.py
```

Save the key that appears in the terminal. It is not shown again by this script.

#### Run a voice test

Open the `./test` folder first, if you're in the tts folder, open the parents folder first.

```bash
cd ..
```

Then open test folder.

```bash
cd test
```

Run the test script to check that Kokoro TTS is working:

```bash
python test-tts.py
```

The first run may take a little longer while Kokoro downloads the files it needs. Test audio is saved in `tts/output`. This initial recording uses the Kokoro voice and is not yet converted to a Nakano voice.

### 3. Set up yout RVC

First, create new terminal (You can still save you 3.12 virtual environment in another terminal).
Then open `rvc` folder, and make sure you installer python 3.10.0 for this venv [Python 3.10.0](https://www.python.org/downloads/release/python-3100/).

Then, create new venv.

```bash
py -3.10 -m venv venv
venv\Scripts\activate
```

Then install the denpendencies (This version use CPU only for RVC).

```bash
python -m pip install "https://github.com/daswer123/fairseq-windows-prebuild/releases/download/0.12.2/fairseq-0.12.2-cp310-cp310-win_amd64.whl"
pip install rvc-python
```

## License

This project is licensed under the [MIT License](LICENSE).
