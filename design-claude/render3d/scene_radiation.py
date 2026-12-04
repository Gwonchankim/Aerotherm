"""Radiation panel, second version: the infrared comparison as a scene in the look of the comparison clips.

  blender -b --factory-startup --python scene_radiation.py -- <shot> <out> <width> <height> <samples> [fps [first last]]
  shots: with | without              one still, written to <out>. A sixth argument gives the moment in seconds;
                                     without it the still is the poster: every wave, grain and landing spot at a
                                     steady strength, like a long exposure
         with-anim | without-anim    transparent frames f0001.png ... in the folder <out> (run post.py, then encode)

A pouch cell in thermal runaway (left), a magnified, translucent slice of the board (middle) and the neighbouring
cell (right): the cells, lights and floor shadow of scene_apps.py and the heat colours of scene.py. Infrared leaves
the hot cell as glowing waves, with thicker, brighter pulses travelling along them.
without  the waves pass the slice and land on the neighbour, which glows where they land.
with     grains in the slice take the waves: a grain flashes amber when a pulse reaches it, and short, weaker
         waves leave it in other directions. One thin wave goes on to the neighbour and leaves a faint spot there,
         so the picture shows a strong reduction, not a total block (as the clips of scene_ir.py did).
A 4 s loop with no fade: every motion repeats a whole number of times in 4 s, so frame 1 follows the last frame.
Sizes, spacing and wavelength are exaggerated; this is a concept image, not measured data.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import scene_apps as A

VAR, ANIM = A.SHOT.replace('-anim', ''), A.SHOT.endswith('-anim')

PT, PW, PH, SEAL, TAB = A.PT, A.PW, A.PH, A.SEAL, A.TAB
GAP = 0.046                 # hot cell to slice, and slice to neighbour
BT = 0.028                  # the slice of board, magnified
XH = -(BT / 2 + GAP + PT / 2)
XN = -XH
X_HOT, X_IN, X_OUT, X_COOL = XH + PT / 2, -BT / 2, BT / 2, XN - PT / 2

TARGET = (0.0, -0.012, 0.040)
AZ, EL, DIST = math.radians(-23), math.radians(26), 0.95      # a three-quarter view from the front left
CAM = dict(cam=(TARGET[0] + DIST * math.sin(AZ) * math.cos(EL), TARGET[1] - DIST * math.cos(AZ) * math.cos(EL), TARGET[2] + DIST * math.sin(EL)),
           target=TARGET, lens=105, exposure=0.1, fstop=11)

IR = (1.0, 0.17, 0.02)
AMBER = (1.0, 0.55, 0.12)
HEAT_STOPS = [(0.0, (0.75, 0.05, 0.012, 1)), (0.3, (0.90, 0.09, 0.015, 1)), (0.55, (1.0, 0.22, 0.03, 1)),
              (0.8, (1.0, 0.42, 0.07, 1)), (1.0, (1.0, 0.62, 0.16, 1))]     # the heat colours of scene.py
LANES = [(-0.072, 0.058), (-0.036, 0.030), (0.000, 0.066), (0.036, 0.036), (0.072, 0.060)]   # (y, z)
OFFS = [0.00, 0.62, 0.24, 0.81, 0.43]     # where each lane's pulses are, in pulse spacings
RESIDUAL = 4                # the lane whose wave goes on, thin, in the "with" clip
R = 0.0017                  # radius of a wave's tube

LOOP = 4.0                  # seconds; everything below repeats a whole number of times in it
WAVE = 0.016                # wavelength
SPEED = 12 * WAVE / LOOP    # 48 mm/s: twelve wavelengths pass a point per loop
EVERY = LOOP / 3            # a pulse per lane every 1.33 s
PULSE_GAP = SPEED * EVERY   # 64 mm from pulse to pulse
PULSE_S = 0.009             # a pulse's length (standard deviation)
FRAG_WAVE = 0.008           # the short waves leaving a grain
FRAG_SPEED = 12 * FRAG_WAVE / LOOP
FRAG_S = 0.0035


# ---------- clock ----------
def pulse(x, t, off):
    """0 to 1: how much of a pulse is at x at the moment t. Pulses move with the wave."""
    d = ((x - SPEED * t) / PULSE_GAP - off) % 1.0 - 0.5
    return math.exp(-(d * PULSE_GAP) ** 2 / (2 * PULSE_S ** 2))


def since(x, t, off):
    """Seconds since the middle of a pulse last passed x."""
    return ((0.5 + off - (x - SPEED * t) / PULSE_GAP) % 1.0) * EVERY


def flash(tau, fall=0.45):
    """A grain or a landing spot when a pulse arrives: up with the pulse, then a slower decay. About 0.13 to 1."""
    near = tau if tau < EVERY / 2 else tau - EVERY
    return max(math.exp(-near ** 2 / (2 * (PULSE_S / SPEED) ** 2)), math.exp(-tau / fall))


# ---------- materials ----------
def nodes(m):
    nt = m.node_tree

    def new(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n

    def put(sock, v):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
        else: sock.default_value = v

    def mth(op, a, b=None, clamp=False):
        n = new('ShaderNodeMath', operation=op, use_clamp=clamp); put(n.inputs[0], a)
        if b is not None: put(n.inputs[1], b)
        return n.outputs[0]

    def ramp(fac, stops):
        n = new('ShaderNodeValToRGB'); put(n.inputs[0], fac)
        e = n.color_ramp.elements
        e[0].position, e[0].color = stops[0]; e[1].position, e[1].color = stops[-1]
        for pos, col in stops[1:-1]:
            k = e.new(pos); k.color = col
        return n.outputs[0]

    return nt, new, put, mth, ramp


def heat_field(m, side=0.0):
    """1 at the core of the cell, 0 at its rim, uneven; with side = -1 only on the half toward the hot cell."""
    nt, new, put, mth, ramp = nodes(m)
    co = new('ShaderNodeTexCoord').outputs['Object']
    mp = new('ShaderNodeMapping'); put(mp.inputs['Vector'], co)
    mp.inputs['Scale'].default_value = (1 / (PT * 3.0), 1 / (PW * 0.60), 1 / (PH * 0.70))
    ln = new('ShaderNodeVectorMath', operation='LENGTH'); put(ln.inputs[0], mp.outputs['Vector'])
    ns = new('ShaderNodeTexNoise'); put(ns.inputs['Vector'], co); ns.inputs['Scale'].default_value = 24; ns.inputs['Detail'].default_value = 4.0
    wob = mth('MULTIPLY', mth('SUBTRACT', ns.outputs[0], 0.5), 0.30)
    g = mth('SUBTRACT', 1.08, mth('ADD', ln.outputs['Value'], wob), clamp=True)
    if side:
        sx = new('ShaderNodeSeparateXYZ'); put(sx.inputs[0], co)
        mr = new('ShaderNodeMapRange'); put(mr.inputs['Value'], mth('MULTIPLY', sx.outputs['X'], side))
        mr.inputs['From Min'].default_value = -PT * 0.10; mr.inputs['From Max'].default_value = PT * 0.50
        g = mth('MULTIPLY', g, mr.outputs['Result'])
    mot = new('ShaderNodeTexNoise'); put(mot.inputs['Vector'], co); mot.inputs['Scale'].default_value = 160; mot.inputs['Detail'].default_value = 5.0
    return g, mot.outputs[0], ns.outputs[0]


def hot_material(t):
    """The cell in runaway. In the clips its glow shimmers: patches brighten and dim twice per loop, out of step."""
    m = A.mat('cell in runaway', **{'Base Color': (0.25, 0.02, 0.01, 1), 'Roughness': 0.44})
    nt, new, put, mth, ramp = nodes(m); b = nt.nodes['Principled BSDF']
    g, mot, patch = heat_field(m)
    put(b.inputs['Emission Color'], ramp(g, HEAT_STOPS))
    s = mth('MULTIPLY', mth('ADD', 0.30, mth('POWER', g, 1.2)), 1.9)
    s = mth('MULTIPLY', s, mth('ADD', 0.62, mth('MULTIPLY', mot, 0.7)))
    if t is not None:
        swing = mth('SINE', mth('ADD', mth('MULTIPLY', patch, 4 * math.pi), 2 * math.pi * 2 * t / LOOP))
        s = mth('MULTIPLY', s, mth('ADD', 1.0, mth('MULTIPLY', swing, 0.12)))
    put(b.inputs['Emission Strength'], s)
    return m


def warm_material(t):
    """The neighbour where infrared reaches it: the laminate scorches and glows red on the side toward the hot cell."""
    m = A.mat('neighbour warming', **{'Roughness': 0.44})
    nt, new, put, mth, ramp = nodes(m); b = nt.nodes['Principled BSDF']
    g, mot, patch = heat_field(m, side=-1.0)
    mix = new('ShaderNodeMixRGB'); put(mix.inputs[0], mth('MULTIPLY', g, 1.6, clamp=True))
    mix.inputs[1].default_value = (0.17, 0.27, 0.40, 1); mix.inputs[2].default_value = (0.25, 0.02, 0.01, 1)
    put(b.inputs['Base Color'], mix.outputs[0])
    put(b.inputs['Metallic'], mth('MULTIPLY', mth('SUBTRACT', 1.0, mth('MULTIPLY', g, 1.6, clamp=True)), 0.80))
    put(b.inputs['Emission Color'], ramp(mth('MULTIPLY', g, 0.72), HEAT_STOPS))
    breath = 1.0 if t is None else 1.0 + 0.07 * math.sin(2 * math.pi * 3 * t / LOOP)
    put(b.inputs['Emission Strength'], mth('MULTIPLY', mth('POWER', g, 1.3), 1.5 * breath))
    return m


def slab_material():
    """A translucent slice of aerogel: clearer face on, denser toward its edges."""
    m = A.mat('aerogel slice', **{'Base Color': A.srgb('#D6ECF6'), 'Roughness': 0.28, 'Coat Weight': 0.5, 'Coat Roughness': 0.12})
    nt, new, put, mth, ramp = nodes(m); b = nt.nodes['Principled BSDF']
    lw = new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.40
    put(b.inputs['Alpha'], mth('ADD', 0.17, mth('MULTIPLY', lw.outputs['Facing'], 0.58)))
    return m


def glow(name, color, strength):
    return A.mat(name, **{'Base Color': (0, 0, 0, 1), 'Roughness': 0.7, 'Emission Color': tuple(color) + (1,), 'Emission Strength': strength})


def ray_material(name, strength, t, off):
    """Infrared: orange, and brighter and nearer amber where a pulse is. The poster has no pulses."""
    m = glow(name, IR, strength)
    if t is None: return m
    nt, new, put, mth, ramp = nodes(m); b = nt.nodes['Principled BSDF']
    sx = new('ShaderNodeSeparateXYZ'); put(sx.inputs[0], new('ShaderNodeTexCoord').outputs['Object'])
    d = mth('SUBTRACT', mth('FRACT', mth('ADD', mth('DIVIDE', sx.outputs['X'], PULSE_GAP), -SPEED * t / PULSE_GAP - off)), 0.5)
    p = mth('EXPONENT', mth('MULTIPLY', mth('MULTIPLY', d, d), -PULSE_GAP ** 2 / (2 * PULSE_S ** 2)))
    mix = new('ShaderNodeMixRGB'); put(mix.inputs[0], mth('MULTIPLY', p, 0.7))
    mix.inputs[1].default_value = IR + (1,); mix.inputs[2].default_value = AMBER + (1,)
    put(b.inputs['Emission Color'], mix.outputs[0])
    put(b.inputs['Emission Strength'], mth('MULTIPLY', mth('ADD', 1.0, mth('MULTIPLY', p, 0.9)), strength))
    return m


def ember_material(name, f):
    """A grain taking infrared: dark like the others between pulses, amber when one arrives."""
    return A.mat(name, **{'Base Color': (0.10, 0.03, 0.01, 1), 'Roughness': 0.5,
                          'Emission Color': AMBER + (1,), 'Emission Strength': 4.2 * (0.04 + 0.96 * f ** 1.3)})


def spot_material(name, color, strength, radius, alpha=1.0):
    m = glow(name, color, strength)
    nt, new, put, mth, ramp = nodes(m); b = nt.nodes['Principled BSDF']
    co = new('ShaderNodeTexCoord').outputs['Object']
    ln = new('ShaderNodeVectorMath', operation='LENGTH'); put(ln.inputs[0], co)
    f = mth('POWER', mth('SUBTRACT', 1.0, mth('DIVIDE', ln.outputs['Value'], radius), clamp=True), 1.6)
    put(b.inputs['Alpha'], mth('MULTIPLY', f, alpha)); put(b.inputs['Emission Strength'], mth('MULTIPLY', f, strength))
    return m


# ---------- shapes ----------
def tube(name, pts, radii, m, r):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, pt, rad in zip(sp.points, pts, radii):
        q.co = (pt[0], pt[1], pt[2], 1.0); q.radius = rad
    cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m); o.visible_shadow = False
    return o


def wave(x0, x1, y, z, phase, t, off, amp=0.0040, step=0.0004, taper_in=0.0, taper_out=0.0, thin=1.0, pin=None):
    """A wave along x. In the clips it travels and is thicker where a pulse is (a faint wave on the page colour
    has to be thin, not dark). pin = (height, length) brings the far end to a fixed height over that length."""
    n = max(2, int(round((x1 - x0) / step)))
    shift = 0.0 if t is None else SPEED * t
    pts, rad = [], []
    for i in range(n + 1):
        s = (x1 - x0) * i / n; x = x0 + s
        e = thin * (1.0 if t is None else 0.68 + 0.72 * pulse(x, t, off))
        if taper_in: e *= A.ss(s / taper_in)
        if taper_out: e *= A.ss((x1 - x0 - s) / taper_out)
        zz = z + amp * math.sin(2 * math.pi * (x - shift) / WAVE + phase)
        if pin: zz = pin[0] + (zz - pin[0]) * A.ss((x1 - x) / pin[1])
        pts.append((x, y, zz)); rad.append(max(e, 0.03))
    return pts, rad


def fragment(rng, p0, t, tau):
    """A short, fading wave leaving a grain in a random direction, mostly sideways or back toward the hot side.
    In the clips it is a packet that leaves when the grain flashes (tau seconds ago) and fades on its way out."""
    while True:
        d = Vector((rng.uniform(-1.0, 0.35), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.35 < d.length < 1.0: break
    d.normalize()
    u = d.cross(Vector((0.31, 0.17, 1.0))).normalized()
    length = rng.uniform(0.012, 0.022); n = 56
    shift = 0.0 if t is None else FRAG_SPEED * t
    pts, rad = [], []
    for i in range(n + 1):
        s = length * i / n
        e = (1 - i / n) ** 0.8
        if t is not None:
            e *= 1.25 * sum(math.exp(-(s - FRAG_SPEED * k) ** 2 / (2 * FRAG_S ** 2)) for k in (tau, tau - EVERY))
        q = Vector(p0) + d * s + u * (0.0016 * math.sin(2 * math.pi * (s - shift) / FRAG_WAVE) * A.ss(s / 0.002))
        pts.append(tuple(q)); rad.append(e)
    seen = [i for i, e in enumerate(rad) if e > 0.03]
    if len(seen) < 2: return None
    return pts[seen[0]:seen[-1] + 1], rad[seen[0]:seen[-1] + 1]


def pouch(name, x, m_body, m_seal, m_al, m_cu, m_film):
    A.box(name + '.body', (PT, PW, PH), (x, 0, PH / 2), m_body, 0.0045, 6)
    A.box(name + '.flange', (0.0005, PW + 2 * SEAL, PH + 0.003), (x, 0, (PH + 0.003) / 2), m_seal, 0.0002, 2)
    for k, zf in enumerate((0.30, 0.70)):
        A.box(f'{name}.tab{k}', (0.0004, TAB, 0.024), (x, -(PW / 2 + SEAL + TAB / 2 - 0.001), PH * zf), m_cu if k else m_al, 0.00012, 2)
        A.box(f'{name}.tabfilm{k}', (0.0008, 0.004, 0.028), (x, -(PW / 2 + SEAL - 0.0005), PH * zf), m_film, 0.0002, 2)


def ico(loc, r, m, rng):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc)
    o = bpy.context.object
    o.rotation_euler = (rng.uniform(0, 3.1), rng.uniform(0, 3.1), rng.uniform(0, 3.1))
    o.scale = (rng.uniform(0.8, 1.2), rng.uniform(0.8, 1.2), rng.uniform(0.8, 1.2))
    o.data.materials.append(m)
    return o


FULL = (('halo', 0.024, IR, 1.3, 1.0), ('core', 0.009, AMBER, 3.6, 1.0))
FAINT = (('halo', 0.013, IR, 1.1, 0.45),)


def landing(name, y, z, f, parts):
    """Where infrared lands on the neighbour: soft glowing discs on its face, larger and brighter as a pulse arrives."""
    for part, radius, color, strength, alpha in parts:
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=radius, fill_type='NGON',
                                          location=(X_COOL - 0.0003, y, z), rotation=(0, math.radians(90), 0))
        o = bpy.context.object; o.name = f'{name}.{part}'; o.visible_shadow = False
        if f is not None:
            k = 0.84 + 0.30 * f; o.scale = (k, k, k); strength *= 0.55 + 0.60 * f
        o.data.materials.append(spot_material(f'{name} {part}', color, strength, radius, alpha))


# ---------- the scene ----------
def build(p, t):
    """t is the moment in seconds, or None for the poster."""
    rng = random.Random(11)
    with_additive = VAR == 'with'
    m_lam = A.grain(A.mat('pouch laminate', **{'Base Color': (0.17, 0.27, 0.40, 1), 'Metallic': 0.80, 'Roughness': 0.44}), 180, 0.14, 0.0004)
    m_seal = A.mat('seal flange', **{'Base Color': (0.22, 0.32, 0.45, 1), 'Metallic': 0.80, 'Roughness': 0.50})
    m_al = A.mat('tab aluminium', **{'Base Color': (0.80, 0.81, 0.83, 1), 'Metallic': 1.0, 'Roughness': 0.28})
    m_cu = A.mat('tab copper', **{'Base Color': (0.83, 0.46, 0.28, 1), 'Metallic': 1.0, 'Roughness': 0.30})
    m_film = A.mat('tab film', **{'Base Color': (0.045, 0.047, 0.05, 1), 'Roughness': 0.5})
    m_hot = hot_material(t)

    pouch('hot', XH, m_hot, m_hot, m_al, m_cu, m_film)
    if with_additive:
        pouch('cool', XN, m_lam, m_seal, m_al, m_cu, m_film)
    else:
        m_warm = warm_material(t)
        pouch('cool', XN, m_warm, m_warm, m_al, m_cu, m_film)
    A.box('slice', (BT, PW, PH), (0, 0, PH / 2), slab_material(), 0.0016, 4)

    if with_additive:
        m_grain = A.mat('additive grain', **{'Base Color': (0.035, 0.045, 0.060, 1), 'Metallic': 0.55, 'Roughness': 0.32})
        nx, ny, nz = 3, 9, 4
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    loc = ((-0.5 + (i + 0.5) / nx) * (BT - 0.006) + rng.uniform(-1, 1) * 0.0020,
                           (-0.5 + (j + 0.5) / ny) * (PW - 0.012) + rng.uniform(-1, 1) * 0.0045,
                           0.006 + (k + 0.5) / nz * (PH - 0.012) + rng.uniform(-1, 1) * 0.0045)
                    ico(loc, rng.uniform(0.0022, 0.0034), m_grain, rng)

    for n, ((y, z), off) in enumerate(zip(LANES, OFFS)):
        ph = rng.uniform(0, 2 * math.pi)
        ray = lambda part, strength: ray_material(f'infrared {n} {part}', strength, t, off)
        pts, rad = wave(X_HOT, X_IN, y, z, ph, t, off, taper_in=0.008)
        tube(f'ray{n}.a', pts, rad, ray('to the slice', 1.5), R)
        if with_additive:
            depth = rng.uniform(0.005, 0.011)
            x_hit = X_IN + depth
            hit = (x_hit, y, z + 0.0040 * math.sin(2 * math.pi * x_hit / WAVE + ph))      # the grain this lane meets
            pts, rad = wave(X_IN, x_hit, y, z, ph, t, off, taper_out=0.004, pin=(hit[2], depth))
            tube(f'ray{n}.b', pts, rad, ray('in the slice', 2.0), R)
            tau = None if t is None else since(x_hit, t, off)
            f = 1.0 if t is None else flash(tau)
            ico(hit, 0.0040 * (0.88 + 0.24 * f), ember_material(f'grain absorbing {n}', f), rng)
            for k in range(3):
                frag = fragment(rng, hit, t, tau)
                if frag: tube(f'ray{n}.f{k}', frag[0], frag[1], glow(f'scattered {n} {k}', (1.0, 0.30, 0.04), 3.0), R * 0.66)
            for k in range(2):          # a second, weaker bounce from a grain nearby, a moment later
                near = (hit[0] + rng.uniform(0.002, 0.007), hit[1] + rng.uniform(-0.008, 0.008), hit[2] + rng.uniform(-0.008, 0.008))
                tau2 = None if t is None else (tau - 0.10) % EVERY
                f2 = 1.0 if t is None else 0.75 * flash(tau2)
                ico(near, 0.0030 * (0.88 + 0.24 * f2), ember_material(f'grain absorbing {n} {k}', f2), rng)
                frag = fragment(rng, near, t, tau2)
                if frag: tube(f'ray{n}.g{k}', frag[0], frag[1], glow(f'scattered again {n} {k}', (1.0, 0.30, 0.04), 3.0), R * 0.48)
            if n == RESIDUAL:           # what the grains do not take: one thin wave and a faint spot on the neighbour
                pts, rad = wave(x_hit, X_COOL, y, z, ph, t, off, taper_in=0.008, thin=0.42)
                tube(f'ray{n}.c', pts, rad, ray('past the grains', 1.5), R)
                landing(f'landing{n}', y, z, None if t is None else 0.6 * flash(since(X_COOL, t, off)), FAINT)
        else:
            pts, rad = wave(X_IN, X_OUT, y, z, ph, t, off)
            tube(f'ray{n}.b', pts, rad, ray('in the slice', 2.0), R)
            pts, rad = wave(X_OUT, X_COOL, y, z, ph, t, off)
            tube(f'ray{n}.c', pts, rad, ray('past the slice', 1.5), R)
            landing(f'landing{n}', y, z, None if t is None else flash(since(X_COOL, t, off)), FULL)
    return (0, 0, PH * 0.5)


if __name__ == '__main__':
    if ANIM:
        fps = int(A.ARGS[5]); total = int(round(LOOP * fps))
        first, last = (int(A.ARGS[6]), int(A.ARGS[7])) if len(A.ARGS) > 7 else (1, total)
        os.makedirs(A.OUT, exist_ok=True)
        for f in range(first, last + 1):
            path = os.path.join(A.OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            print('FRAME %d/%d %.1fs' % (f, total, A.render(lambda p, t=(f - 1) / fps: build(p, t), CAM, path)), flush=True)
    else:
        t = float(A.ARGS[5]) if len(A.ARGS) > 5 else None
        print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (A.render(lambda p: build(p, t), CAM, A.OUT), A.SHOT, A.W, A.H, A.SPP))
