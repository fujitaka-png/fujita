"""CPU shape check with random weights. Does not fetch a separation model."""
import torch
from demucs.pretrained import demucs_unittest

torch.manual_seed(5)
model = demucs_unittest().eval()
with torch.inference_mode():
    out = model(torch.randn(1, 2, 44100))
if list(out.shape) != [1, 4, 2, 44100] or not torch.isfinite(out).all().item():
    raise RuntimeError("Unexpected output")
print("CPU", tuple(out.shape), "untrained network")
