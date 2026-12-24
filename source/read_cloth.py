#!/usr/bin/env python3
"""Reads the folds of the default wallpaper (silk-dark.jpg) into a small score for the Silk set.

    python3 read_cloth.py path/to/silk-dark.jpg silk_score.json "ImpossibleWallpapers wallpapers/silk-dark.jpg"

The last word says where the picture is from, and is kept in the score with its digest.

Rows run from the top of the cloth (high notes) to the bottom (low notes), columns from left to right (time).
Two layers are kept: the bright ribbon and the indigo one. Needs Pillow; the sound script itself does not.
"""
import hashlib, json, sys
import numpy as np
from PIL import Image
from whole import write

src, out, origin = sys.argv[1:]
im = Image.open(src).convert("RGB")
w, h = im.size
im = im.crop((0, int(h * .44), w, h)).resize((160, 72), Image.LANCZOS)
a = np.asarray(im).astype(float) / 255
r, g, b = a[..., 0], a[..., 1], a[..., 2]
bright = np.clip(g - .22, 0, None)                    # the lit ribbon is the only place green rises
if not bright.max() > 0 or not np.percentile(np.clip(b - .36, 0, None), 99.5) > 0:
    sys.exit(f"{src} shows no lit ribbon or no indigo cloth: nothing is written")
bright /= bright.max()
bg = np.median(a[:6, :, 2])
indigo = np.clip(b - .36, 0, None) * (1 - .75 * bright ** .5)
indigo /= np.percentile(indigo, 99.5)
indigo = np.clip(indigo, 0, 1)
q = lambda m: np.round(np.clip(m, 0, 1) * 99).astype(int).tolist()
write(out, json.dumps({"source": origin, "sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(), "rows": 72, "columns": 160,
           "bright": q(bright), "indigo": q(indigo)}, separators=(",", ":")))
print("bright mean %.3f indigo mean %.3f" % (bright.mean(), indigo.mean()))
