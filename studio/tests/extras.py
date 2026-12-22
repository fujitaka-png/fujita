"""Read the extra checkouts locally. No server, no API key, no model download."""
import hashlib
import json
from pathlib import Path
import subprocess

base = Path(__file__).resolve().parents[1] / ".local/refs"
sample = base / "sfx"
sounds = json.loads((sample / "sounds.json").read_text(encoding="utf-8"))["sounds"]
if len(sounds) != 320 or len({item["id"] for item in sounds}) != 320:
    raise RuntimeError("SFX count mismatch")
for item in sounds:
    path = (sample / item["file"]).resolve()
    if not path.is_relative_to(sample.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise RuntimeError(f"Invalid sound {item['id']}")
print("SFX Kit", len(sounds), "files match the supplied hashes")
ref = base / "design/skills/superdesign"
for name in ("SKILL.md", "references/WEBSITE.md", "references/COMPONENTS.md"):
    if not (ref / name).read_text(encoding="utf-8").strip():
        raise RuntimeError("Missing design reference")
print("Superdesign Skill reference files found")
subprocess.run(["node", "--input-type=module", "-e", """
import {getBezierPoint} from './src/animation/bezier.ts';
for (const [progress, expected] of [[0,0], [0.25,0.15625], [0.5,0.5], [1,1]]) {
  const y = getBezierPoint({progress,p0:0,p1:0,p2:1,p3:1});
  if (Math.abs(y-expected) > 1e-7) throw new Error('Unexpected value');
}
console.log('OpenCut Classic: 4 expected points');
"""], cwd=base / "classic/apps/web", check=True)
