"""AeroTherm 3D scene: prismatic battery cells with AeroTherm boards between them.

Stills:     python3 scene.py <shot> <out.png> <width> <height> <samples>
            shots: hero    assembled module, boards in place
                   insert  boards on their way down into the gaps between the cells
                   block   middle cell in thermal runaway, heat held at the boards on both sides
Animation:  python3 scene.py anim <out_dir> <width> <height> <samples> <fps> [first_frame last_frame]
            writes <out_dir>/f0001.png ... (transparent PNGs; run post.py on each, then encode)

Dimensions are plausible, not product data: cell 26.5 x 148 x 98 mm, board 3 mm.
Board look (BOARD_*) is a placeholder until product photos are supplied.
"""
import bpy, math, sys, time
from mathutils import Vector

ARGS = sys.argv[1:]
SHOT, OUT, W, H, SPP = ARGS[0], ARGS[1], int(ARGS[2]), int(ARGS[3]), int(ARGS[4])

# ---------- parameters ----------
N = 5                                   # cells in the row
T, WD, HH = 0.0265, 0.148, 0.098        # cell thickness (x), width (y), height (z)
TB = 0.003                              # board thickness
BOARD_COLOR = (0.82, 0.90, 0.94, 1)     # pale blue-white
BOARD_ROUGH = 0.78
FILM_BLUE = (0.047, 0.205, 0.50, 1)     # about #3F7FBF
PAGE_BG = (246, 249, 251)

def srgb(h): 
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1,)

def render(p, out):
    global sc, M_FILM, M_ALU, M_ALU_MATTE, M_CU, M_STEEL, M_PLATE, M_PLASTIC_K, M_PLASTIC_W, M_BOARD
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    try: sc.view_settings.view_transform = 'Khronos PBR Neutral'
    except Exception: sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0

    # ---------- materials ----------
    def new_mat(name):
        m = bpy.data.materials.new(name); m.use_nodes = True
        return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

    def simple(name, **kw):
        m, n, l, b = new_mat(name)
        for k, v in kw.items(): b.inputs[k].default_value = v
        return m

    def with_bump(m, scale, strength, distance=0.0004, detail=6.0):
        n, l, b = m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
        tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); bp = n.new('ShaderNodeBump')
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
        bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = distance
        l.new(tc.outputs['Object'], nz.inputs['Vector']); l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
        return m

    M_FILM = with_bump(simple('film', **{'Base Color': FILM_BLUE, 'Roughness': 0.30, 'Coat Weight': 0.5, 'Coat Roughness': 0.10}), 55, 0.12, 0.0003, 2.0)
    M_ALU = with_bump(simple('aluminium', **{'Base Color': (0.80, 0.81, 0.83, 1), 'Metallic': 1.0, 'Roughness': 0.30}), 900, 0.10, 0.00005, 3.0)
    M_ALU_MATTE = simple('aluminium matte', **{'Base Color': (0.72, 0.74, 0.76, 1), 'Metallic': 1.0, 'Roughness': 0.48})
    M_CU = simple('copper', **{'Base Color': (0.84, 0.50, 0.34, 1), 'Metallic': 1.0, 'Roughness': 0.28})
    M_STEEL = simple('steel strap', **{'Base Color': (0.42, 0.45, 0.48, 1), 'Metallic': 1.0, 'Roughness': 0.36})
    M_PLATE = simple('end plate', **{'Base Color': (0.10, 0.115, 0.13, 1), 'Metallic': 0.85, 'Roughness': 0.42})
    M_PLASTIC_K = simple('plastic black', **{'Base Color': (0.02, 0.022, 0.025, 1), 'Roughness': 0.45})
    M_PLASTIC_W = simple('plastic white', **{'Base Color': (0.80, 0.80, 0.78, 1), 'Roughness': 0.5})
    M_BOARD = with_bump(simple('aerotherm board', **{'Base Color': BOARD_COLOR, 'Roughness': BOARD_ROUGH,
                                                    'Subsurface Weight': 0.35, 'Subsurface Radius': (0.6, 0.8, 1.0), 'Subsurface Scale': 0.004}), 420, 0.55, 0.00025, 8.0)

    def hot_material(heat):
        """Blue film that turns into a glowing thermal gradient as heat goes 0 -> 1."""
        m, n, l, b = new_mat('cell in runaway')
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); gr = n.new('ShaderNodeTexGradient'); ramp = n.new('ShaderNodeValToRGB')
        gr.gradient_type = 'SPHERICAL'
        mp.inputs['Scale'].default_value = (1 / (T * 2.4), 0.0, 1 / (HH * 0.86))
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (0.30, 0.012, 0.006, 1)
        e[1].position, e[1].color = 1.0, (1.0, 0.50, 0.10, 1)
        for pos, col in ((0.40, (0.62, 0.030, 0.010, 1)), (0.68, (0.95, 0.11, 0.015, 1)), (0.88, (1.0, 0.27, 0.03, 1))):
            k = e.new(pos); k.color = col
        l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], gr.inputs['Vector']); l.new(gr.outputs['Fac'], ramp.inputs['Fac'])
        mix = n.new('ShaderNodeMixRGB'); mix.inputs['Fac'].default_value = min(1.0, heat * 1.15)
        mix.inputs['Color1'].default_value = FILM_BLUE; mix.inputs['Color2'].default_value = (0.20, 0.02, 0.012, 1)
        l.new(mix.outputs['Color'], b.inputs['Base Color'])
        l.new(ramp.outputs['Color'], b.inputs['Emission Color'])
        mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2.3 * heat
        pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.4
        l.new(gr.outputs['Fac'], pw.inputs[0]); l.new(pw.outputs['Value'], mul.inputs[0]); l.new(mul.outputs['Value'], b.inputs['Emission Strength'])
        b.inputs['Roughness'].default_value = 0.42
        return m

    # ---------- geometry helpers ----------
    def finish(o, m, bevel):
        if bevel:
            md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 4; md.limit_method = 'ANGLE'
            wn = o.modifiers.new('normals', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
        o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
        return o

    def box(name, size, loc, m, bevel=0.0008, parent=None):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
        o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish(o, m, bevel)
        if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
        return o

    def cyl(name, r, depth, loc, m, scale=(1, 1, 1), bevel=0.0002, parent=None):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=depth, location=loc); o = bpy.context.object; o.name = name
        o.scale = scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish(o, m, bevel)
        if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
        return o

    def cell(i, x, body_mat):
        root = bpy.data.objects.new(f'cell{i}', None); sc.collection.objects.link(root); root.location = (x, 0, 0)
        bpy.context.view_layer.update()
        box(f'cell{i}.can', (T, WD, HH), (x, 0, HH / 2), body_mat, 0.0030, root)
        top = HH
        box(f'cell{i}.lid', (T - 0.0030, WD - 0.0040, 0.0012), (x, 0, top + 0.0003), M_ALU, 0.0004, root)
        for s, tm, gm in ((-1, M_ALU, M_PLASTIC_W), (1, M_CU, M_PLASTIC_K)):
            y = s * WD * 0.30
            box(f'cell{i}.gasket{s}', (T - 0.0075, 0.030, 0.0016), (x, y, top + 0.0015), gm, 0.0005, root)
            box(f'cell{i}.terminal{s}', (T - 0.0105, 0.024, 0.0042), (x, y, top + 0.0042), tm, 0.0009, root)
        cyl(f'cell{i}.vent', 0.0052, 0.0006, (x, 0, top + 0.0011), M_ALU_MATTE, (1, 2.3, 1), 0.00015, root)
        cyl(f'cell{i}.port', 0.0022, 0.0009, (x, -WD * 0.12, top + 0.0012), M_ALU_MATTE, (1, 1, 1), 0.00015, root)
        return root

    def board(j, x, lift):
        return box(f'board{j}', (TB, WD - 0.004, HH - 0.004), (x, 0, (HH - 0.004) / 2 + 0.0015 + lift), M_BOARD, 0.0005)

    # ---------- layout per shot ----------
    gap = p['gap']                                   # space between neighbouring cells
    pitch = T + gap
    x0 = -pitch * (N - 1) / 2
    heat = p['heat']
    for i in range(N):
        cell(i, x0 + i * pitch, hot_material(heat) if (i == N // 2 and heat > 0) else M_FILM)
    lifts = p['lifts']
    for j in range(N - 1):
        board(j, x0 + (j + 0.5) * pitch, lifts[j])

    half = pitch * (N - 1) / 2 + T / 2
    if p['endplates']:   # end plates hold the stack
        for s in (-1, 1):
            box(f'endplate{s}', (0.008, WD + 0.002, HH * 0.90), (s * (half + 0.0046), 0, HH * 0.90 / 2), M_PLATE, 0.0014)

    # ---------- floor (shadow catcher), lights, world ----------
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); floor = bpy.context.object
    floor.data.materials.append(simple('floor', **{'Base Color': (0.9, 0.92, 0.94, 1), 'Roughness': 0.55})); floor.is_shadow_catcher = True

    def area(name, loc, target, size, power, color=(1, 1, 1), size_y=None):
        bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name
        l.data.shape = 'RECTANGLE'; l.data.size = size; l.data.size_y = size_y or size; l.data.energy = power; l.data.color = color
        d = Vector(target) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l
    C = (0, 0, HH * 0.5)
    k = 1.0 - 0.4 * heat                    # dim the studio a little so the heat reads
    area('key', (-0.55, -0.50, 0.75), C, 0.55, 17 * k)
    area('fill', (0.70, -0.45, 0.35), C, 0.8, 3.2 * k, (0.90, 0.95, 1.0))
    area('rim', (0.25, 0.75, 0.55), C, 0.45, 9 * k, (0.95, 0.97, 1.0))
    area('top', (0.0, 0.0, 0.95), C, 0.9, 4.5 * k)
    wd = bpy.data.worlds.new('world'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.90, 0.93, 0.96, 1); bg.inputs[1].default_value = 0.16 * k

    # ---------- camera ----------
    cams = (p['cam'], p['target'], p['lens'])
    bpy.ops.object.camera_add(location=cams[0]); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = cams[2]; cam.data.sensor_width = 36
    tgt = bpy.data.objects.new('target', None); tgt.location = cams[1]; sc.collection.objects.link(tgt)
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 20

    sc.render.filepath = out
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    return time.time() - t0


# ---------- presets ----------
SHOTS = {
    'hero':   dict(gap=TB + 0.0006, lifts=[0, 0, 0, 0], heat=0.0, endplates=True,
                   cam=(-0.34, -0.74, 0.40), target=(0.002, 0.0, 0.050), lens=85),
    'insert': dict(gap=0.020, lifts=[0.0, 0.034, 0.082, 0.140], heat=0.0, endplates=False,
                   cam=(-0.46, -0.86, 0.50), target=(0.012, 0.0, 0.112), lens=70),
    'block':  dict(gap=0.0105, lifts=[0, 0, 0, 0], heat=1.0, endplates=False,
                   cam=(-0.30, -0.76, 0.40), target=(0.002, 0.0, 0.050), lens=85),
}

# ---------- animation: boards fly in, the stack closes, one cell runs away, the boards hold ----------
DURATION = 8.0
clamp = lambda v: max(0.0, min(1.0, v))
ss = lambda v: (lambda u: u * u * (3 - 2 * u))(clamp(v))            # smoothstep
ease_out = lambda v: 1 - (1 - clamp(v)) ** 3
lerp = lambda a, b, u: a + (b - a) * u
lerp3 = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))

def frame_params(t):
    """Scene state at time t (seconds)."""
    close = ss((t - 3.7) / 1.0)                                    # 3.7-4.7 s: cells close up on the boards
    heat = ss((t - 5.1) / 1.3)                                     # 5.1-6.4 s: the middle cell runs away
    lifts = [0.20 * (1 - ease_out((t - (0.5 + 0.45 * j)) / 1.25)) for j in range(N - 1)]   # boards land one by one
    u = ss(t / DURATION)
    return dict(gap=lerp(0.020, 0.0066, close), lifts=lifts, heat=heat, endplates=False,
                cam=lerp3((-0.46, -0.86, 0.50), (-0.30, -0.76, 0.40), u),
                target=(lerp(0.012, 0.002, u), 0.0, lerp(0.105, 0.050, ss((t - 0.4) / 3.4))),
                lens=lerp(70, 85, u))

if __name__ == '__main__':
    if SHOT == 'anim':
        import os
        fps = int(ARGS[5]); total = int(round(DURATION * fps))
        first, last = (int(ARGS[6]), int(ARGS[7])) if len(ARGS) > 7 else (1, total)
        os.makedirs(OUT, exist_ok=True)
        for f in range(first, last + 1):
            path = os.path.join(OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            secs = render(frame_params((f - 1) / fps), path)
            print('FRAME %d/%d %.1fs' % (f, total, secs), flush=True)
    else:
        print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (render(SHOTS[SHOT], OUT), SHOT, W, H, SPP))
