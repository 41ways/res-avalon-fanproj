# art/raw/new 의 제미나이 원본을 화면 꾸밈용 그림으로 만든다.
#  - 오른쪽 아래 제미나이 반짝이 표시를 덮고
#  - 장면은 webp 로, 등불은 남색 바탕을 빼서 투명하게
# 사용: python tools/build_scene.py
import os, sys
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "public/art/raw/new")
KN, COM = os.path.join(ROOT, "public/art/knights"), os.path.join(ROOT, "public/art/common")

def diff(a, b): return sum(abs(x - y) for x, y in zip(a, b))

def clean(im):
    """오른쪽 아래 반짝이 표시를 둘레에서 가져온 조각으로 덮는다"""
    im = im.convert("RGB"); w, h = im.size
    cx, cy, r = w - 120, h - 120, 40
    best = None
    for dx, dy in [(-2.4, 0), (0, -2.4), (-2.4, -2.4), (2.2, 0), (0, 2.2), (-4, 0), (0, -4)]:
        sx, sy = round(cx + dx * r), round(cy + dy * r)
        if sx - r < 0 or sy - r < 0 or sx + r > w or sy + r > h: continue
        p = im.crop((sx - r, sy - r, sx + r, sy + r))
        ring = [im.getpixel((x, y)) for x, y in [(cx - r, cy), (cx + r - 1, cy), (cx, cy - r), (cx, cy + r - 1)]]
        pr = [p.getpixel((x, y)) for x, y in [(0, r), (2 * r - 1, r), (r, 0), (r, 2 * r - 1)]]
        d = sum(abs(a - b) for u, v in zip(ring, pr) for a, b in zip(u, v))
        if best is None or d < best[0]: best = (d, p)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse((r * .1, r * .1, r * 1.9, r * 1.9), fill=255)
    im.paste(best[1], (cx - r, cy - r), m.filter(ImageFilter.GaussianBlur(r * .18)))
    return im

def key_out(im, bg=None, soft=(30, 86)):
    im = im.convert("RGB")
    if bg is None:
        w0, h0 = im.size
        edge = [im.getpixel((x, y)) for x in range(0, w0, 7) for y in (2, h0 - 3)] + [im.getpixel((x, y)) for y in range(0, h0, 7) for x in (2, w0 - 3)]
        bg = tuple(sorted(c[i] for c in edge)[len(edge) // 2] for i in range(3))
    px = im.load(); w, h = im.size
    a = Image.new("L", (w, h)); ap = a.load()
    lo, hi = soft
    for y in range(h):
        for x in range(w):
            d = diff(px[x, y], bg)
            ap[x, y] = 0 if d < lo else 255 if d > hi else int((d - lo) / (hi - lo) * 255)
    out = im.convert("RGBA"); out.putalpha(a.filter(ImageFilter.GaussianBlur(.7)))
    return out

def trim(im, pad=6):
    l, t, r, b = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))

def scene(src, out_dir, name, width=1376, q=78):
    im = clean(Image.open(os.path.join(RAW, src + ".png")))
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    p = os.path.join(out_dir, name + ".webp"); im.save(p, quality=q)
    print(name, im.size, os.path.getsize(p) // 1024, "KB")

scene("av_gate",  COM, "gate")
scene("av_vow",   COM, "vow")
scene("av_road",  COM, "road")
scene("av_parch", COM, "parchment", width=1100, q=72)

im = trim(key_out(clean(Image.open(os.path.join(RAW, "av_lantern.png")))))
im.thumbnail((420, 420), Image.LANCZOS)
p = os.path.join(COM, "lantern.webp"); im.save(p, quality=90)
print("lantern", im.size, os.path.getsize(p) // 1024, "KB")
