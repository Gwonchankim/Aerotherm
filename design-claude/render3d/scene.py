"""AeroTherm 3D scene: prismatic battery cells with AeroTherm boards between them.

Stills:     python3 scene.py <shot> <out.png> <width> <height> <samples>
            shots: hero    assembled module (end plates, straps, busbars), boards in place
                   insert  boards on their way down into the gaps between the cells
                   block   middle cell in thermal runaway, heat held at the boards on both sides
Animation:  python3 scene.py anim <out_dir> <width> <height> <samples> <fps> [first_frame last_frame]
            writes <out_dir>/f0001.png ... (transparent PNGs; run post.py on each, then encode)
Comparison: python3 scene.py compare-with|compare-without <out_dir> <width> <height> <samples> <fps> [first last]
            the same fixed camera and clock for both clips: the boards drop in first (the other clip keeps empty
            gaps), then with boards the heat stops at the middle cell, without them it reaches the neighbours and then
            the outer cells
            pouch-compare-with|pouch-compare-without: the same two clips with pouch cells (the clips on the site).
            Same clock, so the stage labels and the scrubber in main.js fit both. A frame whose scene state is the
            same as an earlier frame's is copied, not rendered again (the still stretches are about half of a clip).

Cell dimensions are plausible, not product data: 26.5 x 148 x 98 mm (prismatic), 11.5 x 200 x 95 mm (pouch, the
cell of scene_apps.py: on its long edge, both tabs at the end that faces the camera).
Board: matte white sheet, no film (the film in the product photos is packaging), 1.2 mm thick
(the product owner gave 1-1.5 mm). Board width and height are set to sit just inside the cell face.
"""
import bpy, math, sys, time
from mathutils import Vector

# With the bpy module the arguments follow the script name; under `blender -b --python scene.py -- ...` they follow `--`.
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SHOT, OUT, W, H, SPP = ARGS[0], ARGS[1], int(ARGS[2]), int(ARGS[3]), int(ARGS[4])


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1,)


# ---------- parameters ----------
N = 5                                   # cells in the row
T, WD, HH = 0.0265, 0.148, 0.098        # cell thickness (x), width (y), height (z)
TB = 0.0012                             # board thickness (1-1.5 mm)
BOARD_W, BOARD_H = WD - 0.002, HH - 0.006
BOARD_Z0 = 0.002                        # board bottom edge above the cell bottom
BOARD_COLOR = srgb('#EEF2F5')           # matte white with a cool hint, from the product photos
BOARD_ROUGH = 0.92
FILM_BLUE = (0.047, 0.205, 0.50, 1)     # about #3F7FBF
FILM_TOP = HH - 0.0022                  # the blue wrap stops 2.2 mm below the can rim
ASSEMBLED_GAP = TB + 0.0004             # real stack: board plus a hair of clearance
DIAGRAM_GAP = 0.0068                    # opened a little so the boards read in the heat shot
PAGE_BG = (246, 249, 251)
KEY = (0.50, -0.58, 0.75)               # key from the front right, so the white boards' camera-facing faces turn soft grey

POUCH = SHOT.startswith('pouch-')       # the comparison with pouch cells in place of prismatic ones
POUCH_BLUE = (0.17, 0.27, 0.40, 1)      # blue-grey laminate, as in scene_apps.py, so the white boards read against it
SEAL, TAB = 0.007, 0.018                # sealed flange beyond the body at each end, tab length beyond the flange
if POUCH:
    T, WD, HH = 0.0115, 0.200, 0.095
    TB = 0.0010
    BOARD_W, BOARD_H = WD + 0.006, HH + 0.002   # covers the whole cell face and stands a little proud of it, so its edge shows between the cells


def render(p, out):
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
    sc.view_settings.look = 'None'; sc.view_settings.exposure = p.get('exposure', 0.0)

    # ---------- node helpers ----------
    def new_mat(name):
        m = bpy.data.materials.new(name); m.use_nodes = True
        return m, m.node_tree.nodes['Principled BSDF']

    def NODE(m, t, **kw):
        nd = m.node_tree.nodes.new(t)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd

    def OUT(nd, *names):
        for nm in names:
            if nm in nd.outputs: return nd.outputs[nm]
        return nd.outputs[0]

    def put(m, sock, v):
        if isinstance(v, bpy.types.NodeSocket): m.node_tree.links.new(v, sock)
        else: sock.default_value = v

    def math(m, op, a, b=0.0, clamp=False):
        nd = NODE(m, 'ShaderNodeMath', operation=op, use_clamp=clamp)
        put(m, nd.inputs[0], a); put(m, nd.inputs[1], b)
        return nd.outputs[0]

    def remap(m, v, a, b, c=0.0, d=1.0, smooth=True):
        nd = NODE(m, 'ShaderNodeMapRange', clamp=True)
        if smooth: nd.interpolation_type = 'SMOOTHSTEP'
        put(m, nd.inputs['Value'], v)
        for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d)): nd.inputs[k].default_value = x
        return OUT(nd, 'Result')

    def coords(m, kind='Object'):
        return OUT(NODE(m, 'ShaderNodeTexCoord'), kind)

    def mapping(m, vec, scale=(1, 1, 1), loc=(0, 0, 0)):
        nd = NODE(m, 'ShaderNodeMapping'); put(m, nd.inputs['Vector'], vec)
        nd.inputs['Scale'].default_value = scale; nd.inputs['Location'].default_value = loc
        return OUT(nd, 'Vector')

    def noise(m, vec, scale, detail=4.0, rough=0.5, distortion=0.0):
        nd = NODE(m, 'ShaderNodeTexNoise'); put(m, nd.inputs['Vector'], vec)
        nd.inputs['Scale'].default_value = scale; nd.inputs['Detail'].default_value = detail
        nd.inputs['Roughness'].default_value = rough; nd.inputs['Distortion'].default_value = distortion
        return OUT(nd, 'Factor', 'Fac'), OUT(nd, 'Color')

    def sep(m, vec):
        nd = NODE(m, 'ShaderNodeSeparateXYZ'); put(m, nd.inputs[0], vec)
        return nd.outputs['X'], nd.outputs['Y'], nd.outputs['Z']

    def mix(m, fac, a, b):
        nd = NODE(m, 'ShaderNodeMixRGB'); put(m, nd.inputs[0], fac); put(m, nd.inputs[1], a); put(m, nd.inputs[2], b)
        return nd.outputs[0]

    def ramp(m, fac, stops):
        nd = NODE(m, 'ShaderNodeValToRGB'); put(m, nd.inputs[0], fac)
        e = nd.color_ramp.elements
        e[0].position, e[0].color = stops[0]; e[1].position, e[1].color = stops[-1]
        for pos, col in stops[1:-1]:
            k = e.new(pos); k.color = col
        return nd.outputs[0]

    def bump(m, b, height, strength, distance):
        nd = NODE(m, 'ShaderNodeBump'); put(m, nd.inputs['Height'], height)
        nd.inputs['Strength'].default_value = strength; nd.inputs['Distance'].default_value = distance
        m.node_tree.links.new(nd.outputs['Normal'], b.inputs['Normal'])

    def principled(name, **kw):
        m, b = new_mat(name)
        for k, v in kw.items(): b.inputs[k].default_value = v
        return m, b

    # ---------- materials ----------
    def metal(name, color, rough, brushed=0.0, scale=1.0):
        m, b = principled(name, **{'Base Color': color, 'Metallic': 1.0, 'Roughness': rough})
        co = coords(m)
        if brushed:   # fine streaks along the long axis of the part
            f, _ = noise(m, mapping(m, co, (scale * 40, scale * 2600, scale * 2600)), 1.0, 6.0, 0.6)
            bump(m, b, f, brushed, 0.00002)
        rv, _ = noise(m, co, 160 * scale, 3.0)
        put(m, b.inputs['Roughness'], remap(m, rv, 0.3, 0.7, rough * 0.85, rough * 1.2, False))
        return m

    def film_material():
        m, b = principled('blue wrap', **{'Base Color': FILM_BLUE, 'Roughness': 0.34, 'Coat Weight': 0.35, 'Coat Roughness': 0.14})
        co = coords(m)
        peel, _ = noise(m, co, 700, 3.0, 0.5)                  # orange-peel on the PET wrap
        wav, _ = noise(m, mapping(m, co, (1, 1, 6)), 38, 2.0, 0.4, 1.5)   # faint long creases
        h = math(m, 'ADD', math(m, 'MULTIPLY', peel, 0.5), math(m, 'MULTIPLY', wav, 0.5))
        bump(m, b, h, 0.10, 0.00025)
        rv, _ = noise(m, co, 45, 3.0)
        put(m, b.inputs['Roughness'], remap(m, rv, 0.3, 0.7, 0.28, 0.42, False))
        return m

    def board_material(hot_side=0, heat=0.0, core_z=0.0):
        m, b = principled('aerotherm board', **{'Roughness': BOARD_ROUGH, 'Sheen Weight': 0.35, 'Sheen Roughness': 0.6,
                                                'Subsurface Weight': 0.15, 'Subsurface Radius': (0.5, 0.6, 0.7),
                                                'Subsurface Scale': 0.0006})
        co = coords(m)
        mot, _ = noise(m, co, 70, 4.0, 0.55)                    # soft mottling, like a pressed fibre sheet
        dim = tuple(c * 0.955 for c in BOARD_COLOR[:3]) + (1,)
        base = mix(m, remap(m, mot, 0.35, 0.68), dim, BOARD_COLOR)
        fine, _ = noise(m, co, 2400, 3.0, 0.55, 0.8)           # fibre grain
        strk, _ = noise(m, mapping(m, co, (1, 1, 5)), 260, 2.0, 0.5, 2.0)
        bump(m, b, math(m, 'ADD', math(m, 'MULTIPLY', fine, 0.65), math(m, 'MULTIPLY', strk, 0.35)), 0.30, 0.00005)
        if heat > 0 and hot_side:
            x, y, z = sep(m, co)
            side = remap(m, math(m, 'MULTIPLY', x, hot_side), -TB * 0.05, TB * 0.5)   # 1 on the face toward the hot cell
            ry = math(m, 'DIVIDE', y, BOARD_W * 0.5); rz = math(m, 'DIVIDE', math(m, 'SUBTRACT', z, core_z), BOARD_H * 0.55)
            r = math(m, 'SQRT', math(m, 'ADD', math(m, 'MULTIPLY', ry, ry), math(m, 'MULTIPLY', rz, rz)))
            wob, _ = noise(m, co, 30, 3.0)
            r = math(m, 'ADD', r, math(m, 'MULTIPLY', math(m, 'SUBTRACT', wob, 0.5), 0.35))
            rad = remap(m, r, 1.15, 0.05)
            g = math(m, 'MULTIPLY', math(m, 'MULTIPLY', side, rad), heat)
            col = ramp(m, rad, [(0.0, (0.95, 0.42, 0.06, 1)), (0.6, (1.0, 0.52, 0.10, 1)), (1.0, (1.0, 0.62, 0.20, 1))])
            m.node_tree.links.new(col, b.inputs['Emission Color'])
            put(m, b.inputs['Emission Strength'], math(m, 'MULTIPLY', math(m, 'POWER', g, 1.3), 2.6))
            base = mix(m, math(m, 'MULTIPLY', g, 0.6), base, (0.92, 0.66, 0.40, 1))
        m.node_tree.links.new(base, b.inputs['Base Color'])
        return m

    def pouch_material(heat=0.0):
        """Pouch laminate. With heat it scorches and glows like the wrap below; at heat 0 it is the plain laminate, so
        nothing jumps on the frame where a cell starts to heat."""
        if heat > 0: return hot_material(heat)
        m, b = principled('pouch laminate', **{'Base Color': POUCH_BLUE, 'Metallic': 0.80, 'Roughness': 0.44})
        g, _ = noise(m, coords(m), 180, 4.0)
        bump(m, b, g, 0.14, 0.0004)
        return m

    def hot_material(heat):
        """Blue wrap (or pouch laminate) that scorches and glows from the core outward as heat goes 0 -> 1."""
        m, b = principled('cell in runaway', **({'Roughness': 0.44} if POUCH else {'Roughness': 0.45, 'Coat Weight': 0.2, 'Coat Roughness': 0.3}))
        co = coords(m)
        _, nc = noise(m, co, 22, 4.0, 0.55)
        warp = mapping(m, nc, (1, 1, 1), (-0.5, -0.5, -0.5))   # noise colour centred on zero
        wv = NODE(m, 'ShaderNodeVectorMath', operation='SCALE'); put(m, wv.inputs[0], warp); wv.inputs['Scale'].default_value = 0.022
        pos = NODE(m, 'ShaderNodeVectorMath', operation='ADD'); put(m, pos.inputs[0], co); put(m, pos.inputs[1], OUT(wv, 'Vector'))
        q = mapping(m, OUT(pos, 'Vector'), (1 / (T * 2.6), 1 / (WD * 1.0), 1 / (HH * 0.66)), (0, 0, 0.004 / (HH * 0.66)))
        ln = NODE(m, 'ShaderNodeVectorMath', operation='LENGTH'); put(m, ln.inputs[0], q)
        h = math(m, 'SUBTRACT', 1.0, OUT(ln, 'Value'), clamp=True)              # 1 at the core, 0 at the rim
        front = 1.0 - 1.12 * heat ** 0.4      # the front reaches the visible narrow face early in the heat phase, full spread at heat = 1
        g = remap(m, h, front, front + 0.9, 0.0, 1.0, False)                    # glowing region grows with heat
        scorch = remap(m, h, front + 0.0, front + 0.10)                          # the wrap turns dark red only where it glows
        mot, _ = noise(m, co, 160, 5.0, 0.6)                                    # uneven, blistered surface
        base = mix(m, scorch, POUCH_BLUE if POUCH else FILM_BLUE, (0.25, 0.02, 0.01, 1))   # dark red, not brown: blue never passes through a muddy tone
        m.node_tree.links.new(base, b.inputs['Base Color'])
        if POUCH:   # the laminate stops being a metal sheet where it is scorched
            put(m, b.inputs['Metallic'], math(m, 'MULTIPLY', math(m, 'SUBTRACT', 1.0, scorch), 0.80))
        col = ramp(m, g, [(0.0, (0.75, 0.05, 0.012, 1)), (0.3, (0.90, 0.09, 0.015, 1)), (0.55, (1.0, 0.22, 0.03, 1)),
                          (0.8, (1.0, 0.42, 0.07, 1)), (1.0, (1.0, 0.62, 0.16, 1))])
        m.node_tree.links.new(col, b.inputs['Emission Color'])
        s = math(m, 'MULTIPLY', math(m, 'ADD', math(m, 'MULTIPLY', scorch, 0.3), math(m, 'POWER', g, 1.2)), 1.7 * heat)   # a red floor where heat has arrived
        s = math(m, 'MULTIPLY', s, remap(m, mot, 0.3, 0.7, 0.72, 1.12, False))
        if POUCH:   # the laminate's own grain where it is still cool, blisters where it is scorched
            lam, _ = noise(m, co, 180, 4.0)
            bump(m, b, math(m, 'ADD', math(m, 'MULTIPLY', lam, math(m, 'SUBTRACT', 1.0, scorch)), math(m, 'MULTIPLY', mot, scorch)), 0.14, 0.0004)
            nb = b.inputs['Normal'].links[0].from_node
            put(m, nb.inputs['Strength'], math(m, 'ADD', 0.14, math(m, 'MULTIPLY', scorch, 0.11)))
        else:
            bump(m, b, mot, 0.25, 0.0004)
        put(m, b.inputs['Emission Strength'], s)
        return m

    M_FILM = film_material()
    M_CAN = metal('can rim', (0.76, 0.77, 0.79, 1), 0.34, 0.0)
    M_LID = metal('lid', (0.72, 0.73, 0.75, 1), 0.32, 0.12, 0.5)
    M_WELD = metal('weld bead', (0.58, 0.57, 0.56, 1), 0.48)
    M_TERM = metal('terminal', (0.80, 0.81, 0.83, 1), 0.24, 0.2)
    M_VENT = metal('vent foil', (0.66, 0.67, 0.69, 1), 0.38)
    M_BUSBAR = metal('busbar', (0.74, 0.75, 0.77, 1), 0.26, 0.35)
    M_STRAP = metal('steel strap', (0.30, 0.32, 0.34, 1), 0.36, 0.25)
    M_PLATE, pb = principled('end plate', **{'Base Color': (0.14, 0.15, 0.165, 1), 'Metallic': 0.7, 'Roughness': 0.5,
                                             'Coat Weight': 0.15, 'Coat Roughness': 0.35})   # dark anodised aluminium
    grain, _ = noise(M_PLATE, coords(M_PLATE), 3000, 2.0, 0.5)
    bump(M_PLATE, pb, grain, 0.08, 0.00002)
    M_PLASTIC_K, _ = principled('plastic black', **{'Base Color': (0.025, 0.027, 0.03, 1), 'Roughness': 0.5})
    M_TAB_AL = metal('tab aluminium', (0.80, 0.81, 0.83, 1), 0.28)
    M_TAB_NI = metal('tab nickel-plated copper', (0.66, 0.64, 0.60, 1), 0.32)   # plated, so no bare copper sits next to the glow and reads as heat

    # ---------- geometry helpers ----------
    def finish(o, m, bevel, segments=4):
        if bevel:
            md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = segments; md.limit_method = 'ANGLE'
            wn = o.modifiers.new('normals', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
        o.data.materials.append(m)
        for pl in o.data.polygons: pl.use_smooth = True
        return o

    def box(name, size, loc, m, bevel=0.0006, segments=4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
        o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return finish(o, m, bevel, segments)

    def cyl(name, r, depth, loc, m, scale=(1, 1, 1), bevel=0.0002, rot=(0, 0, 0), verts=48):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
        o = bpy.context.object; o.name = name
        o.scale = scale; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        return finish(o, m, bevel)

    LID_Z = HH + 0.0003           # top face of the lid
    TERM_TOP = HH + 0.0063        # top face of the terminals

    def cell(i, x, film_mat, hot=False, heat=0.0):
        flip = -1 if i % 2 else 1     # alternate cells are turned round for a series string
        box(f'cell{i}.can', (T, WD, HH), (x, 0, HH / 2), M_CAN, 0.0016)
        fw = 0.0002                                    # wrap thickness
        wrap = box(f'cell{i}.wrap', (T + 2 * fw, WD + 2 * fw, FILM_TOP + fw), (x, 0, (FILM_TOP + fw) / 2 - fw), film_mat, 0.0018)
        if hot:   # the seam strip shares this material: measure the heat field from the wrap, not from the strip's own centre
            for nd in film_mat.node_tree.nodes:
                if nd.bl_idname == 'ShaderNodeTexCoord': nd.object = wrap
        # overlap seam of the wrap, running down the narrow side that faces the camera
        box(f'cell{i}.seam', (T * 0.56, 0.00014, FILM_TOP - 0.0045), (x + T * 0.13, -(WD / 2 + fw + 0.00007), FILM_TOP / 2 + 0.0002),
            film_mat, 0.00005, 2)
        # lid, laser-weld bead round it
        box(f'cell{i}.weld', (T - 0.0011, WD - 0.0011, 0.0003), (x, 0, HH + 0.00005), M_WELD, 0.00012, 2)
        box(f'cell{i}.lid', (T - 0.0023, WD - 0.0023, 0.0004), (x, 0, LID_Z - 0.0002), M_LID, 0.00015, 2)
        for s in (-1, 1):
            y = s * WD * 0.30
            box(f'cell{i}.insulator{s}', (T - 0.0068, 0.032, 0.0016), (x, y, LID_Z + 0.0008), M_PLASTIC_K, 0.0005)
            box(f'cell{i}.terminal{s}', (T - 0.0098, 0.025, 0.0042), (x, y, TERM_TOP - 0.0021), M_TERM, 0.0008)
        # vent: raised oval rim and a thin foil disc (burst open when the cell runs away)
        cyl(f'cell{i}.ventrim', 0.0058, 0.0004, (x, 0, LID_Z + 0.0001), M_LID, (1, 2.2, 1), 0.00012)
        if hot and heat > 0.35:
            vm, _ = principled(f'open vent {i}', **{'Base Color': (0.05, 0.01, 0.005, 1), 'Emission Color': (1.0, 0.32, 0.05, 1),
                                                    'Emission Strength': 1.6 * heat})
            cyl(f'cell{i}.venthole', 0.0046, 0.00045, (x, 0, LID_Z + 0.00012), vm, (1, 2.2, 1), 0.0001)
        else:
            cyl(f'cell{i}.ventfoil', 0.0046, 0.00045, (x, 0, LID_Z + 0.00008), M_VENT, (1, 2.2, 1), 0.0001)
        cyl(f'cell{i}.port', 0.0021, 0.0007, (x, -flip * WD * 0.13, LID_Z + 0.0002), M_LID, (1, 1, 1), 0.00015)
        cyl(f'cell{i}.portcap', 0.0013, 0.0007, (x, -flip * WD * 0.13, LID_Z + 0.0006), M_TERM, (1, 1, 1), 0.0002)
        return wrap

    def pouch_cell(i, x, lam_mat, hot=False):
        """A pouch cell on its long edge: soft-cornered body, the sealed flange round it, both tabs at the camera end."""
        body = box(f'cell{i}.body', (T, WD, HH), (x, 0, HH / 2), lam_mat, 0.0045, 6)
        if hot:   # the flange shares this material: measure the heat field from the body, not from the flange's own centre
            for nd in lam_mat.node_tree.nodes:
                if nd.bl_idname == 'ShaderNodeTexCoord': nd.object = body
        box(f'cell{i}.flange', (0.0005, WD + 2 * SEAL, HH + 0.003), (x, 0, (HH + 0.003) / 2), lam_mat, 0.0002, 2)
        for k, zf in enumerate((0.30, 0.70)):       # alternate cells are turned over for a series string
            box(f'cell{i}.tab{k}', (0.0004, TAB, 0.024), (x, -(WD / 2 + SEAL + TAB / 2 - 0.001), HH * zf),
                M_TAB_NI if (k + i) % 2 else M_TAB_AL, 0.00012, 2)
            box(f'cell{i}.tabfilm{k}', (0.0008, 0.004, 0.028), (x, -(WD / 2 + SEAL - 0.0005), HH * zf), M_PLASTIC_K, 0.0002, 2)
        return body

    def board(j, x, lift, mat, tilt=0.0):
        o = box(f'board{j}', (TB, BOARD_W, BOARD_H), (x, 0, BOARD_Z0 + BOARD_H / 2 + lift), mat, 0.00035, 3)
        o.rotation_euler = (tilt, 0, 0)       # in-plane lean only: the board never moves toward a cell face
        return o

    # ---------- layout per shot ----------
    gap = p['gap']                                   # space between neighbouring cells
    pitch = T + gap
    x0 = -pitch * (N - 1) / 2
    heat = p['heat']
    hot_i = N // 2
    heats = p.get('heats') or [heat if i == hot_i else 0.0 for i in range(N)]   # per cell, 0 = cool
    boards_on = p.get('boards', True)
    wraps = []
    M_POUCH = pouch_material() if POUCH else None
    for i in range(N):
        if POUCH: wraps.append(pouch_cell(i, x0 + i * pitch, pouch_material(heats[i]) if heats[i] > 0 else M_POUCH, heats[i] > 0))
        else: wraps.append(cell(i, x0 + i * pitch, hot_material(heats[i]) if heats[i] > 0 else M_FILM, heats[i] > 0, heats[i]))
    lifts = p['lifts']
    tilts = p.get('tilts', [0.0] * (N - 1))
    core_z = (HH if POUCH else FILM_TOP - 0.0002) / 2 - 0.004 - (BOARD_Z0 + BOARD_H / 2)   # hot core height in board coordinates
    warm_boards = []
    for j in range(N - 1 if boards_on else 0):
        bx = x0 + (j + 0.5) * pitch
        hl, hr = heats[j], heats[j + 1]          # board j sits between cell j (its -x face) and cell j+1 (its +x face)
        side, hb = (1, hr) if hr > 0 and hr >= hl else ((-1, hl) if hl > 0 else (0, 0.0))
        if side: warm_boards.append(f'board{j}')
        board(j, bx, lifts[j], board_material(side, hb, core_z) if side else board_material(), tilts[j])

    hot_cells = [i for i in range(N) if heats[i] > 0]
    cool = None
    if boards_on and hot_cells:
        # Light linking: the glowing cells and the hot faces of their boards do not light the cool cells.
        # Physically some of that glow would glint off the neighbours' metal tops, but in a concept image an
        # orange glint on a neighbour reads as heat that got through, which is the opposite of the point.
        # Without boards nothing is held back: the glow reaching the neighbours is the point of that clip.
        hot_prefix = tuple(f'cell{i}.' for i in hot_cells)
        # A pouch cell's tabs stand out in front of its neighbours' ends, so they are kept out of the glow as well:
        # only the pouch itself turns orange.
        glows = lambda o: o.name.startswith(hot_prefix) and not (POUCH and '.tab' in o.name)
        cool = bpy.data.collections.new('cells kept cool')
        for o in bpy.data.objects:
            if o.name.startswith('cell') and not glows(o): cool.objects.link(o)
        for k_ in range(len(cool.collection_objects)): cool.collection_objects[k_].light_linking.link_state = 'EXCLUDE'
        for o in bpy.data.objects:
            if glows(o) or o.name in warm_boards:
                o.light_linking.receiver_collection = cool
                o.visible_glossy = False   # and no glossy reflection of the glow on a neighbour's metal top either

    half = pitch * (N - 1) / 2 + T / 2
    if p.get('module'):
        # end plates with ribs, steel straps along both long sides, busbars across the terminals
        PT = 0.009
        for s in (-1, 1):
            px = s * (half + 0.0004 + PT / 2)
            box(f'endplate{s}', (PT, WD + 0.002, HH * 0.94), (px, 0, HH * 0.47), M_PLATE, 0.0012)
            for k, zz in enumerate((0.16, 0.47, 0.78)):
                box(f'rib{s}{k}', (0.003, WD - 0.012, 0.005), (px + s * (PT / 2 + 0.0015), 0, HH * zz), M_PLATE, 0.0010)
        L = 2 * (half + 0.0004 + PT) + 0.002
        for s in (-1, 1):
            for zz in (0.17, 0.83):
                box(f'strap{s}{zz}', (L, 0.0008, 0.0065), (0, s * (WD / 2 + 0.0002 + 0.0004 + 0.0001), HH * zz), M_STRAP, 0.0003)
        tw, tb = T - 0.0098, 0.0016                 # busbar: width of a terminal, 1.6 mm thick
        for i in range(N - 1):
            s = 1 if i % 2 == 0 else -1
            y = s * WD * 0.30
            xa, xb = x0 + i * pitch, x0 + (i + 1) * pitch
            zc = TERM_TOP + tb / 2
            box(f'busbar{i}', (xb - xa + tw, 0.022, tb), ((xa + xb) / 2, y, zc), M_BUSBAR, 0.0004)
            cyl(f'busbar{i}.hump', 0.0026, 0.022, ((xa + xb) / 2, y, zc + 0.0002), M_BUSBAR, (1, 0.75, 1), 0.0003, (math_pi_2, 0, 0))
            for xx in (xa, xb):
                for dx in (-0.0035, 0.0035):
                    box(f'busbar{i}.weld{xx:.3f}{dx}', (0.0011, 0.014, 0.00025), (xx + dx, y, zc + tb / 2 + 0.0001), M_WELD, 0.0001, 2)

    # ---------- floor (shadow catcher), lights, world ----------
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); floor = bpy.context.object
    fm, _ = principled('floor', **{'Base Color': (0.9, 0.92, 0.94, 1), 'Roughness': 0.55})
    floor.data.materials.append(fm); floor.is_shadow_catcher = True
    if POUCH and cool:   # nor does the glow light the floor: the neighbours' tabs mirror the floor in front of the hot cell
        cool.objects.link(floor)
        for k_ in range(len(cool.collection_objects)): cool.collection_objects[k_].light_linking.link_state = 'EXCLUDE'

    def area(name, loc, target, size, power, color=(1, 1, 1), size_y=None):
        bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name
        l.data.shape = 'RECTANGLE'; l.data.size = size; l.data.size_y = size_y or size; l.data.energy = power; l.data.color = color
        d = Vector(target) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l
    C = (0, 0, HH * 0.5)
    k = 1.0 - 0.15 * heat                   # dim the studio slightly so the heat reads
    area('key', p.get('key', KEY), C, 0.9, 17 * k)                    # large, so the floor shadow stays soft
    area('fill', (-0.70, -0.45, 0.35), C, 0.8, 4.2 * k, (0.90, 0.95, 1.0))   # opposite the key, lifts the shadow side
    area('rim', (0.25, 0.75, 0.55), C, 0.45, 9 * k, (0.95, 0.97, 1.0)).visible_glossy = False
    area('top', (0.0, 0.18, 0.95), C, 0.9, 3.6 * k, (1, 1, 1), 0.35)   # strip, set back so lids show a falloff not a flat white
    wd = bpy.data.worlds.new('world'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes['Background']; bg.inputs[1].default_value = 0.16 * k
    wt = wd.node_tree; gen = wt.nodes.new('ShaderNodeTexCoord'); sz = wt.nodes.new('ShaderNodeSeparateXYZ')
    mr = wt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.85
    mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.9
    wt.links.new(gen.outputs['Generated'], sz.inputs[0]); wt.links.new(sz.outputs['Z'], mr.inputs['Value'])
    cm = wt.nodes.new('ShaderNodeMixRGB'); cm.blend_type = 'MULTIPLY'; cm.inputs[0].default_value = 1.0
    cm.inputs[1].default_value = (0.90, 0.93, 0.96, 1); wt.links.new(mr.outputs['Result'], cm.inputs[2])
    wt.links.new(cm.outputs[0], bg.inputs[0])

    # ---------- camera ----------
    bpy.ops.object.camera_add(location=p['cam']); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = p['lens']; cam.data.sensor_width = 36
    tgt = bpy.data.objects.new('target', None); tgt.location = p['target']; sc.collection.objects.link(tgt)
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = p.get('fstop', 16)

    sc.render.filepath = out
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    return time.time() - t0


math_pi_2 = math.pi / 2

# ---------- presets ----------
SHOTS = {
    'hero':   dict(gap=ASSEMBLED_GAP, lifts=[0, 0, 0, 0], heat=0.0, module=True,
                   cam=(-0.34, -0.74, 0.40), target=(0.002, 0.0, 0.050), lens=85, exposure=0.0),
    'insert': dict(gap=0.014, lifts=[0.0, 0.024, 0.056, 0.096], heat=0.0, module=False,
                   cam=(-0.44, -0.86, 0.42), target=(0.010, 0.0, 0.092), lens=70, exposure=0.0),
    'block':  dict(gap=DIAGRAM_GAP, lifts=[0, 0, 0, 0], heat=1.0, module=False,
                   cam=(-0.30, -0.76, 0.40), target=(0.002, 0.0, 0.050), lens=85, exposure=0.1),
}

# ---------- animation: boards fly in, the stack closes, one cell runs away, the boards hold ----------
DURATION = 9.0                   # 6.4-8.4 s holds the blocked state; the encode fades 8.3-8.9 s to the page colour, so the last frame is already the page colour
DROP = 0.32                      # boards start this far above their seated height, out of frame
# the video sits in a 1.30:1 frame on the page, so it is framed tighter than the 16:9 stills
ANIM_START = dict(gap=0.014, cam=(-0.44, -0.86, 0.42), target=(0.010, 0.0, 0.086), lens=88, exposure=0.0)
ANIM_END = dict(gap=DIAGRAM_GAP, cam=(-0.30, -0.76, 0.40), target=(0.002, 0.0, 0.052), lens=108, exposure=0.1)
ANIM_KEY = KEY
clamp = lambda v: max(0.0, min(1.0, v))
ss = lambda v: (lambda u: u * u * (3 - 2 * u))(clamp(v))            # smoothstep
ease_out = lambda v: 1 - (1 - clamp(v)) ** 3
lerp = lambda a, b, u: a + (b - a) * u
lerp3 = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))

def frame_params(t):
    """Scene state at time t (seconds)."""
    close = ss((t - 3.7) / 1.0)                                    # 3.7-4.7 s: cells close up on the boards
    heat = ss((t - 5.1) / 1.3)                                     # 5.1-6.4 s: the middle cell runs away
    land = [ease_out((t - (0.5 + 0.45 * j)) / 1.25) for j in range(N - 1)]                  # boards land one by one
    lifts = [DROP * (1 - v) for v in land]
    # each board comes in leaning a little in its own plane and is upright well before it reaches the slot
    tilts = [(1 if j % 2 else -1) * math.radians(10) * (1 - v) ** 2 for j, v in enumerate(land)]
    u = ss(t / DURATION)
    a, b = ANIM_START, ANIM_END
    return dict(gap=lerp(a['gap'], b['gap'], close), lifts=lifts, tilts=tilts, heat=heat, module=False, key=ANIM_KEY,
                cam=lerp3(a['cam'], b['cam'], u),
                target=(lerp(a['target'][0], b['target'][0], u), 0.0, lerp(a['target'][2], b['target'][2], ss((t - 0.4) / 3.4))),
                lens=lerp(a['lens'], b['lens'], u), exposure=lerp(a['exposure'], b['exposure'], u))

# ---------- comparison: same camera and clock, with and without boards ----------
CMP_DURATION = 9.25              # 8.6 s ends the outcome hold; the encode fades 8.6-9.2 s to the page colour
CMP_GAP = 0.009                  # a little wider than the hero's end state, so the boards read in the small cards
CMP_DROP = 0.30
CMP_CAM = dict(cam=(-0.26, -0.62, 0.58), target=(0.002, 0.0, 0.046), lens=100, exposure=0.1)
POUCH_CMP_GAP = 0.008            # pouch cells are thin, so the gaps are kept wide enough to see the boards go in
POUCH_CMP_CAM = dict(cam=(-0.33, -0.70, 0.58), target=(0.0, -0.012, 0.046), lens=104, exposure=0.1)   # high enough to see the board edges between the cells

def compare_params(t, variant):
    """Same camera and clock for both clips. 0.4-2.6 s: with boards, the four boards drop in one by one (the other clip
    keeps its gaps empty); 3.0-4.3 s: the middle cell runs away; without boards the neighbours follow 4.7-6.0 s and the
    outer cells 6.3-7.6 s; the outcome holds to 8.6 s."""
    heats = [0.0] * N
    heats[N // 2] = ss((t - 3.0) / 1.3)
    if variant == 'without':
        heats[1] = heats[3] = ss((t - 4.7) / 1.3)
        heats[0] = heats[4] = ss((t - 6.3) / 1.3)
    land = [ease_out((t - (0.4 + 0.28 * j)) / 1.5) for j in range(N - 1)]      # slower and closer, so 2-3 boards are in view together
    if variant == 'without': land = [1.0] * (N - 1)                            # no boards in this clip: nothing moves before the heat
    lifts = [CMP_DROP * (1 - v) for v in land]
    tilts = [(1 if j % 2 else -1) * math.radians(10) * (1 - v) ** 2 for j, v in enumerate(land)]
    e = POUCH_CMP_CAM if POUCH else CMP_CAM
    return dict(gap=POUCH_CMP_GAP if POUCH else CMP_GAP, lifts=lifts, tilts=tilts, heat=max(heats), heats=heats, boards=(variant == 'with'),
                module=False, key=KEY, cam=e['cam'], target=e['target'], lens=e['lens'], exposure=e['exposure'])

if __name__ == '__main__':
    CMP = SHOT.endswith(('compare-with', 'compare-without'))
    if SHOT == 'anim' or CMP:
        import os, shutil
        clock = frame_params if SHOT == 'anim' else (lambda t: compare_params(t, SHOT.rsplit('-', 1)[1]))
        fps = int(ARGS[5]); total = int(round((DURATION if SHOT == 'anim' else CMP_DURATION) * fps))
        first, last = (int(ARGS[6]), int(ARGS[7])) if len(ARGS) > 7 else (1, total)
        os.makedirs(OUT, exist_ok=True)
        same = {}                          # scene state -> the frame rendered for it in this run
        for f in range(first, last + 1):
            path = os.path.join(OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            state = clock((f - 1) / fps)
            if repr(state) in same:        # the render is deterministic, so a copy is the same picture
                shutil.copyfile(same[repr(state)], path)
                print('FRAME %d/%d copy of %s' % (f, total, os.path.basename(same[repr(state)])), flush=True)
                continue
            secs = render(state, path)
            same[repr(state)] = path
            print('FRAME %d/%d %.1fs' % (f, total, secs), flush=True)
    else:
        print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (render(SHOTS[SHOT], OUT), SHOT, W, H, SPP))
