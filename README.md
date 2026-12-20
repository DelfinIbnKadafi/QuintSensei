# QuintSensei

A cozy, interactive learning nook featuring characters from *The Quintessential Quintuplets*.

![Frontend board](images/example_frontend.png)

## How It Works

Ask a question, settle in, and choose a Nakano sister to listen to. QuintSensei sends your question through the AI router to the backend, where Kokoro TTS (\`af_heart\`) creates a warm voice response. RVC (Retrieval-based Voice Conversion) then gives the audio a Nakano-style voice, and the frontend plays the result with an animation.

![Structure Diagram](images/structure.png)

## System Requirements

### Minimum Specifications

| Hardware | Requirement |
| --- | --- |
| RAM | 8 GB |
| CPU | 4 Logical Cores |
| GPU | 4 GB VRAM |
| Storage | 15 GB |
| Architecture | 64-bit |

### Recommended Specifications

| Hardware | Requirement |
| --- | --- |
| RAM | 16 GB |
| CPU | 6–8 Logical Cores |
| GPU | 8 GB VRAM |
| Storage | 25 GB SSD |
| Architecture | 64-bit |

### Notes

- A dedicated GPU is recommended to accelerate AI inference and improve processing performance.
- CPU-based inference is supported when the selected AI backend and its dependencies provide CPU compatibility. However, processing may be significantly slower.
- NVIDIA GPU acceleration requires a compatible GPU, drivers, CUDA-enabled PyTorch build, and supported library versions.
- Minimum and recommended hardware requirements may vary depending on the selected AI models, backend implementations, and inference settings.
- Additional disk space is required for AI models, model indexes, dependencies, temporary processing data, and generated audio files.
- Actual RAM, VRAM, CPU, and storage usage depends on the workload and model configuration.

## Installation

### 1. Set Up Python

Make sure Python 3.12 is installed. You can download it from [Python 3.12.10](https://www.python.org/downloads/release/python-31210/).

Create and activate a virtual environment:

\`\`\`bash
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
\`\`\`

Install the project dependencies:

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 2. Set Up Text to Speech

Open the \`tts/\` folder:

\`\`\`bash
cd tts
\`\`\`

#### Create config

Copy the \`config.json.example\` to \`config.json\`.

\`\`\`bash
mv config.json.example config.json
\`\`\`

#### Create an API key

Generate a TTS API key:

\`\`\`bash
python key.py
\`\`\`

Save the key that appears in the terminal.

#### Run a voice test

Open the \`./test\` folder first, if you're in the tts folder, open the parents folder first.

\`\`\`bash
cd ..
\`\`\`

Then open test folder.

\`\`\`bash
cd test
\`\`\`

Run the test script to check that Kokoro TTS is working:

\`\`\`bash
python test-tts.py
\`\`\`

The first run may take a little longer while Kokoro downloads the files it needs. Test audio is saved in \`tts/output\`. This initial recording uses the Kokoro voice and is not yet converted to a Nakano voice.

### 3. Set up your RVC

First, create new terminal (You can still save you 3.12 virtual environment in another terminal).
Then open \`rvc\` folder, and make sure you installer python 3.10.0 for this venv [Python 3.10.0](https://www.python.org/downloads/release/python-3100/).

Then, create new venv.

\`\`\`bash
python -3.10 -m venv venv
venv\\Scripts\\activate
\`\`\`

Then install the denpendencies.

\`\`\`bash
python -m pip install "https://github.com/daswer123/fairseq-windows-prebuild/releases/download/0.12.2/fairseq-0.12.2-cp310-cp310-win_amd64.whl"
pip install rvc-python
pip install torch==2.1.1+cu118 torchaudio==2.1.1+cu118 --index-url https://download.pytorch.org/whl/cu118
pip install flask dotenv
\`\`\`

#### Create an API key for RVC

Generate a RVC API key:

\`\`\`bash
python key.py
\`\`\`

Save the key that appears in the terminal.

#### Set the RVC model

Open \`/rvc/models\` and read the instruction to install RVC models (e.g Miku, Ichika)

#### Run a RVC test

Still in 3.10.0 venv, open \`test\` folder, and run some test. And make sure you already have Miku models as test.

\`\`\`bash
python test-rvc.py
\`\`\`

The output test will saved in \`/rvc/output/test.wav\`.

### 4. Set up GROQ AI

Go to [Groq API](https://console.groq.com/keys) and create your groq api key, then save the api key.

Open env files \`.env\` in projects root, set the GROQ_API with your api key.

You can test the ai with \`test/test-ai.py\` :

\`\`\`bash
python test-ai.py
\`\`\`

### 5. Run the backends

Set \`TTS_KEY\` and \`RVC_KEY\` in the project-root \`.env\` file; each key must be at least 16 ASCII characters. Configure each service's host and port in \`backend/config.json\`, then start each backend from the \`backend/\` directory in separate terminals:

Python 3.12 Environment

\`\`\`bash
python tts-backend.py
\`\`\`

Python 3.10 Environment

\`\`\`bash
python rvc-backend.py
\`\`\`

With the backends running, use a project environment with the requirements installed and run these commands from the \`test\` folder to test their POST endpoints:

\`\`\`bash
python post-tts.py
python post-rvc.py
\`\`\`

Each script prompts for its backend URL. The RVC POST test loads the \`ichika\` model by default and converts \`tts/output/test.wav\`.

### 6. Launch QuintSensei

Keep the TTS and RVC services running. In a third terminal, activate the project Python 3.12 environment, then run the connector from the project root:

\`\`\`bash
python backend/main.py
\`\`\`

Open [http://127.0.0.1:7770](http://127.0.0.1:7770). In **Settings**, enter the TTS and RVC endpoint URLs and their API keys. The defaults match the ports in \`backend/config.json\`.

The connector uses the AI configuration in \`ai/config.json\` and the \`GROQ_API\` value from the project-root \`.env\`. The browser stores the TTS and RVC settings locally; those keys are not encrypted, so avoid saving them on a shared browser profile.

The current TTS/RVC API passes file paths rather than audio bytes. The connector therefore expects the frontend connector, TTS, and RVC services to use the same project output folders (\`tts/output\` and \`rvc/output\`). Separate machines need a shared filesystem with matching paths.

## License

This project is licensed under the [MIT License](LICENSE).
