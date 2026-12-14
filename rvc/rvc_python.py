from pathlib import Path

import torch
from fairseq.data.dictionary import Dictionary
torch.serialization.add_safe_globals([Dictionary])

from rvc_python.infer import RVCInference

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_PATHS = {
    "miku": MODEL_DIR / "miku.pth"
}

class RVC:
    def __init__(self):
        self.rvc = RVCInference()
        self.model = None

    def load(self, model):
        if model not in MODEL_PATHS:
            raise KeyError(f"Unknown RVC model: {model}")

        model_file = MODEL_PATHS[model]
        self.rvc.load_model(str(model_file))
        self.model = model

    def unload(self):
        if hasattr(self.rvc, "unload_model"):
            self.rvc.unload_model()
        self.model = None

    def generate(self, input_file, output_file):
        if self.model is None:
            raise RuntimeError("No RVC model is loaded")

        return self.rvc.infer_file(input_file, output_file)