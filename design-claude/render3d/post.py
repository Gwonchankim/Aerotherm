"""Composite a transparent render over a flat background and add a soft glow around hot areas.

post.py <src> <dst> [--halo] [--bg RRGGBB]
  --halo  keeps the glow off the hot pixels themselves (a halo around them), for small hot objects such as the
          Knudsen panel's molecules, which the glow would otherwise wash out to pale coral
  --bg    background colour; the default F6F9FB is the page colour, 102A43 is the navy of the dark hero
<src> and <dst> may be folders: every f*.png in <src> is written to <dst> under the same name (existing files are kept).
Needs only Pillow."""
import os, sys
from PIL import Image, ImageChops, ImageFilter

args = sys.argv[1:]
HALO = '--halo' in args
bg_hex = args[args.index('--bg') + 1].lstrip('#') if '--bg' in args else 'F6F9FB'
BG = tuple(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))
src, dst = [a for a in args if not a.startswith('--') and a.lstrip('#') != bg_hex][:2]

clip = lambda v: max(0.0, min(1.0, v))
lut = lambda f: [int(clip(f(v / 255)) * 255 + 0.5) for v in range(256)]


def edge_mask(w, h):
    """1 inside, falling to 0 at the frame edges (smoothstep over 7% of the short side)."""
    m = 0.07 * min(w, h)
    step = lambda d: (lambda u: u * u * (3 - 2 * u))(clip(d / m))
    row = Image.new('L', (w, 1)); row.putdata([int(step(min(x, w - 1 - x)) * 255 + 0.5) for x in range(w)])
    col = Image.new('L', (1, h)); col.putdata([int(step(min(y, h - 1 - y)) * 255 + 0.5) for y in range(h)])
    return ImageChops.darker(row.resize((w, h)), col.resize((w, h)))


def post(src, dst):
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    # feather the alpha toward the frame edges so a floor shadow never meets the edge of the image
    a = ImageChops.multiply(im.getchannel('A'), edge_mask(w, h))
    im.putalpha(a)
    comp = Image.alpha_composite(Image.new('RGBA', im.size, BG + (255,)), im).convert('RGB')
    # glow: warm, bright pixels only
    r, _, b = comp.split()
    bright = r.point(lut(lambda v: (v - 0.62) / 0.3))
    orange = ImageChops.subtract(r, b.point(lut(lambda v: v * 1.9))).point(lut(lambda v: v / 0.25))
    warm = ImageChops.multiply(ImageChops.multiply(bright, orange), a)
    src_glow = ImageChops.multiply(comp, Image.merge('RGB', (warm, warm, warm)))
    glow = Image.new('RGB', im.size)
    for radius, gain in ((w / 220, 0.55), (w / 70, 0.40), (w / 26, 0.26)):
        glow = ImageChops.add(glow, src_glow.filter(ImageFilter.GaussianBlur(radius)).point(lut(lambda v: v * gain) * 3))
    if HALO:
        keep = warm.point(lut(lambda v: 1 - v * 1.5))
        glow = ImageChops.multiply(glow, Image.merge('RGB', (keep, keep, keep)))
    ImageChops.screen(comp, glow).save(dst)
    return sum(warm.histogram()[52:])


if os.path.isdir(src):
    os.makedirs(dst, exist_ok=True)
    names = sorted(n for n in os.listdir(src) if n.startswith('f') and n.endswith('.png'))
    done = 0
    for n in names:
        if not os.path.exists(os.path.join(dst, n)):
            post(os.path.join(src, n), os.path.join(dst, n)); done += 1
    print('composited', done, 'of', len(names), 'frames on #' + bg_hex, '->', dst)
else:
    print('saved', dst, 'glow pixels', post(src, dst))
