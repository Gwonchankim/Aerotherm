"""AeroTherm Company page, R&D section: four small stills in the look of the application renders.

  blender -b --factory-startup --python scene_rd.py -- <shot> <out> <width> <height> <samples>
  shots: research | thermal | patent | cert      one transparent still, written to <out> (run post.py on it)

They stand where line icons stood and show at about 100 px across, so each is one bold object and carries no text.
research  a conical flask with a blue liquid and a few particles rising in it, and a cut piece of the white
          material beside it
thermal   the 600 °C hot-plate test: a specimen on a glowing plate, a thermocouple taped to its far face
patent    a document: the arrangement drawn at the top (hot cell, AeroTherm, protected cell), lines of text as
          plain bars, and a seal with two ribbons
cert      a shield with a check mark
All four are concept pictures, not photographs of equipment, of a granted patent or of a certificate.

The lights, floor shadow and matte white material come from scene_apps.py. The flask is not refracting glass: a
film-transparent render cannot carry a tint through glass, so its wall is a transparent shader mixed with a
mirror by the viewing angle, which keeps the page colour behind it and still gives it an edge and highlights.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import scene_apps as A

BLUE = A.srgb('#438CCB')
BLUE_LIGHT = A.srgb('#7DB6E6')
NAVY = A.srgb('#1D4E86')
PALE = A.srgb('#C9D8E4')
LINE = A.srgb('#B4C3CF')
PAPER = A.srgb('#F7F9FA')
FOLDER = A.srgb('#A9C0D4')
# the hot colour: under this view transform a lighter base or a stronger glow washes out to peach
HOT = dict(base=(0.80, 0.09, 0.02, 1), glow=(1.0, 0.13, 0.015, 1), strength=1.05)


def view(target, dist, az, el, lens, **kw):
    """Camera on a sphere around the target: az in degrees from straight ahead (negative = from the left), el up."""
    a, e = math.radians(az), math.radians(el)
    cam = (target[0] + dist * math.sin(a) * math.cos(e), target[1] - dist * math.cos(a) * math.cos(e), target[2] + dist * math.sin(e))
    return dict(cam=cam, target=target, lens=lens, **kw)


# ---------- helpers ----------
def link(name, data):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o); return o


def sphere(name, r, loc, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=40, ring_count=20); o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def cylinder(name, r, depth, loc, m, rot=(0, 0, 0), bevel=0.0008):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=64, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
        o.modifiers.new('normals', 'WEIGHTED_NORMAL').keep_sharp = True
    o.data.materials.append(m)
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def lathe(name, profile, m, wall=0.0):
    """A solid of revolution about z from (r, z) points; `wall` gives an open shell that thickness, inward."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(r, 0, z) for r, z in profile], [(i, i + 1) for i in range(len(profile) - 1)], [])
    o = link(name, me)
    sm = o.modifiers.new('screw', 'SCREW'); sm.axis = 'Z'; sm.steps = 96; sm.render_steps = 96
    sm.use_merge_vertices = True; sm.use_smooth_shade = True; sm.use_normal_calculate = True
    if wall:
        sd = o.modifiers.new('solid', 'SOLIDIFY'); sd.thickness = wall; sd.offset = -1
    me.materials.append(m)
    return o


def plate(name, pts, depth, m, y=0.0, bevel=0.0012):
    """A flat shape standing in the xz plane. pts are (x, z), counter-clockwise as the camera sees them; the front
    face is at y and the shape is `depth` thick, away from the camera."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x, z in pts], [], [list(range(len(pts)))]); me.update()
    o = link(name, me)
    sd = o.modifiers.new('solid', 'SOLIDIFY'); sd.thickness = depth; sd.offset = -1
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(50)
    me.materials.append(m)
    return o


def tube(name, pts, r, m, smooth=False):
    """A round wire through 3D points; smooth=True bends it through them instead of joining them with straight runs."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    cu.use_fill_caps = True; cu.resolution_u = 24
    sp = cu.splines.new('NURBS' if smooth else 'POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    if smooth: sp.use_endpoint_u = True; sp.order_u = 4
    cu.materials.append(m)
    return link(name, cu)


def glass():
    m = bpy.data.materials.new('glass'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mirror = nt.nodes.new('ShaderNodeBsdfPrincipled')
    mirror.inputs['Base Color'].default_value = (0.80, 0.90, 1.0, 1); mirror.inputs['Metallic'].default_value = 1.0
    mirror.inputs['Roughness'].default_value = 0.07
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.42
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.10; mr.inputs['To Max'].default_value = 0.80
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(mirror.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def lean(angle, yaw, lift=0.0):
    """Tip everything built so far back by `angle` about the x axis through the origin, then turn it by `yaw`."""
    root = bpy.data.objects.new('root', None); bpy.context.scene.collection.objects.link(root)
    for o in list(bpy.context.scene.collection.objects):
        if o is not root and o.parent is None: o.parent = root
    root.rotation_euler = (-math.radians(angle), 0, math.radians(yaw)); root.location = (0, 0, lift)


def arc(cx, cz, r, a0, a1, n=10):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------- research: a conical flask ----------
FR, FC, FTH, FN, FF, FTOP = 0.055, 0.008, 22.0, 0.016, 0.020, 0.150     # base radius, corner radius, wall angle, neck radius, fillet, height
FWALL, FGAP, FLEVEL = 0.0026, 0.0034, 0.050                             # glass thickness, liquid's distance from the outer surface, liquid level


def flask_wall(inset=0.0):
    """Where the straight cone wall starts, and its direction, for the outer surface moved inward by `inset`."""
    t = math.radians(FTH)
    p0 = (FR - FC + (FC - inset) * math.cos(t), FC + (FC - inset) * math.sin(t))
    return p0, (-math.sin(t), math.cos(t))


def build_research(p=None):
    t = math.radians(FTH)
    p0, d = flask_wall()
    # the fillet between the cone and the neck: its centre lies outside the glass, FF from both
    zc = p0[1] + (FF - (FN + FF - p0[0]) * math.cos(t)) / math.sin(t)
    outer = ([(0, 0)] + arc(FR - FC, FC, FC, -90, FTH) + arc(FN + FF, zc, FF, 180 + FTH, 180)
             + [(FN, FTOP - 0.004)] + arc(FN + 0.004, FTOP - 0.004, 0.004, 180, 100, 6))
    lathe('flask', outer, glass(), FWALL)

    q0, _ = flask_wall(FGAP)
    s = (FLEVEL - q0[1]) / d[1]
    liquid = [(0, FGAP)] + arc(FR - FC, FC, FC - FGAP, -90, FTH) + [(q0[0] + s * d[0], FLEVEL), (0, FLEVEL)]
    lathe('liquid', liquid, A.mat('liquid', **{'Base Color': BLUE, 'Roughness': 0.12, 'Coat Weight': 0.4}))

    # light blue, not white: white particles and a white piece are lost against the page colour
    dot = A.mat('particle', **{'Base Color': BLUE_LIGHT, 'Roughness': 0.5})
    for i, (r, loc) in enumerate(((0.0078, (-0.010, 0.000, 0.066)), (0.0060, (0.007, -0.004, 0.090)),
                                  (0.0046, (-0.002, 0.002, 0.117)), (0.0052, (0.006, 0.000, 0.172)))):
        sphere('particle %d' % i, r, loc, dot)

    cut = A.grain(A.mat('piece', **{'Base Color': PALE, 'Roughness': 0.9, 'Sheen Weight': 0.35, 'Sheen Roughness': 0.6}), 2400, 0.30, 0.00005)
    piece = A.box('piece', (0.058, 0.042, 0.026), (0.092, -0.040, 0.013), cut, bevel=0.0012)
    piece.rotation_euler = (0, 0, math.radians(-16))
    return (0.034, -0.012, 0.080)


# ---------- thermal: the hot-plate test ----------
def build_thermal(p=None):
    body = A.mat('heater body', **{'Base Color': (0.060, 0.068, 0.078, 1), 'Metallic': 0.55, 'Roughness': 0.48})
    A.box('body', (0.190, 0.190, 0.040), (0, 0, 0.020), body, bevel=0.004)
    hot = A.mat('hot plate', **{'Base Color': HOT['base'], 'Emission Color': HOT['glow'], 'Emission Strength': HOT['strength'], 'Roughness': 0.5})
    A.box('plate', (0.166, 0.166, 0.010), (0, 0, 0.045), hot, bevel=0.0015)
    A.box('specimen', (0.112, 0.112, 0.016), (0, 0, 0.058), A.board_material(), bevel=0.0010)
    tape = A.mat('tape', **{'Base Color': A.srgb('#D9A53E'), 'Roughness': 0.28})
    A.box('tape', (0.030, 0.015, 0.0006), (0.000, 0.000, 0.0663), tape, bevel=0)
    wire = A.mat('wire', **{'Base Color': (0.10, 0.20, 0.36, 1), 'Roughness': 0.45})
    tube('thermocouple', [(-0.006, 0.000, 0.0672), (0.030, 0.004, 0.0685), (0.075, 0.020, 0.105), (0.118, 0.040, 0.100),
                          (0.150, 0.058, 0.040), (0.168, 0.070, 0.0016), (0.215, 0.085, 0.0016)], 0.0016, wire, smooth=True)
    knob = A.mat('knob', **{'Base Color': (0.72, 0.75, 0.78, 1), 'Metallic': 0.8, 'Roughness': 0.35})
    cylinder('knob', 0.013, 0.010, (0.052, -0.099, 0.020), knob, rot=(math.radians(90), 0, 0))
    sphere('lamp', 0.0042, (-0.060, -0.0955, 0.020), A.mat('lamp', **{'Base Color': HOT['base'], 'Emission Color': HOT['glow'], 'Emission Strength': 1.6}))
    return (0.012, 0.000, 0.040)


# ---------- patent: a document with a seal ----------
def build_patent(p=None):
    # a folder behind the sheet gives the white paper an edge against the page colour
    A.box('folder', (0.164, 0.004, 0.214), (0, 0.006, 0.107), A.mat('folder', **{'Base Color': FOLDER, 'Roughness': 0.6}), bevel=0.0012)
    A.box('sheet', (0.150, 0.004, 0.200), (0, 0.002, 0.107), A.mat('paper', **{'Base Color': PAPER, 'Roughness': 0.85}), bevel=0.0008)
    # the drawing: a hot cell, the insulation, a protected cell
    zf, hf = 0.167, 0.046
    A.box('hot cell', (0.030, 0.003, hf), (-0.023, -0.0015, zf), A.mat('hot cell', **{'Base Color': HOT['base'], 'Emission Color': HOT['glow'], 'Emission Strength': 0.35, 'Roughness': 0.5}), bevel=0.0006)
    A.box('insulation', (0.010, 0.003, hf), (0.000, -0.0015, zf), A.mat('insulation', **{'Base Color': PALE, 'Roughness': 0.8}), bevel=0.0006)
    A.box('cell', (0.030, 0.003, hf), (0.023, -0.0015, zf), A.mat('cell', **{'Base Color': A.CELL_BLUE, 'Roughness': 0.45}), bevel=0.0006)
    bar = A.mat('text bar', **{'Base Color': LINE, 'Roughness': 0.7})
    for i, (w, z) in enumerate(((0.110, 0.125), (0.110, 0.110), (0.110, 0.095), (0.056, 0.080))):
        A.box('line %d' % i, (w, 0.0016, 0.0058), (-0.055 + w / 2, -0.0008, z), bar, bevel=0.0004)
    # the seal: a scalloped disc, a lighter disc on it, two ribbons behind it
    cx, cz, n = 0.043, 0.059, 16
    edge = [(cx + (0.0265 + 0.0022 * math.cos(n * a)) * math.cos(a), cz + (0.0265 + 0.0022 * math.cos(n * a)) * math.sin(a))
            for a in (2 * math.pi * i / 160 for i in range(160))]
    plate('seal', edge, 0.0045, A.mat('seal', **{'Base Color': BLUE, 'Roughness': 0.32, 'Coat Weight': 0.3}), y=-0.0050, bevel=0.0008)
    plate('seal centre', arc(cx, cz, 0.0165, 0, 360, 72)[:-1], 0.0016, A.mat('seal centre', **{'Base Color': BLUE_LIGHT, 'Roughness': 0.35}), y=-0.0064, bevel=0.0005)
    ribbon = A.mat('ribbon', **{'Base Color': NAVY, 'Roughness': 0.5})
    for i, (dx, turn) in enumerate(((-0.010, 15), (0.010, -15))):
        r = A.box('ribbon %d' % i, (0.015, 0.0016, 0.044), (cx + dx, -0.0012, cz - 0.029), ribbon, bevel=0.0004)
        r.rotation_euler = (0, math.radians(turn), 0)
    lean(11, -9, lift=0.001)
    return (0.000, 0.014, 0.104)


# ---------- cert: a shield with a check mark ----------
def shield(scale=1.0, cz=0.107):
    half_w, top, mid, tip = 0.070 * scale, 0.085 * scale, 0.010 * scale, -0.095 * scale
    right = [(half_w * math.cos(u * math.pi / 2) ** 0.8, mid + (tip - mid) * math.sin(u * math.pi / 2) ** 1.15) for u in (i / 28 for i in range(1, 28))]
    pts = [(-half_w, top), (-half_w, mid)] + [(-x, z) for x, z in right] + [(0.0, tip)] + right[::-1] + [(half_w, mid), (half_w, top)]
    return [(x, z + cz) for x, z in pts]


def build_cert(p=None):
    plate('shield', shield(), 0.022, A.mat('shield rim', **{'Base Color': NAVY, 'Roughness': 0.35, 'Coat Weight': 0.4}), y=0.0, bevel=0.0040)
    plate('shield face', shield(0.84, 0.109), 0.0050, A.mat('shield face', **{'Base Color': BLUE, 'Roughness': 0.38, 'Coat Weight': 0.3}), y=-0.0050, bevel=0.0016)
    white = A.mat('check', **{'Base Color': A.srgb('#F4F7FA'), 'Roughness': 0.5})
    yk, r = -0.0125, 0.0080
    check = [(-0.031, yk, 0.108), (-0.010, yk, 0.083), (0.035, yk, 0.141)]
    # two straight strokes with a ball at each end: one wire bent through the corner would thin out there
    for i in (0, 1): tube('check stroke %d' % i, check[i:i + 2], r, white)
    for i, c in enumerate(check): sphere('check end %d' % i, r, c, white)
    lean(7, -11, lift=0.0)
    return (0.000, 0.010, 0.100)


SHOTS = {
    'research': (build_research, view((0.034, -0.012, 0.080), 1.0, -20, 14, 146, fstop=16)),
    'thermal': (build_thermal, view((0.012, 0.000, 0.040), 1.0, -30, 26, 112, fstop=16)),
    'patent': (build_patent, view((0.000, 0.014, 0.104), 1.0, -20, 13, 132, fstop=16)),
    'cert': (build_cert, view((0.000, 0.010, 0.100), 1.0, -18, 12, 148, fstop=16)),
}

if __name__ == '__main__':
    build, p = SHOTS[A.SHOT]
    print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (A.render(build, p, A.OUT), A.SHOT, A.W, A.H, A.SPP))
