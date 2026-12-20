import base64, glob, hashlib, io, json, os, sys
import numpy as np
from PIL import Image


def enc(a, n=48):
    im = Image.fromarray(a, 'RGBA').quantize(n, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    return b.getvalue()


def crisp(a):
    al = a[..., 3].astype(int)
    al = np.where(al < 60, 0, np.where(al < 150, 128, 255)).astype(np.uint8)
    a[..., 3] = al
    a[al == 0] = 0
    return a


src, dst = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(src, 'meta.json')))
fs = sorted(glob.glob(os.path.join(src, 'f*.png')))
pngs, frames, seen, tot = [], [], {}, 0
for f, m in zip(fs, meta['frames']):
    a = crisp(np.array(Image.open(f).convert('RGBA')))
    al = a[..., 3]
    rec = {k: v for k, v in m.items() if k not in ('x0', 'y0')}
    if not al.any():
        rec['i'] = None
        frames.append(rec)
        continue
    ys, xs = np.nonzero(al)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = a[y0:y1, x0:x1]
    h = hashlib.md5(c.tobytes()).hexdigest()
    if h not in seen:
        b = enc(c)
        seen[h] = len(pngs)
        pngs.append(dict(w=int(x1 - x0), h=int(y1 - y0), png=base64.b64encode(b).decode()))
        tot += len(b)
    rec.update(i=seen[h], x=m['x0'] + x0 / 2, y=m['y0'] + y0 / 2)
    frames.append(rec)
texts = {}
for f in sorted(glob.glob(os.path.join(src, 'text', '*.png'))):
    a = crisp(np.array(Image.open(f).convert('RGBA')))
    ys, xs = np.nonzero(a[..., 3])
    c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    texts[os.path.basename(f)[:-4]] = dict(w=int(c.shape[1]), h=int(c.shape[0]), png=base64.b64encode(enc(c, 16)).decode())
json.dump(dict(images=pngs, frames=frames, texts=texts, log=meta['log'], picks=meta['picks']), open(dst, 'w'), separators=(',', ':'))
print('unique', len(pngs), 'bytes', tot, 'json', os.path.getsize(dst))
