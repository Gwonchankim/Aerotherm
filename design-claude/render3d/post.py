"""Composite a transparent render over the page background and add a soft glow around hot areas.

post.py <src> <dst> [--halo]   --halo keeps the glow off the hot pixels themselves (a halo around them), for small
hot objects such as the Knudsen panel's molecules, which the glow would otherwise wash out to pale coral."""
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
HALO = '--halo' in sys.argv[3:]
BG = np.array([246, 249, 251], dtype=np.float32) / 255
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
rgb, a = im[..., :3], im[..., 3:4]
# feather the alpha toward the frame edges so a floor shadow never meets the edge of the image
hh, ww = a.shape[:2]
yy, xx = np.mgrid[0:hh, 0:ww]
d = np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)).astype(np.float32)
edge = np.clip(d / (0.07 * min(ww, hh)), 0, 1)
a = a * (edge * edge * (3 - 2 * edge))[..., None]
comp = rgb * a + BG * (1 - a)
# glow: warm, bright pixels only
r, g, b = comp[..., 0], comp[..., 1], comp[..., 2]
warm = np.clip((r - 0.62) / 0.3, 0, 1) * np.clip((r - b * 1.9) / 0.25, 0, 1) * a[..., 0]
src_glow = comp * warm[..., None]
h, w = warm.shape
glow = np.zeros_like(comp)
for radius, gain in ((w / 220, 0.55), (w / 70, 0.40), (w / 26, 0.26)):
    g8 = Image.fromarray((np.clip(src_glow, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    glow += np.asarray(g8).astype(np.float32) / 255 * gain
if HALO: glow *= (1 - np.clip(warm * 1.5, 0, 1))[..., None]
out = 1 - (1 - comp) * (1 - np.clip(glow, 0, 1))       # screen blend
Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst)
print('saved', dst, 'glow pixels', int((warm > 0.2).sum()))
