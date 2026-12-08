"""AeroTherm application clips: the sheet between pouch cells, and the panels in an ESS container wall.

  blender -b --factory-startup --python scene_apps.py -- <shot> <out> <width> <height> <samples> [fps [first last]]
  shots: pouch | container             one still, written to <out>; a sixth argument gives the moment in seconds
                                       (the end state by default)
         pouch-anim | container-anim   transparent frames f0001.png ... in the folder <out> (run post.py, then encode)

Both are concept images, like scene.py, and use its look: the same lights, floor shadow and matte white board.
pouch      eight pouch cells stand on a cooling plate; seven sheets come down between them one by one, then the
           stack closes up. Cell size is plausible, not product data: 11.5 x 200 x 95 mm.
container  a 20 ft ESS container at 1:20 with the roof off. Its walls are drawn as three layers: corrugated outer
           skin, AeroTherm panel, inner liner. On the near wall the skin is cut away over most of the length, and
           six panels come down against the liner one by one. The wall is drawn thicker than a real one so the
           layers read; the build-up is an illustration, not a specified construction.
"""
import bpy, math, os, sys, time
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SHOT, OUT, W, H, SPP = ARGS[0], ARGS[1], int(ARGS[2]), int(ARGS[3]), int(ARGS[4])


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1,)


BOARD_COLOR = srgb('#EEF2F5')           # the same matte white as the boards in scene.py
CELL_BLUE = (0.047, 0.205, 0.50, 1)
KEY = (0.50, -0.58, 0.75)
clamp = lambda v: max(0.0, min(1.0, v))
ss = lambda v: (lambda u: u * u * (3 - 2 * u))(clamp(v))            # smoothstep
ease_out = lambda v: 1 - (1 - clamp(v)) ** 3
lerp = lambda a, b, u: a + (b - a) * u
lerp3 = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))


# ---------- helpers ----------
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m


def grain(m, scale, strength, distance, stretch=(1, 1, 1)):
    """A fine noise bump, so no surface is a perfect mirror or a flat fill."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4.0
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = distance
    nt.links.new(co.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def board_material():
    return grain(mat('aerotherm board', **{'Base Color': BOARD_COLOR, 'Roughness': 0.92, 'Sheen Weight': 0.35, 'Sheen Roughness': 0.6,
                                           'Subsurface Weight': 0.15, 'Subsurface Radius': (0.5, 0.6, 0.7), 'Subsurface Scale': 0.0006}),
                 2400, 0.30, 0.00005)


def box(name, size, loc, m, bevel=0.0006, segments=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = segments; md.limit_method = 'ANGLE'
        wn = o.modifiers.new('normals', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    o.data.materials.append(m)
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def stage(p, centre):
    """Render settings, shadow-catcher floor, the studio lights of scene.py, world and camera."""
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

    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); floor = bpy.context.object
    floor.data.materials.append(mat('floor', **{'Base Color': (0.9, 0.92, 0.94, 1), 'Roughness': 0.55})); floor.is_shadow_catcher = True

    def area(name, loc, size, power, color=(1, 1, 1), size_y=None):
        bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name
        l.data.shape = 'RECTANGLE'; l.data.size = size; l.data.size_y = size_y or size; l.data.energy = power; l.data.color = color
        d = Vector(centre) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l
    k = p.get('light', 1.0)
    area('key', KEY, 0.9, 17 * k)
    area('fill', (-0.70, -0.45, 0.35), 0.8, 4.2 * k, (0.90, 0.95, 1.0))
    area('rim', (0.25, 0.75, 0.55), 0.45, 9 * k, (0.95, 0.97, 1.0)).visible_glossy = False
    area('top', (0.0, 0.18, 0.95), 0.9, 3.6 * k, (1, 1, 1), 0.35)
    wd = bpy.data.worlds.new('world'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes['Background']; bg.inputs[1].default_value = 0.16
    wt = wd.node_tree; gen = wt.nodes.new('ShaderNodeTexCoord'); sz = wt.nodes.new('ShaderNodeSeparateXYZ')
    mr = wt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.85
    mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.9
    wt.links.new(gen.outputs['Generated'], sz.inputs[0]); wt.links.new(sz.outputs['Z'], mr.inputs['Value'])
    cm = wt.nodes.new('ShaderNodeMixRGB'); cm.blend_type = 'MULTIPLY'; cm.inputs[0].default_value = 1.0
    cm.inputs[1].default_value = (0.90, 0.93, 0.96, 1); wt.links.new(mr.outputs['Result'], cm.inputs[2])
    wt.links.new(cm.outputs[0], bg.inputs[0])

    bpy.ops.object.camera_add(location=p['cam']); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = p['lens']; cam.data.sensor_width = 36
    tgt = bpy.data.objects.new('target', None); tgt.location = p['target']; sc.collection.objects.link(tgt)
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = p.get('fstop', 16)
    return sc


# ---------- pouch cells ----------
NP = 8                                   # pouch cells in the row
PT, PW, PH = 0.0115, 0.200, 0.095        # cell thickness (x), length (y), height (z)
SEAL = 0.007                             # sealed flange beyond the body at the tab end
TAB = 0.018                              # tab length beyond the flange
BASE = 0.004                             # cooling plate under the stack
SHEET_T, SHEET_W, SHEET_H = 0.0010, PW - 0.004, PH - 0.005
POUCH_DROP = 0.30
POUCH_DURATION = 5.0
POUCH_START = dict(gap=0.0085, cam=(-0.46, -0.84, 0.44), target=(0.004, -0.010, 0.074), lens=76)
POUCH_END = dict(gap=0.0040, cam=(-0.36, -0.78, 0.42), target=(0.002, -0.010, 0.052), lens=88)


def pouch_params(t):
    """0.3-3.1 s: the seven sheets come down one by one; 3.2-4.0 s: the stack closes up; hold to 5 s."""
    land = [ease_out((t - (0.3 + 0.28 * j)) / 1.1) for j in range(NP - 1)]
    u = ss(t / POUCH_DURATION)
    a, b = POUCH_START, POUCH_END
    return dict(gap=lerp(a['gap'], b['gap'], ss((t - 3.2) / 0.8)), lifts=[POUCH_DROP * (1 - v) for v in land],
                tilts=[(1 if j % 2 else -1) * math.radians(8) * (1 - v) ** 2 for j, v in enumerate(land)],
                cam=lerp3(a['cam'], b['cam'], u), target=lerp3(a['target'], b['target'], ss((t - 0.3) / 3.2)), lens=lerp(a['lens'], b['lens'], u))


def build_pouch(p):
    m_pouch = grain(mat('pouch laminate', **{'Base Color': (0.17, 0.27, 0.40, 1), 'Metallic': 0.80, 'Roughness': 0.44}), 180, 0.14, 0.0004)   # a blue-grey laminate, so the white sheets read against it
    m_seal = mat('seal flange', **{'Base Color': (0.22, 0.32, 0.45, 1), 'Metallic': 0.80, 'Roughness': 0.50})
    m_al = mat('tab aluminium', **{'Base Color': (0.80, 0.81, 0.83, 1), 'Metallic': 1.0, 'Roughness': 0.28})
    m_cu = mat('tab copper', **{'Base Color': (0.83, 0.46, 0.28, 1), 'Metallic': 1.0, 'Roughness': 0.30})
    m_film = mat('tab film', **{'Base Color': (0.045, 0.047, 0.05, 1), 'Roughness': 0.5})
    m_plate = grain(mat('cooling plate', **{'Base Color': (0.14, 0.15, 0.165, 1), 'Metallic': 0.7, 'Roughness': 0.5,
                                            'Coat Weight': 0.15, 'Coat Roughness': 0.35}), 3000, 0.08, 0.00002)
    m_board = board_material()
    pitch = PT + p['gap']
    x0 = -pitch * (NP - 1) / 2
    half = pitch * (NP - 1) / 2 + PT / 2
    box('plate', (2 * half + 0.024, PW + 2 * SEAL + 0.020, BASE), (0, 0, BASE / 2), m_plate, 0.0012)
    for i in range(NP):
        x = x0 + i * pitch
        box(f'cell{i}.body', (PT, PW, PH), (x, 0, BASE + PH / 2), m_pouch, 0.0045, 6)
        box(f'cell{i}.flange', (0.0005, PW + 2 * SEAL, PH + 0.003), (x, 0, BASE + (PH + 0.003) / 2), m_seal, 0.0002, 2)
        for k, zf in enumerate((0.30, 0.70)):       # both tabs at the end that faces the camera; alternate cells are turned over for a series string
            box(f'cell{i}.tab{k}', (0.0004, TAB, 0.024), (x, -(PW / 2 + SEAL + TAB / 2 - 0.001), BASE + PH * zf),
                m_cu if (k + i) % 2 else m_al, 0.00012, 2)
            box(f'cell{i}.tabfilm{k}', (0.0008, 0.004, 0.028), (x, -(PW / 2 + SEAL - 0.0005), BASE + PH * zf), m_film, 0.0002, 2)
    for j in range(NP - 1):
        o = box(f'sheet{j}', (SHEET_T, SHEET_W, SHEET_H), (x0 + (j + 0.5) * pitch, 0, BASE + 0.002 + SHEET_H / 2 + p['lifts'][j]),
                m_board, 0.0003, 3)
        o.rotation_euler = (p['tilts'][j], 0, 0)    # in-plane lean only: the sheet never moves toward a cell face
    return (0, 0, PH * 0.5)


# ---------- ESS container wall ----------
S = 0.05                                   # 1:20
CL, CW, CH = 6.06 * S, 2.44 * S, 2.59 * S  # 20 ft container: length (x), width (y), height (z)
F = 0.007                                  # frame member
RAIL = 0.0035                              # top rail and outer skin zone
PANEL_T = 0.004                            # AeroTherm panel in the wall (drawn thick so it reads)
LINER_T = 0.0006
NPAN = 6                                   # panels on the near wall
SKIN_SHARE = 0.30                          # share of the near wall's length that keeps its outer skin
CONT_DROP = 0.17
CONT_DURATION = 5.0
CONT_START = dict(cam=(-0.50, -0.86, 0.56), target=(0.000, -0.010, 0.082), lens=66)
CONT_END = dict(cam=(-0.42, -0.84, 0.52), target=(0.000, -0.010, 0.060), lens=72)


def container_params(t):
    """0.3-3.6 s: the six panels come down against the near wall's liner, left to right; hold to 5 s."""
    land = [ease_out((t - (0.3 + 0.42 * j)) / 1.2) for j in range(NPAN)]
    u = ss(t / CONT_DURATION)
    a, b = CONT_START, CONT_END
    return dict(lifts=[CONT_DROP * (1 - v) for v in land], cam=lerp3(a['cam'], b['cam'], u),
                target=lerp3(a['target'], b['target'], ss((t - 0.3) / 3.4)), lens=lerp(a['lens'], b['lens'], u))


def build_container(p):
    m_skin = grain(mat('painted steel', **{'Base Color': srgb('#1F4468'), 'Metallic': 0.25, 'Roughness': 0.42,
                                           'Coat Weight': 0.35, 'Coat Roughness': 0.25}), 900, 0.05, 0.00004)
    m_frame = mat('frame', **{'Base Color': srgb('#16304B'), 'Metallic': 0.25, 'Roughness': 0.45, 'Coat Weight': 0.3, 'Coat Roughness': 0.3})
    m_liner = grain(mat('inner liner', **{'Base Color': (0.17, 0.20, 0.24, 1), 'Metallic': 0.2, 'Roughness': 0.52}), 60, 0.04, 0.00005, (1, 1, 14))   # dark grey, so the white panels read against it
    m_floor = mat('container floor', **{'Base Color': (0.16, 0.17, 0.19, 1), 'Roughness': 0.7})
    m_rack = mat('rack', **{'Base Color': (0.055, 0.06, 0.068, 1), 'Metallic': 0.3, 'Roughness': 0.5})
    m_module = mat('module front', **{'Base Color': CELL_BLUE, 'Roughness': 0.36, 'Coat Weight': 0.3, 'Coat Roughness': 0.2})
    m_board = board_material()

    wall_h = CH - F - RAIL
    wall_z = F + wall_h / 2
    y_out = CW / 2                                             # outer faces of the long walls are at +-y_out
    # the three layers of a wall, measured inward from its outer face
    d_skin, d_panel, d_liner = RAIL / 2, RAIL + 0.0003 + PANEL_T / 2, RAIL + 0.0006 + PANEL_T + LINER_T / 2

    box('floor', (CL, CW, 0.006), (0, 0, 0.003), m_floor, 0.0006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'post{sx}{sy}', (F, F, CH), (sx * (CL / 2 - F / 2), sy * (CW / 2 - F / 2), CH / 2), m_frame, 0.0007)
        box(f'toprail.end{sx}', (RAIL, CW - 2 * F, RAIL), (sx * (CL / 2 - RAIL / 2), 0, CH - RAIL / 2), m_frame, 0.0005)
    for sy in (-1, 1):
        box(f'toprail{sy}', (CL - 2 * F, RAIL, RAIL), (0, sy * (y_out - RAIL / 2), CH - RAIL / 2), m_frame, 0.0005)
        box(f'botrail{sy}', (CL - 2 * F, F, F), (0, sy * (y_out - F / 2), F / 2), m_frame, 0.0006)

    def corrugated(name, a, b, place):
        """Vertical strips, alternately proud and recessed, from a to b along a wall; place(u, width, depth) gives (size, location)."""
        n = max(1, round((b - a) / 0.0040)); w = (b - a) / n
        for k in range(n):
            size, loc = place(a + (k + 0.5) * w, w * 1.03, 0.0005 if k % 2 else -0.0005)
            box(f'{name}.{k}', size, loc, m_skin, 0.0004, 2)

    span = CL / 2 - F                                            # walls run between the corner posts
    long_wall = lambda sy: (lambda u, w, off: ((w, 0.0016, wall_h), (u, sy * (y_out - d_skin + off), wall_z)))
    end_wall = lambda sx: (lambda u, w, off: ((0.0016, w, wall_h), (sx * (CL / 2 - d_skin + off), u, wall_z)))
    # back wall and both end walls: finished, all three layers
    corrugated('skin.back', -span, span, long_wall(1))
    box('panel.back', (2 * span, PANEL_T, wall_h), (0, y_out - d_panel, wall_z), m_board, 0.0003, 2)
    box('liner.back', (2 * span, LINER_T, wall_h), (0, y_out - d_liner, wall_z), m_liner, 0.0)
    for sx in (-1, 1):
        corrugated(f'skin.end{sx}', -(CW / 2 - F), CW / 2 - F, end_wall(sx))
        box(f'panel.end{sx}', (PANEL_T, CW - 2 * F, wall_h), (sx * (CL / 2 - d_panel), 0, wall_z), m_board, 0.0003, 2)
        box(f'liner.end{sx}', (LINER_T, CW - 2 * F, wall_h), (sx * (CL / 2 - d_liner), 0, wall_z), m_liner, 0.0)
    # near wall: the skin is cut away over most of the length, so the panels show as they come down against the liner
    corrugated('skin.near', -span, -span + 2 * span * SKIN_SHARE, long_wall(-1))
    box('liner.near', (2 * span, LINER_T, wall_h), (0, -(y_out - d_liner), wall_z), m_liner, 0.0)
    pw = 2 * span / NPAN
    for j in range(NPAN):
        box(f'panel.near{j}', (pw - 0.0007, PANEL_T, wall_h - 0.001), (-span + (j + 0.5) * pw, -(y_out - d_panel), wall_z + p['lifts'][j]),
            m_board, 0.0004, 3)

    # battery racks along the back wall, module fronts toward the aisle
    inner = y_out - d_liner - LINER_T / 2
    rw, rd, rh, n_racks = 0.031, 0.034, 0.104, 8
    for i in range(n_racks):
        x = (i - (n_racks - 1) / 2) * (rw + 0.0022)
        y = inner - 0.003 - rd / 2
        box(f'rack{i}', (rw, rd, rh), (x, y, 0.006 + rh / 2), m_rack, 0.0006)
        for r in range(6):
            box(f'rack{i}.module{r}', (rw - 0.005, 0.0012, 0.0125), (x, y - rd / 2 - 0.0004, 0.006 + 0.012 + r * 0.0158), m_module, 0.0004, 2)
    return (0, 0, CH * 0.5)


SCENES = {'pouch': (build_pouch, pouch_params, POUCH_DURATION), 'container': (build_container, container_params, CONT_DURATION)}


def render(build, p, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    centre = build(p)
    sc = stage(p, centre)
    sc.render.filepath = out
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    return time.time() - t0


if __name__ == '__main__':
    name, anim = SHOT.replace('-anim', ''), SHOT.endswith('-anim')
    build, clock, duration = SCENES[name]
    if anim:
        fps = int(ARGS[5]); total = int(round(duration * fps))
        first, last = (int(ARGS[6]), int(ARGS[7])) if len(ARGS) > 7 else (1, total)
        os.makedirs(OUT, exist_ok=True)
        for f in range(first, last + 1):
            path = os.path.join(OUT, 'f%04d.png' % f)
            if os.path.exists(path): continue
            print('FRAME %d/%d %.1fs' % (f, total, render(build, clock((f - 1) / fps), path)), flush=True)
    else:
        t = float(ARGS[5]) if len(ARGS) > 5 else duration      # a still at any moment of the clip; the end state by default
        print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (render(build, clock(t), OUT), SHOT, W, H, SPP))
