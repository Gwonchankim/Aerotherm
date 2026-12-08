"""AeroTherm "five positions" stills: where the board goes, from between the cells to the ESS container wall.

  blender -b --factory-startup --python scene_scope.py -- <shot> <out> <width> <height> <samples> [key=value ...]
  shots: cell | module | pack | rack | container    one still, written to <out>
         all                                        the five stills, written to the folder <out> as <shot>.png
  keys:  dist=m  lens=mm  target=x,y,z              override the shot's framing, for trying one out

Concept images for the first card of the Applications page, made as a set: the lights, floor shadow and matte white
board of scene.py and scene_apps.py, and one camera direction for all five. In each picture most boards are in place
and one is shown on its way in, so it reads as a part of its own. Sizes are plausible, not product data, and the
board is drawn thicker than a real one wherever the subject is drawn small.
cell       six prismatic cells of scene.py; three boards are in, two are coming down
module     three modules of twelve cells at 1:2.5; a board stands in one gap and hovers over the other
pack       a pack tray with twelve modules at about 1:4: lining on the floor and the side walls, and the cover turned
           up behind it to show the lining on its inner face
rack       three ESS racks of six modules: a sheet on each module, a panel between the racks; one sheet and one panel
           are drawn part-way out
container  the 20 ft container of scene_apps.py with the last wall panel still above its place
The transparent stills go through post.py (page colour) and design-claude/source/scope_renders.py (web sizes).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import scene as S
import scene_apps as A

AZ, EL = math.radians(32), math.radians(24)          # the camera stands front left of every subject, looking down


def view(target, dist, lens):
    cam = (target[0] - dist * math.sin(AZ) * math.cos(EL), target[1] - dist * math.cos(AZ) * math.cos(EL), target[2] + dist * math.sin(EL))
    return dict(cam=cam, target=target, lens=lens)


def cyl(name, radius, depth, loc, rot, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    md = o.modifiers.new('bevel', 'BEVEL'); md.width = radius * 0.18; md.segments = 2; md.limit_method = 'ANGLE'
    for pl in o.data.polygons: pl.use_smooth = True
    return o


# ---------- a module of prismatic cells, used by "module" and "pack" ----------
NC = 12                                               # cells in a module


def module_size(K):
    """Length along the stack, width and height (to the top of the busbars) of a module drawn at scale K."""
    s = K / 0.40
    pitch = 0.0265 * K + 0.0005 * s
    return NC * pitch - 0.0005 * s + 2 * 0.0045 * s, 0.148 * K + 2 * 0.0011 * s, 0.091 * K + 0.0036 * s


def module_materials():
    mat, grain = A.mat, A.grain
    return dict(
        cell=mat('cell film', **{'Base Color': A.CELL_BLUE, 'Roughness': 0.36, 'Coat Weight': 0.3, 'Coat Roughness': 0.2}),
        lid=grain(mat('cell lid', **{'Base Color': (0.56, 0.58, 0.61, 1), 'Metallic': 1.0, 'Roughness': 0.46}), 900, 0.06, 0.00003, (1, 14, 1)),
        bus=mat('busbar', **{'Base Color': (0.80, 0.81, 0.83, 1), 'Metallic': 1.0, 'Roughness': 0.28}),
        plate=grain(mat('end plate', **{'Base Color': (0.085, 0.105, 0.135, 1), 'Metallic': 0.75, 'Roughness': 0.42,
                                        'Coat Weight': 0.2, 'Coat Roughness': 0.3}), 1600, 0.06, 0.00002),
        strap=mat('strap', **{'Base Color': A.srgb('#16304B'), 'Metallic': 0.3, 'Roughness': 0.42, 'Coat Weight': 0.3, 'Coat Roughness': 0.3}),
        plastic=mat('harness', **{'Base Color': (0.028, 0.03, 0.034, 1), 'Roughness': 0.55}),
        bolt=mat('bolt', **{'Base Color': (0.62, 0.63, 0.65, 1), 'Metallic': 1.0, 'Roughness': 0.35}))


def module(tag, origin, K, m, along='y', fine=True):
    """A module with the centre of its base at origin; the cells stack along `along`. fine=False leaves out what a
    small drawing cannot show (single terminals and busbars, ribs, bolts) and the metal lids, so the module is blue
    from above too and stands out from the white lining around it."""
    s = K / 0.40
    ct, cw, ch = 0.0265 * K, 0.148 * K, 0.091 * K        # cell thickness (stack axis), width, height
    spacer = 0.0005 * s; pitch = ct + spacer; stack = NC * pitch - spacer
    end, side = 0.0045 * s, 0.0011 * s
    lid, term, bus = 0.0006 * s, 0.0018 * s, 0.0012 * s
    ox, oy, z0 = origin
    top = ch + lid

    def put(name, size, loc, mt, bevel, seg=3):
        """size and loc in the module's own frame: x across the cells, y along the stack."""
        (sx, sy, sz), (lx, ly, lz) = size, loc
        if along == 'x': size, loc = (sy, sx, sz), (ox + ly, oy + lx, z0 + lz)
        else: loc = (ox + lx, oy + ly, z0 + lz)
        return A.box(f'{tag}.{name}', size, loc, mt, bevel * s, seg)

    ys = [-stack / 2 + ct / 2 + i * pitch for i in range(NC)]
    for i, y in enumerate(ys):
        put(f'cell{i}', (cw, ct, ch), (0, y, ch / 2), m['cell'], 0.0010, 4 if fine else 2)
        if fine:
            put(f'lid{i}', (cw - 0.0012 * s, ct - 0.0010 * s, lid), (0, y, ch + lid / 2), m['lid'], 0.0002, 2)
            for e in (-1, 1):
                put(f'term{i}{e}', (0.0080 * s, ct * 0.60, term), (e * cw * 0.33, y, top + term / 2), m['bus'], 0.0003, 2)
    if fine:
        # busbars: cell pairs on one side, the pairs between them on the other, so the twelve cells are one series string
        for e, first in ((-1, 0), (1, 1)):
            for i in range(first, NC - 1, 2):
                put(f'bus{e}{i}', (0.0098 * s, pitch + ct * 0.66, bus), (e * cw * 0.33, ys[i] + pitch / 2, top + term + bus / 2), m['bus'], 0.0003)
        for i in (0, NC - 1):                               # the two cells whose terminal on this side is the module's own
            put(f'post{i}', (0.0100 * s, ct * 0.80, 0.0030 * s), (cw * 0.33, ys[i], top + term + 0.0015 * s), m['plastic'], 0.0005)
            if along == 'y':
                cyl(f'{tag}.postbolt{i}', 0.0014 * s, 0.0008 * s, (ox + cw * 0.33, oy + ys[i], z0 + top + term + 0.0033 * s), (0, 0, 0), m['bolt'])
    else:
        for e in (-1, 1):
            put(f'bus{e}', (0.0098 * s, stack - ct * 0.3, term + bus), (e * cw * 0.33, 0, top + (term + bus) / 2), m['bus'], 0.0004)
    # sensing harness along the middle, with its connector at one end
    put('harness', (0.0105 * s, stack - 0.006 * s, 0.0024 * s), (0, 0, top + 0.0012 * s), m['plastic'], 0.0006)
    put('connector', (0.0150 * s, 0.0085 * s, 0.0042 * s), (0, -stack / 2 + 0.0075 * s, top + 0.0021 * s), m['plastic'], 0.0007)
    # end plates, with two ribs and four bolts on the outer face
    for e in (-1, 1):
        put(f'end{e}', (cw + 2 * side, end, ch + 0.0020 * s), (0, e * (stack / 2 + end / 2), (ch + 0.0020 * s) / 2), m['plate'], 0.0008, 4)
        if not fine: continue
        yo = e * (stack / 2 + end + 0.0004 * s)
        for k, zf in enumerate((0.34, 0.66)):
            put(f'rib{e}{k}', (cw + 2 * side - 0.016 * s, 0.0010 * s, 0.0056 * s), (0, yo, ch * zf), m['plate'], 0.0004)
        if along == 'y':
            for sx in (-1, 1):
                for zf in (0.14, 0.86):
                    cyl(f'{tag}.bolt{e}{sx}{zf}', 0.0016 * s, 0.0010 * s, (ox + sx * (cw / 2 + side - 0.0048 * s), oy + yo, z0 + ch * zf),
                        (math.pi / 2, 0, 0), m['bolt'])
    # two straps on each long side; the blue cell wrap shows between them
    for e in (-1, 1):
        for k, zf in enumerate((0.26, 0.74)):
            put(f'strap{e}{k}', (side, stack + 2 * end, ch * 0.17), (e * (cw / 2 + side / 2), 0, ch * zf), m['strap'], 0.0003, 2)


# ---------- between modules ----------
def build_module(p):
    K = 0.40
    ml, mw, mh = module_size(K)
    base = 0.004                                        # tray plate
    bt, clear = 0.0030, 0.0022                          # board thickness (drawn thick) and the air each side of it
    step = mw + bt + 2 * clear
    m = module_materials()
    m_tray = A.grain(A.mat('tray', **{'Base Color': (0.14, 0.15, 0.165, 1), 'Metallic': 0.7, 'Roughness': 0.5,
                                      'Coat Weight': 0.15, 'Coat Roughness': 0.35}), 3000, 0.08, 0.00002)
    A.box('tray', (3 * mw + 2 * (step - mw) + 0.030, ml + 0.030, base), (0, 0, base / 2), m_tray, 0.0012)
    for n in range(3):
        module(f'module{n}', ((n - 1) * step, 0, base), K, m)
    bh = mh + 0.0026                                    # a little proud of the busbars
    m_board = A.board_material()
    for j, lift in enumerate(p['lifts']):
        A.box(f'board{j}', (bt, ml + 0.004, bh), ((j - 0.5) * step, 0, base + bh / 2 + lift), m_board, 0.0005, 3)
    return (0, 0, mh * 0.5)


# ---------- pack ----------
def build_pack(p):
    K = 0.24
    ml, mw, mh = module_size(K)
    cols, rows, gx, gy, margin = 3, 4, 0.0060, 0.0050, 0.0075
    in_w = cols * ml + (cols - 1) * gx + 2 * margin
    in_d = rows * mw + (rows - 1) * gy + 2 * margin
    wall, floor_t, in_h = 0.0036, 0.0030, 0.0345
    lin = 0.0020                                        # lining thickness, drawn thick so it reads
    out_w, out_d = in_w + 2 * wall, in_d + 2 * wall
    top = floor_t + in_h
    m_shell = A.grain(A.mat('pack shell', **{'Base Color': A.srgb('#1F4468'), 'Metallic': 0.25, 'Roughness': 0.42,
                                             'Coat Weight': 0.35, 'Coat Roughness': 0.25}), 900, 0.05, 0.00004)
    m_beam = A.mat('cross member', **{'Base Color': A.srgb('#16304B'), 'Metallic': 0.3, 'Roughness': 0.45, 'Coat Weight': 0.3, 'Coat Roughness': 0.3})
    m_dark = A.mat('connector', **{'Base Color': (0.028, 0.03, 0.034, 1), 'Roughness': 0.55})
    m_board = A.board_material()
    box = A.box

    box('tray.floor', (out_w, out_d, floor_t), (0, 0, floor_t / 2), m_shell, 0.0010)
    for e in (-1, 1):
        box(f'tray.wall.y{e}', (out_w, wall, in_h), (0, e * (in_d / 2 + wall / 2), floor_t + in_h / 2), m_shell, 0.0009)
        box(f'tray.wall.x{e}', (wall, in_d, in_h), (e * (in_w / 2 + wall / 2), 0, floor_t + in_h / 2), m_shell, 0.0009)
        for k in (-1, 0, 1):                                # mounting lugs along both long sides
            box(f'tray.lug{e}{k}', (0.016, 0.0065, 0.0045), (k * out_w * 0.34, e * (out_d / 2 + 0.0030), 0.0045 / 2), m_shell, 0.0010)
    box('tray.hv', (0.0070, 0.030, 0.014), (-(out_w / 2 + 0.0033), -out_d * 0.18, floor_t + 0.016), m_dark, 0.0012)   # connector block on the end wall

    # lining: the floor and the inside of all four walls
    lh = in_h - lin - 0.0030                            # the wall lining stops short of the rim
    box('lining.floor', (in_w - 0.0006, in_d - 0.0006, lin), (0, 0, floor_t + lin / 2), m_board, 0.0003, 2)
    for e in (-1, 1):
        box(f'lining.wall.y{e}', (in_w - 0.0008, lin, lh), (0, e * (in_d / 2 - lin / 2 - 0.0002), floor_t + lin + lh / 2), m_board, 0.0004, 2)
        box(f'lining.wall.x{e}', (lin, in_d - 2 * lin - 0.0010, lh), (e * (in_w / 2 - lin / 2 - 0.0002), 0, floor_t + lin + lh / 2), m_board, 0.0004, 2)

    z0 = floor_t + lin
    m = module_materials()
    for c in range(cols):
        for r in range(rows):
            module(f'module{c}{r}', ((c - (cols - 1) / 2) * (ml + gx), (r - (rows - 1) / 2) * (mw + gy), z0), K, m, along='x', fine=False)
    for r in range(rows - 1):                           # cross members between the rows
        box(f'beam{r}', (in_w - 2 * lin - 0.003, 0.0022, mh * 0.72), (0, (r - (rows - 2) / 2) * (mw + gy), z0 + mh * 0.36), m_beam, 0.0005, 2)

    # the cover, taken off and turned up behind the tray so the lining on its inner face shows
    ct_ = 0.0030
    parts = [box('cover.panel', (out_w + 0.006, out_d + 0.006, ct_), (0, 0, top + ct_ / 2), m_shell, 0.0012),
             box('cover.lining', (in_w - 0.006, in_d - 0.006, lin), (0, 0, top - lin / 2), m_board, 0.0005, 3)]
    for k in (-1, 1):                                   # two pressed ribs on the outer face
        parts.append(box(f'cover.rib{k}', (out_w * 0.36, out_d * 0.62, 0.0016), (k * out_w * 0.22, 0, top + ct_ + 0.0006), m_shell, 0.0012))
    hinge = bpy.data.objects.new('cover.axis', None)
    hinge.location = (0, out_d / 2 + 0.003, top + ct_ / 2)
    bpy.context.scene.collection.objects.link(hinge)
    bpy.context.view_layer.update()
    for o in parts:
        o.parent = hinge; o.matrix_parent_inverse = hinge.matrix_world.inverted()
    hinge.rotation_euler = (-math.radians(p['open']), 0, 0)
    hinge.location = (0, out_d / 2 + 0.003 + p['back'], top + ct_ / 2 + p['up'])
    return (0, 0, in_h * 0.6)


# ---------- ESS rack ----------
def build_rack(p):
    RW, RD = 0.070, 0.076                               # rack width (x) and depth (y)
    NM, MH, PITCH = 6, 0.0185, 0.0228                   # battery modules in a rack, their height and their spacing
    base, ctrl, cap, post = 0.0070, 0.0130, 0.0030, 0.0042
    RH = base + 0.002 + NM * PITCH + ctrl + 0.002 + cap
    pt = 0.0030                                         # panel between racks, drawn thick
    step = RW + pt + 2 * 0.0024
    st = 0.0016                                         # sheet between modules, drawn thick
    m_frame = A.mat('rack frame', **{'Base Color': A.srgb('#16304B'), 'Metallic': 0.3, 'Roughness': 0.45, 'Coat Weight': 0.3, 'Coat Roughness': 0.3})
    m_body = A.mat('module case', **{'Base Color': (0.055, 0.06, 0.068, 1), 'Metallic': 0.3, 'Roughness': 0.5})
    m_front = A.mat('module front', **{'Base Color': A.CELL_BLUE, 'Roughness': 0.36, 'Coat Weight': 0.3, 'Coat Roughness': 0.2})
    m_ctrl = A.mat('control front', **{'Base Color': (0.60, 0.63, 0.66, 1), 'Metallic': 0.9, 'Roughness': 0.40})
    m_dark = A.mat('handle', **{'Base Color': (0.028, 0.03, 0.034, 1), 'Roughness': 0.5})
    m_metal = A.mat('terminal', **{'Base Color': (0.80, 0.81, 0.83, 1), 'Metallic': 1.0, 'Roughness': 0.28})
    m_board = A.board_material()
    box = A.box
    mw_, md_ = RW - 2 * post - 0.0024, RD - 0.0060      # a module is a drawer between the posts
    yf = -md_ / 2 + 0.0010                              # front face of the modules

    for n in range(3):
        rx = (n - 1) * step
        tag = f'rack{n}'
        box(f'{tag}.base', (RW, RD, base), (rx, 0, base / 2), m_frame, 0.0009)
        box(f'{tag}.cap', (RW, RD, cap), (rx, 0, RH - cap / 2), m_frame, 0.0009)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(f'{tag}.post{sx}{sy}', (post, post, RH - base - cap), (rx + sx * (RW / 2 - post / 2), sy * (RD / 2 - post / 2), base + (RH - base - cap) / 2), m_frame, 0.0007)
        for r in range(NM):
            z = base + 0.002 + r * PITCH
            box(f'{tag}.mod{r}', (mw_, md_, MH), (rx, 0.0010, z + MH / 2), m_body, 0.0008)
            box(f'{tag}.mod{r}.front', (mw_ - 0.0012, 0.0014, MH - 0.0014), (rx, yf - 0.0005, z + MH / 2), m_front, 0.0004, 2)
            for sx in (-1, 1):
                box(f'{tag}.mod{r}.handle{sx}', (0.0026, 0.0026, MH * 0.52), (rx + sx * mw_ * 0.40, yf - 0.0022, z + MH / 2), m_dark, 0.0007, 3)
                box(f'{tag}.mod{r}.term{sx}', (0.0040, 0.0016, 0.0040), (rx + sx * mw_ * 0.10, yf - 0.0016, z + MH * 0.55), m_dark if sx < 0 else m_metal, 0.0006, 3)
                box(f'{tag}.mod{r}.rail{sx}', (0.0012, md_, 0.0016), (rx + sx * (mw_ / 2 + 0.0008), 0.0010, z - 0.0002), m_frame, 0.0003, 2)
            slide = p['sheet'] if (n, r) == (0, 3) else 0.0   # one sheet is drawn part-way out of the nearest rack
            box(f'{tag}.sheet{r}', (mw_, md_, st), (rx, 0.0010 - slide, z + MH + 0.0003 + st / 2), m_board, 0.0003, 2)
        zc = base + 0.002 + NM * PITCH
        box(f'{tag}.ctrl', (mw_, md_, ctrl - 0.0020), (rx, 0.0010, zc + (ctrl - 0.0020) / 2), m_body, 0.0008)
        box(f'{tag}.ctrl.front', (mw_ - 0.0012, 0.0014, ctrl - 0.0034), (rx, yf - 0.0005, zc + (ctrl - 0.0020) / 2), m_ctrl, 0.0004, 2)
        box(f'{tag}.ctrl.switch', (0.0090, 0.0020, 0.0052), (rx - mw_ * 0.26, yf - 0.0018, zc + (ctrl - 0.0020) / 2), m_dark, 0.0008, 3)
    ph = RH - 0.0040
    for j in range(2):
        slide = p['panel'] if j == 1 else 0.0           # and one panel part-way out from between two racks
        box(f'panel{j}', (pt, RD - 0.0020, ph), ((j - 0.5) * step, -slide, 0.0012 + ph / 2), m_board, 0.0005, 3)
    return (0, 0, RH * 0.5)


# ---------- the five stills ----------
def still_cell(p, out):
    S.N = 6                                             # one more cell than the hero, for a wider picture
    q = dict(gap=0.012, lifts=[0.0, 0.0, 0.0, 0.030, 0.082], tilts=[0.0] * 5, heat=0.0, module=False)
    q.update(view(p.get('target', (0.004, 0.0, 0.078)), p.get('dist', 0.98), p.get('lens', 82)))
    return S.render(q, out)


def still(build, q, target, dist, lens):
    def run(p, out):
        q.update(view(p.get('target', target), p.get('dist', dist), p.get('lens', lens)))
        return A.render(build, q, out)
    return run


STILLS = {
    'cell': still_cell,
    'module': still(build_module, dict(lifts=(0.0, 0.050)), (0.0, -0.005, 0.034), 0.83, 80),
    'pack': still(build_pack, dict(open=100, up=0.010, back=0.006), (0.0, 0.020, 0.098), 1.05, 62),
    'rack': still(build_rack, dict(sheet=0.034, panel=0.040), (0.0, -0.012, 0.078), 1.00, 94),
    'container': still(A.build_container, dict(lifts=[0.0, 0.0, 0.0, 0.0, 0.014, 0.042]), (0.0, -0.010, 0.070), 1.05, 82),
}

if __name__ == '__main__':
    shot, out = A.ARGS[0], A.ARGS[1]
    p = {}
    for arg in A.ARGS[5:]:
        key, value = arg.split('=', 1)
        p[key] = tuple(float(v) for v in value.split(',')) if ',' in value else float(value)
    if shot == 'all': os.makedirs(out, exist_ok=True)
    for name in (STILLS if shot == 'all' else [shot]):
        path = os.path.join(out, name + '.png') if shot == 'all' else out
        print('RENDER_SECONDS %.1f  %s %dx%d %dspp' % (STILLS[name](p, path), name, A.W, A.H, A.SPP), flush=True)
