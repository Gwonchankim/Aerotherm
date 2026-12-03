"""Knudsen panel in 3D: gas molecules carrying heat from a hot cell (left) toward its neighbour (right).

air:    the open gap. A molecule that touches the hot face leaves fast and glowing; when it meets another molecule
        head-on the two swap velocities, as equal masses do, so the speed (the heat) is handed on like a relay
        baton. The molecule that reaches the neighbour flashes there and comes back slow and blue.
pores:  the same gap filled with a cut-open block with round pores, one molecule in each. A molecule only ever hits
        its pore wall. Molecules near the hot face run warm, the rest stay cool, the block warms near the hot face
        and only faintly beyond, and no molecule reaches the neighbour.

Both are exact 4 s loops: every path is periodic, so the last frame runs straight into the first. Molecule size,
speed and spacing are exaggerated for legibility (a real air molecule is about 0.4 nm across and the mean free path
about 70 nm); nothing here is measured data.

How the air relay stays exact: molecules share straight tracks. On a track, n equal spheres bouncing between two
walls with head-on elastic collisions move exactly like n points passing through each other (each collision just
swaps which sphere carries which motion). So each "carrier" goes hot face -> neighbour at the hot speed and back at
the cold speed, one round trip per loop, and sphere k sits at the k-th carrier position plus k diameters.

Still:  python3 scene_kn.py still <air|pores> <out.png> <width> <height> <samples> <t seconds>
Video:  python3 scene_kn.py anim  <air|pores> <out_dir> <width> <height> <samples> <fps> [first last]
Paths:  python3 scene_kn.py paths <air|pores> -          (prints the collision schedule and clearances, no render)
"""
import bpy, math, sys, time, os
import numpy as np
from mathutils import Vector

MODE, VARIANT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, SPP = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 0, 0)

# ---------- layout (diagram units; x left to right, z up, the camera looks along +y) ----------
X_HOT, X_NB = -2.6, 2.6            # faces of the hot cell (left) and the neighbour (right)
BZ, BY = 1.75, 0.6                  # half-height and half-depth of the pore block
R_MOL = 0.19
DIA = 2 * R_MOL
LOOP = 4.0
RATIO = 1.6                         # hot speed / cold speed (speed goes with the square root of temperature)
IR = (1.0, 0.16, 0.025, 1)          # the site's heat orange, as in scene_ir.py
AMBER = (1.0, 0.62, 0.16, 1)
BOARD = (0.69, 0.85, 0.92, 1)
MOL_BLUE = (0.047, 0.205, 0.50, 1)  # #3F7FBF in linear light, the cell blue
HOT_BASE = (0.25, 0.03, 0.01, 1)
WARM_BASE = (0.90, 0.42, 0.06, 1)    # a warm molecule: amber, lit like the blue ones so it stays round
HOTMOL_BASE = (0.40, 0.035, 0.004, 1)  # a hot one: the heat orange


# ---------- air: carriers on straight tracks ----------
TRACKS = [   # (z where the track meets the hot face, z where it meets the neighbour, molecules on it)
    (1.05, -1.00, 2),       # these two cross in an X; the phase search keeps their molecules apart
    (-1.05, 1.00, 2),
    (1.50, 1.45, 3),
]


def track_geometry(zh, zc, n):
    a = np.array([X_HOT + R_MOL, zh]); b = np.array([X_NB - R_MOL, zc])
    S = float(np.linalg.norm(b - a)); u = (b - a) / S
    Lq = S - (n - 1) * DIA                        # the carriers' range
    vh = Lq * (1 + RATIO) / LOOP                  # one round trip per loop: Lq/vh + Lq/vc = LOOP
    return dict(a=a, u=u, S=S, n=n, Lq=Lq, vh=vh, vc=vh / RATIO)


def carrier(tr, phase, t):
    """Carrier position along the track and whether it is outbound (fast, hot)."""
    tau = (t - phase) % LOOP
    t_out = tr['Lq'] / tr['vh']
    if tau < t_out: return tr['vh'] * tau, True
    return tr['Lq'] - tr['vc'] * (tau - t_out), False


def molecules_air(tracks, t):
    """[(x, z, hot, track index)] for every molecule at time t."""
    out = []
    for ti, tr in enumerate(tracks):
        cs = sorted(carrier(tr, ph, t) for ph in tr['phases'])
        for k, (q, hot) in enumerate(cs):
            p = tr['a'] + tr['u'] * (q + k * DIA)
            out.append((p[0], p[1], hot, ti))
    return out


def arrivals_air(tracks):
    """(z, time in the loop) where an outbound carrier reaches the neighbour."""
    out = []
    for tr in tracks:
        zc = tr['a'][1] + tr['u'][1] * tr['S']
        for ph in tr['phases']: out.append((zc, (ph + tr['Lq'] / tr['vh']) % LOOP))
    return out


def schedule(tracks, step=1 / 480):
    """Clearance between molecules on different tracks, and every collision (time, x, track) on each track."""
    ts = np.arange(0, LOOP, step)
    clear, hits = 9.0, []
    prev = None
    for t in ts:
        ms = molecules_air(tracks, t)
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                if ms[i][3] != ms[j][3]:
                    clear = min(clear, math.hypot(ms[i][0] - ms[j][0], ms[i][1] - ms[j][1]) - DIA)
        cur = [[carrier(tr, ph, t)[0] for ph in tr['phases']] for tr in tracks]
        if prev is not None:
            for ti, (a, b) in enumerate(zip(prev, cur)):
                for i in range(len(a)):
                    for j in range(i + 1, len(a)):
                        if (a[i] - a[j]) * (b[i] - b[j]) < 0:
                            tr = tracks[ti]; q = 0.5 * (b[i] + b[j])
                            hits.append((float(t), float(tr['a'][0] + tr['u'][0] * q), ti))
        prev = cur
    return clear, hits


def choose_phases():
    """Seeded search for carrier phases: no two molecules on different tracks ever touch, collisions happen away from
    the walls, and they are spread over the loop."""
    tracks = [track_geometry(*t) for t in TRACKS]
    best = None
    for seed in range(3000):
        rng = np.random.default_rng(seed)
        for tr in tracks: tr['phases'] = list(rng.uniform(0, LOOP, tr['n']))
        # carriers on one track that start close together would carry two molecules along touching: keep them apart
        if any(min(abs(a - b), LOOP - abs(a - b)) < 0.7 for tr in tracks for i, a in enumerate(tr['phases'])
               for b in tr['phases'][i + 1:]): continue
        clear, hits = schedule(tracks, step=1 / 96)
        if clear < 0.15 or not hits: continue
        near_wall = sum(1 for h in hits if abs(h[1]) > 1.7)
        times = sorted(h[0] for h in hits)
        gaps = np.diff(times + [times[0] + LOOP])
        score = near_wall * 2.0 + float(max(gaps)) - 0.5 * min(clear, 0.3)
        if best is None or score < best[0]: best = (score, seed, [list(tr['phases']) for tr in tracks])
    for tr, ph in zip(tracks, best[2]): tr['phases'] = ph
    return tracks, best[1]


# ---------- pores: one molecule per pore on a closed star-polygon orbit ----------
PORES = [   # (x, z, radius, k, m, warmth, rotation): orbit {k/m}; warmth 0..1 falls with distance from the hot face
    (-1.74, 0.80, 0.62, 5, 2, 0.45, 0.3),
    (-1.70, -0.82, 0.60, 3, 1, 0.40, 1.1),
    (0.02, 0.84, 0.60, 4, 1, 0.0, 0.5),
    (-0.04, -0.78, 0.62, 7, 3, 0.0, 2.0),
    (1.74, 0.78, 0.61, 5, 1, 0.0, 0.9),
    (1.70, -0.84, 0.60, 7, 2, 0.0, 0.2),
]
V_COLD = 1.9
STARS = [(5, 2), (3, 1), (4, 1), (7, 3), (5, 1), (7, 2), (8, 3), (9, 4), (6, 1), (9, 2)]


def pore_orbits():
    out = []
    for i, (x, z, R, k, m, warm, rot) in enumerate(PORES):
        # a whole number of laps per loop; the orbit radius gives a little (up to 0.07 inside the wall) so the speed
        # comes out as wanted: warm molecules faster than cool ones
        rho_max = R - R_MOL - 0.005
        v_want = V_COLD * (1 + (RATIO - 1) * warm)
        # the listed star {k/m} first; if no lap count fits, the nearest other star shape that does
        shapes = [(k, m)] + [sh for sh in STARS if sh != (k, m)]
        cands = [(i, L, kk, mm, v_want * LOOP / (L * kk * 2 * math.sin(math.pi * mm / kk)))
                 for i, (kk, mm) in enumerate(shapes) for L in range(1, 14)]
        ok = [c for c in cands if rho_max - 0.07 <= c[4] <= rho_max]
        _, laps, k, m, rho = min(ok, key=lambda c: (c[0], abs(c[4] - rho_max + 0.02)))
        chord = 2 * rho * math.sin(math.pi * m / k)
        verts = [np.array([x + rho * math.cos(rot + 2 * math.pi * m * j / k), z + rho * math.sin(rot + 2 * math.pi * m * j / k)])
                 for j in range(k)]
        out.append(dict(c=(x, z), R=R, verts=verts, chord=chord, laps=laps, warm=warm, phase=0.37 * i))
    return out


def molecule_pore(o, t):
    k = len(o['verts'])
    u = (((t / LOOP) + o['phase']) % 1.0) * o['laps'] * k      # chords travelled
    j = int(u) % k; f = u - int(u)
    p = o['verts'][j] * (1 - f) + o['verts'][(j + 1) % k] * f
    return p[0], p[1], o['warm']


# ---------- scene ----------
def build(t, tracks=None, orbits=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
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

    def box(name, lo, hi, m, bevel=0.02):
        c = [(a + b) / 2 for a, b in zip(lo, hi)]; sz = [b - a for a, b in zip(lo, hi)]
        bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name
        o.scale = sz; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 4
        for pl in o.data.polygons: pl.use_smooth = True
        o.data.materials.append(m)
        return o

    # hot cell face: glowing, hottest at the middle (as in scene_ir.py)
    mh, n, l, b = principled('hot cell', **{'Base Color': HOT_BASE, 'Roughness': 0.5, 'Emission Color': (1.0, 0.30, 0.05, 1)})
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ')
    ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    mr = n.new('ShaderNodeMapRange')
    l.new(tc.outputs['Object'], sp.inputs[0]); l.new(sp.outputs['Z'], ab.inputs[0]); l.new(ab.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 2.4
    mr.inputs['To Min'].default_value = 2.6; mr.inputs['To Max'].default_value = 1.2
    l.new(mr.outputs['Result'], b.inputs['Emission Strength'])
    hot = box('hot cell', (X_HOT - 1.2, -1.4, -2.8), (X_HOT, 1.4, 2.8), mh, 0.04)
    # The cells neither shade nor tint what is in the gap: a blue molecule beside the hot face would otherwise sit in
    # the cell's shadow with an orange cast and read as dirty grey just before it turns orange.
    hot.visible_shadow = False; hot.visible_diffuse = False; hot.visible_glossy = False

    # neighbour: blue wrap
    mn, _, _, _ = principled('neighbour', **{'Base Color': MOL_BLUE, 'Roughness': 0.34, 'Coat Weight': 0.35, 'Coat Roughness': 0.14})
    box('neighbour', (X_NB, -1.4, -2.8), (X_NB + 1.2, 1.4, 2.8), mn, 0.04).visible_shadow = False

    def molecule(i, x, z, heat, y=0.0):
        # blue when cool; warm ones glow amber (warm) to orange (hot). No blend through the blue, which reads pink.
        if heat > 0:
            lerp = lambda a, b: tuple(a[c] * (1 - heat) + b[c] * heat for c in range(4))
            kw = {'Base Color': lerp(WARM_BASE, HOTMOL_BASE), 'Emission Color': lerp(AMBER, IR),
                  'Emission Strength': 0.10 + 0.25 * heat}
        else:
            kw = {'Base Color': MOL_BLUE}
        m, _, _, _ = principled(f'mol{i}', **dict(kw, **{'Roughness': 0.32, 'Coat Weight': 0.3}))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R_MOL, location=(x, y, z))
        o = bpy.context.object; o.name = f'mol{i}'
        for pl in o.data.polygons: pl.use_smooth = True
        o.data.materials.append(m)

    def flash(i, z, s):
        # constant brightness, fading by coverage: a dying flash turns see-through, not dark
        mf, n, l = mat(f'flash{i}')
        n.remove(n['Principled BSDF']); em = n.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = AMBER; em.inputs['Strength'].default_value = 3.5
        tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = min(1.0, s)
        l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.24, depth=0.01, location=(X_NB - 0.004, 0, z), rotation=(0, math.pi / 2, 0))
        o = bpy.context.object; o.data.materials.append(mf); o.visible_shadow = False

    if VARIANT == 'air':
        for i, (x, z, hot, _) in enumerate(molecules_air(tracks, t)): molecule(i, x, z, 1.0 if hot else 0.0)
        for i, (z, ta) in enumerate(arrivals_air(tracks)):
            age = (t - ta) % LOOP
            if age < 0.5: flash(i, z, (1 - age / 0.5) ** 1.5)
    else:
        # the block, cut open through the middle of its pores; it warms near the hot face and fades fast
        mb, n, l, pb = principled('block', **{'Base Color': BOARD, 'Roughness': 0.55, 'Emission Color': (1.0, 0.45, 0.10, 1)})
        tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ')
        d = n.new('ShaderNodeMath'); d.operation = 'MULTIPLY_ADD'
        d.inputs[1].default_value = -1 / 0.62; d.inputs[2].default_value = X_HOT / 0.62
        ex = n.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
        g = n.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = 2.2
        l.new(tc.outputs['Object'], sp.inputs[0]); l.new(sp.outputs['X'], d.inputs[0])
        l.new(d.outputs[0], ex.inputs[0]); l.new(ex.outputs[0], g.inputs[0]); l.new(g.outputs[0], pb.inputs['Emission Strength'])
        blk = box('block', (X_HOT, -BY, -BZ), (X_NB, BY, BZ), mb, 0.0)
        cut = []
        for o in orbits:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=o['R'], location=(o['c'][0], -BY, o['c'][1]))
            cut.append(bpy.context.object)
        for c in cut:
            md = blk.modifiers.new('pore', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c
        bpy.context.view_layer.objects.active = blk
        for md in list(blk.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        for c in cut: bpy.data.objects.remove(c)
        for i, o in enumerate(orbits):
            x, z, warm = molecule_pore(o, t)
            molecule(i, x, z, 0.08 if warm > 0 else 0.0, y=-BY + 0.02)   # warm, not hot: amber

    # light and camera (as in scene_ir.py, framed a little tighter for the smaller panel)
    def area(loc, power, size, color=(1, 1, 1)):
        bpy.ops.object.light_add(type='AREA', location=loc); lt = bpy.context.object
        lt.data.size = size; lt.data.energy = power; lt.data.color = color
        lt.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-4, -6, 5), 900, 4.0)
    area((5, -5, 1), 300, 5.0, (0.9, 0.95, 1.0))
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.93, 0.96, 1)
    wd.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    bpy.ops.object.camera_add(location=(-1.4, -12.5, 1.6)); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = 68; cam.data.sensor_width = 36
    tgt = bpy.data.objects.new('target', None); tgt.location = (0.0, 0, 0.0); sc.collection.objects.link(tgt)
    cam.constraints.new('TRACK_TO').target = tgt
    return sc


if __name__ == '__main__':
    tracks, seed = choose_phases() if VARIANT == 'air' else (None, None)
    orbits = pore_orbits() if VARIANT == 'pores' else None
    if VARIANT == 'air':
        clear, hits = schedule(tracks)
        print('PHASE_SEED', seed, 'CLEARANCE %.3f' % clear, 'COLLISIONS', len(hits))
        for h in hits: print('  hit t=%.2f x=%.2f track %d' % h)
        for tr in tracks: print('  track vh %.2f vc %.2f phases %s' % (tr['vh'], tr['vc'], ['%.2f' % p for p in tr['phases']]))
    else:
        for o in orbits: print('  pore warm %.2f laps %d speed %.2f' % (o['warm'], o['laps'], o['laps'] * len(o['verts']) * o['chord'] / LOOP))

    def render(t, out):
        sc = build(t, tracks, orbits); sc.render.filepath = out
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        return time.time() - t0

    if MODE == 'still':
        print('RENDER_SECONDS %.1f' % render(float(sys.argv[7]), OUT))
    elif MODE == 'anim':
        fps = int(sys.argv[7]); total = int(round(LOOP * fps))
        first, last = (int(sys.argv[8]), int(sys.argv[9])) if len(sys.argv) > 9 else (1, total)
        os.makedirs(OUT, exist_ok=True)
        for f in range(first, last + 1):
            path = os.path.join(OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            print('FRAME %d/%d %.1fs' % (f, total, render((f - 1) / fps, path)), flush=True)
