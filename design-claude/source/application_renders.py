"""Prepare the application renders for the site.

Reads  design/assets/application-*-render.{png,webp}  (image-model output; the prompts are in
       prompts/aerotherm-application-renders.md)
Writes site/assets/img/application-*-render-{640,1280}.webp   the pictures on Applications and Product
       site/assets/img/scope-*-480.webp                       the five small pictures of the home page's strip

One adjustment, invisible on the subject itself: each render's studio background is mapped to the page background
(#F6F9FB) with a per-channel gain, so the picture sits in its frame without a tinted rectangle. The EV render has a
flat background (#F2F7FA, gain at most 1.7%). The later renders have a soft gradient, so their gain comes from the
median colour of a 16 px border and is capped at 7%. The pouch close-up fills its frame and is left as it is.

Usage: python design-claude/source/application_renders.py [scene ...]   (from the repo root; no names means all)
Needs only Pillow.
"""
import os
import sys

from PIL import Image

SRC = 'design/assets'
OUT = 'site/assets/img'
PAGE_BG = (246, 249, 251)     # #F6F9FB, --color-bg
MAX_GAIN = 1.07
WIDTHS = (640, 1280)

# scene: (source file, background). background: an RGB colour measured by hand, 'border' to measure it, None to skip.
SCENES = {
    'ev':            ('application-ev-render.png', (242, 247, 250)),
    'pack-levels':   ('application-pack-levels-render.webp', 'border'),
    'pack-modules':  ('application-pack-modules-render.webp', 'border'),
    'pouch':         ('application-pouch-render.webp', 'border'),
    'pouch-module':  ('application-pouch-module-render.webp', 'border'),
    'pouch-detail':  ('application-pouch-detail-render.webp', None),
    'ess-rack':      ('application-ess-rack-render.webp', 'border'),
    'ess-container': ('application-ess-container-render.webp', 'border'),
    'ess-site':      ('application-ess-site-render.webp', 'border'),
}

# small picture: (scene, centre x, centre y, width), all as fractions of the render; cut to 20:11 like the line figures
THUMB = (480, 264)
THUMBS = {
    'scope-cell':      ('pouch-detail', 0.46, 0.50, 0.92),
    'scope-module':    ('pouch-module', 0.50, 0.50, 1.00),
    'scope-pack':      ('pack-modules', 0.50, 0.50, 1.00),
    'scope-rack':      ('ess-rack', 0.53, 0.60, 0.50),
    'scope-container': ('ess-container', 0.50, 0.50, 1.00),
}


def border_colour(im, band=16):
    """Median colour of a band along the four edges."""
    w, h = im.size
    px = []
    for box in ((0, 0, w, band), (0, h - band, w, h), (0, band, band, h - band), (w - band, band, w, h - band)):
        raw = im.crop(box).convert('RGB').tobytes()
        px.extend(zip(raw[0::3], raw[1::3], raw[2::3]))
    return tuple(sorted(p[c] for p in px)[len(px) // 2] for c in range(3))


def prepare(scene):
    name, bg = SCENES[scene]
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    if bg is None:
        return im
    if bg == 'border':
        bg = border_colour(im)
    gains = [min(MAX_GAIN, PAGE_BG[c] / bg[c]) for c in range(3)]
    return Image.merge('RGB', [ch.point([min(255, int(v * g + 0.5)) for v in range(256)])
                               for ch, g in zip(im.split(), gains)])


def save(im, path):
    im.save(path, quality=86, method=6)
    print(path, f'{os.path.getsize(path) // 1024} KB')


if __name__ == '__main__':
    wanted = sys.argv[1:] or list(SCENES)
    for scene in wanted:
        im = prepare(scene)
        for w in WIDTHS:
            save(im.resize((w, w * 9 // 16), Image.LANCZOS), os.path.join(OUT, f'application-{scene}-render-{w}.webp'))
        for thumb, (src, cx, cy, wf) in THUMBS.items():
            if src != scene:
                continue
            bw = wf * im.width
            bh = bw * THUMB[1] / THUMB[0]
            x0 = min(max(0, cx * im.width - bw / 2), im.width - bw)
            y0 = min(max(0, cy * im.height - bh / 2), im.height - bh)
            box = tuple(round(v) for v in (x0, y0, x0 + bw, y0 + bh))
            save(im.resize(THUMB, Image.LANCZOS, box=box), os.path.join(OUT, f'{thumb}-{THUMB[0]}.webp'))
