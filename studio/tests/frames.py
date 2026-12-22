"""Check three visual cues in the dedicated silent sample, with FFmpeg."""
import json
from pathlib import Path
import subprocess
import sys

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / ".local/pulse.mp4"
data = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]))
v = next(s for s in data["streams"] if s["codec_type"] == "video")
if (v["width"], v["height"], v["r_frame_rate"], float(v["duration"])) != (1280, 720, "24/1", 3):
    raise RuntimeError("Unexpected format")
# One thin strip intersects the interior of each marker. Use only the red channel.
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path, "-an",
    "-vf", "crop=1280:2:0:320,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"])
stride = 1280 * 2 * 3
if len(raw) != 72 * stride:
    raise RuntimeError("Expected 72 decoded frames")
for x, target in zip((236, 640, 1044), (12, 36, 60)):
    lit = [i for i in range(72) if raw[i*stride + x*3] > 160]
    if lit != list(range(target, 72)):
        raise RuntimeError(f"Unexpected frames at {x}: {lit}")
    print("OK", x, "first lit frame", target)
