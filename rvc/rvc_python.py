from pathlib import Path
import warnings
import torch

add_safe_globals = getattr(torch.serialization, "add_safe_globals", None)

if callable(add_safe_globals):
    from fairseq.data.dictionary import Dictionary
    add_safe_globals([Dictionary])

from rvc_python.infer import RVCInference

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_PATHS = {
    "miku": MODEL_DIR / "miku.pth",
    "ichika": MODEL_DIR / "ichika.pth"
}
INDEX_PATHS = {
    "miku": MODEL_DIR / "miku.index",
    "ichika": MODEL_DIR / "ichika.index"
}
MODEL_VERSION = "v2"
DEVICE = "cuda:0"

class RVC:
    def __init__(self):
        # Do not silently fall back to CPU.
        if torch.version.cuda is None:
            raise RuntimeError(
                "PyTorch was installed without CUDA support. "
                "Install a CUDA-enabled PyTorch build."
            )
        if not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA is unavailable. Check your NVIDIA driver, "
                "PyTorch CUDA build, and GPU compatibility."
            )
        self.device = DEVICE
        self.rvc = RVCInference(device=self.device)
        self.model = None
        print(f"RVC initialized on {torch.cuda.get_device_name(0)}")
    def load(self, model):
        if model not in MODEL_PATHS:
            raise KeyError(f"Unknown RVC model: {model}")
        model_file = MODEL_PATHS[model]
        index_file = INDEX_PATHS.get(model)
        if not model_file.is_file():
            raise FileNotFoundError(
                f"RVC model not found: {model_file}"
            )
        # Index files are optional.
        index_path = ""
        if index_file is not None:
            if index_file.is_file():
                index_path = str(index_file)
            else:
                warnings.warn(
                    f"RVC index not found: {index_file}. "
                    "Loading without index.",
                    RuntimeWarning
                )
        # Keep only one model loaded at a time.
        if self.model is not None:
            self.unload()
        try:
            self.rvc.load_model(
                str(model_file),
                version=MODEL_VERSION,
                index_path=index_path
            )
            self.rvc.set_params(
                f0method="rmvpe",
                f0up_key=0,
                index_rate=0.70,
                protect=0.33,
            )
            self.model = model
        except Exception:
            try:
                self.rvc.unload_model()
            except Exception:
                pass

            self.model = None
            raise
        print(f"RVC model loaded: {model}")
    def unload(self):
        if self.model is None:
            return
        try:
            self.rvc.unload_model()
        finally:
            self.model = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        print("RVC model unloaded.")
    def generate(self, input_file, output_file):
        if self.model is None:
            raise RuntimeError("No RVC model is loaded")
        input_path = Path(input_file)
        output_path = Path(output_file)
        if not input_path.is_file():
            raise FileNotFoundError(
                f"Input audio not found: {input_path}"
            )
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        return self.rvc.infer_file(
            str(input_path),
            str(output_path)
        )