"""Make the "AeroTherm" word mark for dark backgrounds.

Reads  site/assets/img/aerotherm-tm.webp        the supplied word mark: grey "Aero", blue "Therm", grey trademark sign
Writes site/assets/img/aerotherm-tm-light.webp  the same picture with the grey parts in white, for the navy hero and
                                                the pressed button of the comparison's switch

Usage: python design-claude/source/wordmark_light.py   (from the repo root)
Needs only Pillow.
"""
import os

from PIL import Image

SRC = 'site/assets/img/aerotherm-tm.webp'
OUT = 'site/assets/img/aerotherm-tm-light.webp'
GREY = (76, 76, 76)       # "Aero" and the sign in the supplied picture
BLUE = (2, 157, 207)      # "Therm": kept as it is


def recolour(rgb):
    """White for a grey pixel, the pixel itself for a blue one, and the matching mix where the two colours meet."""
    axis = [BLUE[i] - GREY[i] for i in range(3)]
    t = sum((rgb[i] - GREY[i]) * axis[i] for i in range(3)) / sum(v * v for v in axis)   # 0 = grey, 1 = blue
    if t < 0.1:
        return (255, 255, 255)
    if t > 0.9:
        return rgb
    return tuple(min(255, round(rgb[i] + (1 - t) * (255 - GREY[i]))) for i in range(3))


if __name__ == '__main__':
    im = Image.open(SRC).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = recolour((r, g, b)) + (a,)
    im.save(OUT, lossless=True, method=6)
    print(OUT, im.size, f'{os.path.getsize(OUT) // 1024} KB')
