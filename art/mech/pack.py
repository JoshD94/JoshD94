import base64, glob, hashlib, io, json, os, sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(src, 'meta.json')))
fs = sorted(glob.glob(os.path.join(src, 'f*.png')))
pngs, frames, seen, tot = [], [], {}, 0
for f, m in zip(fs, meta):
    a = np.array(Image.open(f).convert('RGBA'))
    al = a[..., 3].astype(int)
    al = np.where(al < 60, 0, np.where(al < 150, 128, 255)).astype(np.uint8)
    a[..., 3] = al
    a[al == 0] = 0
    if not al.any():
        frames.append(None); continue
    ys, xs = np.nonzero(al)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = a[y0:y1, x0:x1]
    h = hashlib.md5(c.tobytes()).hexdigest()
    if h not in seen:
        im = Image.fromarray(c, 'RGBA').quantize(32, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
        seen[h] = len(pngs); pngs.append(dict(w=int(x1 - x0), h=int(y1 - y0), png=base64.b64encode(b.getvalue()).decode())); tot += len(b.getvalue())
    frames.append(dict(i=seen[h], x=m['x'], b=m['b'], face=m['face'], ox=m['ox'] + x0 / 2, oy=m['oy'] + y0 / 2))
json.dump(dict(images=pngs, frames=frames), open(dst, 'w'), separators=(',', ':'))
print('unique', len(pngs), 'bytes', tot, 'json', os.path.getsize(dst))
