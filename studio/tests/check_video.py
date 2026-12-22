"""Create and reopen a synthetic image sequence in memory."""
import numpy as np
from moviepy import ColorClip, concatenate_videoclips

a = ColorClip((64, 32), color=(0, 0, 0), duration=0.5)
b = ColorClip((64, 32), color=(255, 180, 64), duration=0.5)
both = concatenate_videoclips([a, b])
if not np.array_equal(both.get_frame(0.75)[0, 0], [255, 180, 64]):
    raise RuntimeError("Frame mismatch")
print("MoviePy", both.duration, "second")
