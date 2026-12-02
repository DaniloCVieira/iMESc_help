"""Writes the frames of the SOM training player (images/som-training/fNN.png) from the frames of
som_training_anim.R, and prints the autoplay durations (ms) for the data-durations attribute of the player.
Usage: python som_training_frames.py <frames dir>. A frame named fNNN_H.png has hold H: steps of the first part
(H > 1) are shown longer; the last frame stays."""
import os, sys, re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
out = os.path.join(HERE, "..", "images", "som-training")
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
files = sorted(f for f in os.listdir(src) if re.match(r"f\d{3}_\d+\.png$", f))
durations, total = [], 0
for k, f in enumerate(files, 1):
    hold = int(f.split("_")[1].split(".")[0])
    im = Image.open(os.path.join(src, f)).convert("RGB")
    p = os.path.join(out, f"f{k:02d}.png")
    im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(p, optimize=True)
    total += os.path.getsize(p)
    durations.append(500 if hold == 1 else hold * 900)
print(len(files), "frames,", round(total / 1024), "KB")
print(",".join(map(str, durations)))
