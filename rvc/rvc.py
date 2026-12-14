
import torch
from fairseq.data.dictionary import Dictionary

# Allow Fairseq Dictionary when loading trusted checkpoints.
torch.serialization.add_safe_globals([Dictionary])

from rvc_python.infer import RVCInference

rvc = RVCInference()

rvc.load_model("models/miku.pth")

rvc.infer_file(
    "../tts/output/test.wav",
    "../rvc/output/test.wav"
)
