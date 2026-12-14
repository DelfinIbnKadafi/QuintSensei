from pathlib import Path
import sys

project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from rvc.rvc_python import RVC

rvc = RVC()

rvc.load(model="ichika")
rvc.generate(
    input_file="../tts/output/test.wav",
    output_file="../rvc/output/test.wav"
)