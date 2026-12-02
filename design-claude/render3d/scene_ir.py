"""Radiation panel in 3D: a magnified slice of the board between a hot cell and its neighbour.

Infrared is drawn the way the site's diagram draws it, as orange wave trains, here as glowing wave packets.
Without the shielding additive they cross the board and flash on the neighbour. With it, blue-grey additive
particles in the board scatter them (each hit turns the packet and halves its brightness) until they are
absorbed, sent back, or, rarely, leave faintly on the far side. Paths come from a seeded 2D scattering walk,
so the picture follows the mean-free-path idea instead of hand-drawn zigzags. Sizes, spacing and wavelength are
exaggerated for legibility; nothing here is measured data.

Still:   python3 scene_ir.py still  <with|without> <out.png> <width> <height> <samples> <t seconds>
Poster:  python3 scene_ir.py trails <with|without> <out.png> <width> <height> <samples>   (every path, long exposure)
Video:   python3 scene_ir.py anim   <with|without> <out_dir> <width> <height> <samples> <fps> [first last]
         a seamless 4 s loop (no fade): frame 1 follows the last frame
"""
import bpy, math, sys, time, os
import numpy as np
from mathutils import Vector

MODE, VARIANT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, SPP = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])

# ---------- layout (diagram units; x left to right, z up, the camera looks along +y) ----------
X_HOT, X_NB = -2.6, 2.6            # faces of the hot cell (left) and the neighbour (right)
BX, BZ, BY = 0.42, 1.75, 0.6        # board half-thickness, half-height, half-depth
LANES = [-1.2, -0.6, 0.0, 0.6, 1.2]
LOOP = 4.0                          # seconds; the animation repeats exactly
EVERY = 0.8                         # one packet per lane every 0.8 s (5 per lane per loop)
OFFS = [0.00, 0.37, 0.12, 0.55, 0.26]
SPEED, PLEN = 1.8, 1.25             # packet speed (units/s) and length
AMP, WAVE, R_TUBE = 0.10, 0.55, 0.042
R_PART, HIT_LOSS, ABSORBED = 0.115, 0.45, 0.13
OUT_FADE = 0.35                     # once scattered, a packet outside the board on the hot side, top or bottom fades over this distance
IR = (1.0, 0.16, 0.025, 1)          # renders about #EE742C, the site's heat orange
AMBER = (1.0, 0.62, 0.16, 1)        # about #F3B044
BOARD = (0.69, 0.85, 0.92, 1)       # about #D8EDF5 in linear light
EDGE = (0.22, 0.48, 0.60, 1)        # about #83B9CD
PART = (0.07, 0.22, 0.34, 1)        # about #4F86A3
FILM_BLUE = (0.047, 0.205, 0.50, 1)


def particles():
    """Additive grains: a jittered, staggered lattice so no straight line crosses the board without a hit."""
    rng = np.random.default_rng(7)
    out = []
    cols = [-0.26, 0.0, 0.26]
    rows = np.arange(-1.55, 1.56, 0.43)
    for c, x in enumerate(cols):
        for z in rows:
            zz = z + (c - 1) * 0.143 + rng.uniform(-0.05, 0.05)
            if abs(zz) > BZ - 0.12: continue
            out.append((x + rng.uniform(-0.05, 0.05), rng.uniform(-0.12, 0.12), zz, R_PART * rng.uniform(0.85, 1.15)))
    return out


PARTS = particles() if VARIANT == 'with' else []


def walk(lane_z, seed):
    """One packet's path as points [(x, z)], weight per point, and how it ends ('nb', 'hot', 'out', 'absorbed')."""
    rng = np.random.default_rng(seed)
    pos, d, wgt, last = np.array([X_HOT, lane_z]), np.array([1.0, 0.0]), 1.0, -1
    pts, wts = [pos.copy()], [1.0]
    for _ in range(40):
        # next particle hit (2D, projected along the view axis)
        best, bi = 1e9, -1
        for i, (px, _, pz, pr) in enumerate(PARTS):
            if i == last: continue
            c = np.array([px, pz]) - pos
            tc = c @ d
            if tc <= 0: continue
            h2 = c @ c - tc * tc
            rr = pr + R_TUBE * 0.6
            if h2 > rr * rr: continue
            th = tc - math.sqrt(rr * rr - h2)
            if 1e-6 < th < best: best, bi = th, i
        # distance to the edge of the world
        te = []
        if d[0] > 1e-9: te.append((X_NB - pos[0]) / d[0])
        if d[0] < -1e-9: te.append((X_HOT - pos[0]) / d[0])
        if d[1] > 1e-9: te.append((2.3 - pos[1]) / d[1])
        if d[1] < -1e-9: te.append((-2.3 - pos[1]) / d[1])
        t_exit = min(te)
        if bi >= 0 and best < t_exit:
            pos = pos + d * best
            pts.append(pos.copy()); wts.append(wgt)
            wgt *= HIT_LOSS
            px, _, pz, pr = PARTS[bi]
            a = rng.uniform(-math.pi, math.pi)              # isotropic scattering
            d = np.array([math.cos(a), math.sin(a)])
            pos = np.array([px, pz]) + d * (pr + R_TUBE * 0.6 + 0.01)   # leave from the grain's far side
            pts.append(pos.copy()); wts.append(wgt)
            last = bi
            if wgt < ABSORBED:                       # absorbed: a short fading tail, then nothing
                pos = pos + d * 0.22
                pts.append(pos.copy()); wts.append(0.0)
                return np.array(pts), np.array(wts), 'absorbed'
        else:
            pos = pos + d * t_exit
            pts.append(pos.copy()); wts.append(wgt)
            end = 'nb' if abs(pos[0] - X_NB) < 1e-6 else 'hot' if abs(pos[0] - X_HOT) < 1e-6 else 'out'
            return np.array(pts), np.array(wts), end
    return np.array(pts), np.array(wts), 'out'


def smooth(pts, wts, it=3):
    """Chaikin corner cutting, so a packet bends round a hit instead of folding."""
    for _ in range(it):
        P, Wt = [pts[0]], [wts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            P += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
            Wt += [0.75 * wts[i] + 0.25 * wts[i + 1], 0.25 * wts[i] + 0.75 * wts[i + 1]]
        P.append(pts[-1]); Wt.append(wts[-1])
        pts, wts = np.array(P), np.array(Wt)
    return pts, wts


N_PER_LANE = int(round(LOOP / EVERY))
PATHS = {}
for j, z in enumerate(LANES):
    for k in range(N_PER_LANE):
        p, w, end = walk(z, 1000 + 37 * j + k)
        ps, ws = smooth(p, w)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ps, axis=0), axis=1))])
        first = np.argmax(np.diff(w) < 0) if (np.diff(w) < 0).any() else None      # first hit point
        s_hit = s[np.argmin(np.linalg.norm(ps - p[first], axis=1))] if first is not None else 1e9
        PATHS[(j, k)] = dict(p=ps, w=ws, s=s, end=end, wend=float(w[-1]), s_hit=s_hit)


def emissions():
    """Every (path, emission time) that can be on screen during one loop, earlier cycles included."""
    for j in range(len(LANES)):
        for k in range(-12, N_PER_LANE + 1):
            yield PATHS[(j, k % N_PER_LANE)], OFFS[j] + k * EVERY


def packets_at(t):
    out = []
    for path, t0 in emissions():
        head = (t - t0) * SPEED
        if 0 < head and head - PLEN < path['s'][-1]: out.append((path, head))
    return out


def flashes_at(t):
    """Neighbour flashes: (z, strength) for packets that reached the neighbour in the last 0.55 s."""
    out = []
    for path, t0 in emissions():
        if path['end'] != 'nb': continue
        age = t - (t0 + path['s'][-1] / SPEED)
        if 0 <= age < 0.55: out.append((path['p'][-1][1], path['wend'] * (1 - age / 0.55) ** 1.5))
    return out


def wave_points(path, s0, s1, head, envelope=True):
    """Sample the path between arc lengths s0..s1 with a sine offset that travels with the packet."""
    ss = np.arange(max(s0, 0.0), min(s1, path['s'][-1]), 0.02)
    if len(ss) < 2: return None, None
    x = np.interp(ss, path['s'], path['p'][:, 0]); z = np.interp(ss, path['s'], path['p'][:, 1])
    wt = np.interp(ss, path['s'], path['w'])
    # After a hit, a packet fades once it is outside the board, whichever way it left. The one exception is a packet
    # that goes on to reach the neighbour: it keeps its (already reduced) brightness on the far side, so the small
    # residual transmission stays visible and nothing else reads as passing through.
    out = np.maximum(np.maximum(np.maximum(-BX - x, x - BX), np.abs(z) - BZ), 0)
    if path['end'] == 'nb': out = np.where(x < BX, out, np.maximum(np.abs(z) - BZ, 0))
    wt = wt * np.where(ss > path['s_hit'], np.exp(-out / OUT_FADE), 1.0)
    tx, tz = np.gradient(x), np.gradient(z); nrm = np.hypot(tx, tz) + 1e-9; tx, tz = tx / nrm, tz / nrm
    off = AMP * np.sin(2 * math.pi * (ss - head) / WAVE)
    pts = np.stack([x - tz * off, np.zeros_like(x), z + tx * off], 1)
    if not envelope: return pts, wt
    u = (ss - (head - PLEN)) / PLEN                      # 0 at the tail, 1 at the head
    env = np.clip(u / 0.45, 0, 1) * np.clip((1 - u) / 0.08, 0, 1)
    return pts, env * wt


def tube(segments, radius, name, mat):
    """segments: list of (points Nx3, fade N). One mesh with a 'fade' attribute that drives emission."""
    verts, faces, fade = [], [], []
    ring = 8
    for pts, fd in segments:
        if pts is None or len(pts) < 2: continue
        base = len(verts)
        for i, q in enumerate(pts):
            tg = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            tg = tg / (np.linalg.norm(tg) + 1e-9)
            b1 = np.array([0.0, 1.0, 0.0])
            b2 = np.cross(tg, b1); b2 /= (np.linalg.norm(b2) + 1e-9)
            for a in range(ring):
                ang = 2 * math.pi * a / ring
                verts.append(tuple(q + radius * (math.cos(ang) * b1 + math.sin(ang) * b2)))
                fade.append(float(fd[i]))
        for i in range(len(pts) - 1):
            for a in range(ring):
                v0 = base + i * ring + a; v1 = base + i * ring + (a + 1) % ring
                faces.append((v0, v1, v1 + ring, v0 + ring))
    if not verts: return None
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    at = me.attributes.new('fade', 'FLOAT', 'POINT'); at.data.foreach_set('value', fade)
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def build(t, trails=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'

    def mat(name):
        m = bpy.data.materials.new(name); m.use_nodes = True
        return m, m.node_tree.nodes, m.node_tree.links

    def principled(name, **kw):
        m, n, l = mat(name); b = n['Principled BSDF']
        for k, v in kw.items(): b.inputs[k].default_value = v
        return m, n, l, b

    def emission_mat(name, color, gain):
        """Emission at a constant strength; the mesh's 'fade' attribute sets coverage, so a weak packet turns
        pale (the page shows through) instead of dark."""
        m, n, l = mat(name)
        n.remove(n['Principled BSDF'])
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'fade'
        em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = color; em.inputs['Strength'].default_value = gain
        cov = n.new('ShaderNodeMath'); cov.operation = 'MULTIPLY'; cov.use_clamp = True; cov.inputs[1].default_value = 1.5
        l.new(at.outputs['Fac'], cov.inputs[0])
        tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader')
        l.new(cov.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
        return m

    def box(name, lo, hi, m, bevel=0.02):
        c = [(a + b) / 2 for a, b in zip(lo, hi)]; sz = [b - a for a, b in zip(lo, hi)]
        bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name
        o.scale = sz; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 4
        for pl in o.data.polygons: pl.use_smooth = True
        o.data.materials.append(m)
        return o

    # hot cell face: glowing, hottest at the middle
    mh, n, l, b = principled('hot cell', **{'Base Color': (0.25, 0.03, 0.01, 1), 'Roughness': 0.5,
                                            'Emission Color': (1.0, 0.30, 0.05, 1)})
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ')
    ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    mr = n.new('ShaderNodeMapRange')
    l.new(tc.outputs['Object'], sp.inputs[0]); l.new(sp.outputs['Z'], ab.inputs[0]); l.new(ab.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 2.4
    mr.inputs['To Min'].default_value = 2.6; mr.inputs['To Max'].default_value = 1.2
    l.new(mr.outputs['Result'], b.inputs['Emission Strength'])
    box('hot cell', (X_HOT - 1.2, -1.4, -2.8), (X_HOT, 1.4, 2.8), mh, 0.04)

    # neighbour: blue wrap
    mn, _, _, _ = principled('neighbour', **{'Base Color': FILM_BLUE, 'Roughness': 0.34, 'Coat Weight': 0.35, 'Coat Roughness': 0.14})
    box('neighbour', (X_NB, -1.4, -2.8), (X_NB + 1.2, 1.4, 2.8), mn, 0.04)

    # board slice: pale blue, see-through in the middle, firmer at the edges (like the diagram's outlined board)
    mb, n, l = mat('board')
    pb = n['Principled BSDF']
    pb.inputs['Roughness'].default_value = 0.45
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    alpha = n.new('ShaderNodeMapRange'); l.new(lw.outputs['Facing'], alpha.inputs['Value'])
    alpha.inputs['To Min'].default_value = 0.30; alpha.inputs['To Max'].default_value = 0.85
    col = n.new('ShaderNodeMixRGB'); l.new(lw.outputs['Facing'], col.inputs[0])
    col.inputs[1].default_value = BOARD; col.inputs[2].default_value = EDGE
    l.new(col.outputs[0], pb.inputs['Base Color'])
    if VARIANT == 'with':   # the face toward the hot cell warms a little: the absorbed infrared goes somewhere
        tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); mr = n.new('ShaderNodeMapRange')
        l.new(tc.outputs['Object'], sp.inputs[0]); l.new(sp.outputs['X'], mr.inputs['Value'])
        mr.inputs['From Min'].default_value = -BX; mr.inputs['From Max'].default_value = -BX + 0.3
        mr.inputs['To Min'].default_value = 0.9; mr.inputs['To Max'].default_value = 0.0
        pb.inputs['Emission Color'].default_value = AMBER
        l.new(mr.outputs['Result'], pb.inputs['Emission Strength'])
    tr = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader')
    l.new(alpha.outputs['Result'], mix.inputs[0]); l.new(tr.outputs[0], mix.inputs[1]); l.new(pb.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    box('board', (-BX, -BY, -BZ), (BX, BY, BZ), mb, 0.05)

    # additive particles
    if PARTS:
        mp, _, _, _ = principled('additive', **{'Base Color': PART, 'Roughness': 0.38, 'Coat Weight': 0.3})
        for i, (px, py, pz, pr) in enumerate(PARTS):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=pr, location=(px, py, pz))
            o = bpy.context.object; o.name = f'grain{i}'
            for pl in o.data.polygons: pl.use_smooth = True
            o.data.materials.append(mp)

    # glowing packets
    segs = []
    if trails:      # long exposure: every path whole, dimmer, brightness by its weight
        for path in PATHS.values():
            pts, fd = wave_points(path, 0.0, path['s'][-1], 0.0, envelope=False)
            segs.append((pts, None if fd is None else 0.55 * fd))
    else:
        for path, head in packets_at(t):
            segs.append(wave_points(path, head - PLEN, head, head))
    tube(segs, R_TUBE, 'packets', emission_mat('infrared', IR, 1.0))

    # flashes where packets land on the neighbour
    if trails: flashes = [(p['p'][-1][1], 0.6 * p['wend']) for p in PATHS.values() if p['end'] == 'nb']
    else: flashes = flashes_at(t)
    for i, (z, s) in enumerate(flashes):
        mf, n, l = mat(f'flash{i}')
        n.remove(n['Principled BSDF']); em = n.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = AMBER; em.inputs['Strength'].default_value = 6.0 * s
        l.new(em.outputs[0], n['Material Output'].inputs['Surface'])
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.01, location=(X_NB - 0.004, 0, z), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(mf)

    # convection shimmer: amber wisps rising on the hot side, stopping at the board's foot; the same in both variants
    wisps = []
    for i, xw in enumerate((-1.02, -0.84, -0.66)):
        for k in range(-4, 5):
            t0 = i * 0.33 + k * 1.0
            zt = (-1.75 + (t - t0) * 0.75) if not trails else (-0.5 - 0.25 * i)
            zz = np.arange(zt - 0.8, zt, 0.02)
            zz = zz[(zz > -1.75) & (zz < -0.35)]
            if len(zz) < 2: continue
            xx = xw + 0.045 * np.sin(2 * math.pi * (zz - zt) / 0.32)
            h = (zz + 1.75) / 1.4
            fd = (np.clip((zz - (zt - 0.8)) / 0.3, 0, 1) * np.clip((zt - zz) / 0.1, 0, 1)
                  * np.clip(h / 0.2, 0, 1) * np.clip((1 - h) / 0.35, 0, 1))
            wisps.append((np.stack([xx, np.full_like(zz, -0.2), zz], 1), fd))
            if trails: break
    tube(wisps, 0.022, 'shimmer', emission_mat('shimmer', AMBER, 0.9))

    # light and camera
    def area(loc, power, size, color=(1, 1, 1)):
        bpy.ops.object.light_add(type='AREA', location=loc); lt = bpy.context.object
        lt.data.size = size; lt.data.energy = power; lt.data.color = color
        lt.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-4, -6, 5), 900, 4.0)
    area((5, -5, 1), 300, 5.0, (0.9, 0.95, 1.0))
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.93, 0.96, 1)
    wd.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    bpy.ops.object.camera_add(location=(-1.6, -12.5, 1.5)); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = 68; cam.data.sensor_width = 36
    tgt = bpy.data.objects.new('target', None); tgt.location = (0.0, 0, 0.0); sc.collection.objects.link(tgt)
    cam.constraints.new('TRACK_TO').target = tgt
    return sc


def render(t, out, trails=False):
    sc = build(t, trails)
    sc.render.filepath = out
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    return time.time() - t0


if __name__ == '__main__':
    if MODE == 'still':
        print('RENDER_SECONDS %.1f' % render(float(sys.argv[7]), OUT))
    elif MODE == 'trails':
        print('RENDER_SECONDS %.1f' % render(0.0, OUT, trails=True))
    elif MODE == 'anim':
        fps = int(sys.argv[7]); total = int(round(LOOP * fps))
        first, last = (int(sys.argv[8]), int(sys.argv[9])) if len(sys.argv) > 9 else (1, total)
        os.makedirs(OUT, exist_ok=True)
        for f in range(first, last + 1):
            path = os.path.join(OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            print('FRAME %d/%d %.1fs' % (f, total, render((f - 1) / fps, path)), flush=True)
    ends = {}
    for p in PATHS.values(): ends[p['end']] = ends.get(p['end'], 0) + 1
    print('PATH_ENDS', VARIANT, ends)
