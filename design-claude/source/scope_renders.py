"""Prepare the five "positions" stills for the site.

Reads  <dir>/{cell,module,pack,rack,container}.png          stills of design-claude/render3d/scene_scope.py, already
                                                             composited on the page colour by render3d/post.py
Writes site/assets/img/scope-<name>-3d-{360,720,1440}.webp  the pictures of the five positions: the first card of
                                                             Applications and the strip on the home page

Usage: python design-claude/source/scope_renders.py <dir>   (from the repo root)
Needs only Pillow.
"""
import os
import sys

from PIL import Image

OUT = 'site/assets/img'
NAMES = ('cell', 'module', 'pack', 'rack', 'container')
WIDTHS = (360, 720, 1440)
PAGE_BG = (246, 249, 251)     # #F6F9FB, --color-bg: the stills must end in it at every edge

if __name__ == '__main__':
    src = sys.argv[1]
    for name in NAMES:
        im = Image.open(os.path.join(src, name + '.png')).convert('RGB')
        if im.width * 3 != im.height * 4:
            raise SystemExit(f'{name}: {im.width} x {im.height} is not 4:3')
        corners = [im.getpixel(xy) for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1))]
        if any(abs(c[i] - PAGE_BG[i]) > 1 for c in corners for i in range(3)):
            raise SystemExit(f'{name}: the corners are {corners}, not the page colour; run post.py first')
        for w in WIDTHS:
            path = os.path.join(OUT, f'scope-{name}-3d-{w}.webp')
            im.resize((w, w * 3 // 4), Image.LANCZOS).save(path, quality=86, method=6)
            print(path, f'{os.path.getsize(path) // 1024} KB')
