# Geometry + material helpers for the 2BHK flat scene.
# Plan coordinates are in feet, as in model.html:
#   x = distance in from the window wall, z = distance from the left (bedroom 2) wall, y = height.
# Blender: X = x, Y = -z, Z = y, in metres.
import bpy, bmesh, math, random
from mathutils import Vector

F = 0.3048
H = 9.5
COL = {}


def P(x, z, y=0.0):
    return Vector((x * F, -z * F, y * F))


def coll(name):
    if name not in COL:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COL[name] = c
    return COL[name]


CUR = {'c': 'main'}


def use(name):
    CUR['c'] = name


# ---------------------------------------------------------------- colours
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h):
    h = h.lstrip('#')
    return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


# ---------------------------------------------------------------- materials
def _principled(m):
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return n
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    nt.links.new(b.outputs[0], out.inputs[0])
    return b


def mk(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m, m.node_tree, _principled(m)


def setin(node, key, val):
    if key in node.inputs:
        try:
            node.inputs[key].default_value = val
        except Exception as e:
            print('setin', key, e)


def _out(nt):
    return [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]


def tc(nt, scale=(1, 1, 1), rot=(0, 0, 0), coord='Object'):
    t = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    mp.inputs['Rotation'].default_value = rot
    nt.links.new(t.outputs[coord], mp.inputs['Vector'])
    return mp.outputs['Vector']


def ramp(nt, fac, stops):
    r = nt.nodes.new('ShaderNodeValToRGB')
    els = r.color_ramp.elements
    els[0].position = stops[0][0]
    els[0].color = stops[0][1]
    els[1].position = stops[-1][0]
    els[1].color = stops[-1][1]
    for p, c in stops[1:-1]:
        e = els.new(p)
        e.color = c
    nt.links.new(fac, r.inputs['Fac'])
    return r.outputs['Color']


def bumpn(nt, height, strength=0.1, dist=0.01, normal=None):
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = dist
    nt.links.new(height, b.inputs['Height'])
    if normal is not None:
        nt.links.new(normal, b.inputs['Normal'])
    return b.outputs['Normal']


def noise(nt, vec, scale=5, detail=4, rough=0.5, dist=0.0):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    if 'Distortion' in n.inputs:
        n.inputs['Distortion'].default_value = dist
    nt.links.new(vec, n.inputs['Vector'])
    return n


def math_(nt, op, a, b=None, v2=0.0):
    m = nt.nodes.new('ShaderNodeMath')
    m.operation = op
    if isinstance(a, (int, float)):
        m.inputs[0].default_value = a
    else:
        nt.links.new(a, m.inputs[0])
    if b is None:
        m.inputs[1].default_value = v2
    elif isinstance(b, (int, float)):
        m.inputs[1].default_value = b
    else:
        nt.links.new(b, m.inputs[1])
    return m.outputs[0]


def mixc(nt, fac, a, b):
    m = nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    if isinstance(fac, (int, float)):
        m.inputs['Factor'].default_value = fac
    else:
        nt.links.new(fac, m.inputs['Factor'])
    for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, tuple):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return m.outputs[2]


def plain(name, col, rough=0.5, metal=0.0, spec=0.5, coat=0.0, sheen=0.0, bump=0.0, bscale=300.0, sss=0.0):
    m, nt, b = mk(name)
    setin(b, 'Base Color', col)
    setin(b, 'Roughness', rough)
    setin(b, 'Metallic', metal)
    setin(b, 'Specular IOR Level', spec)
    setin(b, 'Coat Weight', coat)
    setin(b, 'Sheen Weight', sheen)
    if sss:
        setin(b, 'Subsurface Weight', sss)
    if bump:
        n = noise(nt, tc(nt), bscale, 6)
        nt.links.new(bumpn(nt, n.outputs['Fac'], bump, 0.002), b.inputs['Normal'])
    return m


def brushed(name, col, rough=0.3, aniso_scale=(300, 3, 3)):
    m, nt, b = mk(name)
    setin(b, 'Base Color', col)
    setin(b, 'Metallic', 1.0)
    n = noise(nt, tc(nt, aniso_scale), 1, 2)
    r = math_(nt, 'MULTIPLY_ADD', n.outputs['Fac'], 0.15)
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'ADD'
    nt.links.new(r, m2.inputs[0]); m2.inputs[1].default_value = rough - 0.07
    nt.links.new(m2.outputs[0], b.inputs['Roughness'])
    return m


def wood(name, c1, c2, rough=0.42, scale=28.0, coat=0.1, axis='X', bump=0.03):
    """Ring-grain wood. axis = direction the grain runs (object space)."""
    m, nt, b = mk(name)
    st = {'X': (0.04, 1, 1), 'Y': (1, 0.04, 1), 'Z': (1, 1, 0.04)}[axis]
    v = tc(nt, st)
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'RINGS'
    w.inputs['Scale'].default_value = scale * 2.2
    w.inputs['Distortion'].default_value = 2.5
    w.inputs['Detail'].default_value = 2.0
    w.inputs['Detail Scale'].default_value = 0.8
    w.inputs['Detail Roughness'].default_value = 0.4
    nt.links.new(v, w.inputs['Vector'])
    sv = tc(nt, tuple(x * 3 for x in st))
    streak = noise(nt, sv, 60, 6, 0.6)
    n = noise(nt, v, 5, 3)
    f = math_(nt, 'ADD', math_(nt, 'MULTIPLY', w.outputs['Fac'], 0.35),
              math_(nt, 'ADD', math_(nt, 'MULTIPLY', streak.outputs['Fac'], 0.45), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.25)))
    col = ramp(nt, f, [(0.3, c1), (0.75, c2)])
    nt.links.new(col, b.inputs['Base Color'])
    setin(b, 'Roughness', rough)
    setin(b, 'Coat Weight', coat)
    setin(b, 'Coat Roughness', 0.25)
    nt.links.new(bumpn(nt, w.outputs['Fac'], bump, 0.002), b.inputs['Normal'])
    return m


def marble(name, base, vein, rough=0.1, scale=1.2, coat=0.0, vein_w=0.05, cloud=None):
    m, nt, b = mk(name)
    v = tc(nt, (scale, scale, scale))
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'DIAGONAL'
    w.inputs['Scale'].default_value = 0.7
    w.inputs['Distortion'].default_value = 14.0
    w.inputs['Detail'].default_value = 10.0
    w.inputs['Detail Scale'].default_value = 1.4
    nt.links.new(v, w.inputs['Vector'])
    col = ramp(nt, w.outputs['Fac'], [(0.0, vein), (vein_w, base), (1.0, base)])
    n = noise(nt, v, 2.5, 6)
    c2 = mixc(nt, math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.35), col, cloud or vein)
    nt.links.new(c2, b.inputs['Base Color'])
    setin(b, 'Roughness', rough)
    setin(b, 'Coat Weight', coat)
    return m


def tiles(name, base, vein=None, tw=2.0, th=2.0, grout='#9a958c', rough=0.15, mortar=0.0025,
          kind='marble', scale=1.0, offset=0.0, bump=0.4, tint2=None, var=0.06):
    """Floor / wall tiles laid in object space. tw/th in feet."""
    m, nt, b = mk(name)
    v = tc(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = offset
    br.offset_frequency = 2
    br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = tw * F
    br.inputs['Row Height'].default_value = th * F
    br.inputs['Mortar Size'].default_value = mortar
    br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = (1 - var, 1 - var, 1 - var, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    br.inputs['Bias'].default_value = 0.0
    nt.links.new(v, br.inputs['Vector'])
    if kind == 'marble':
        mv = tc(nt, (scale, scale, scale))
        w = nt.nodes.new('ShaderNodeTexWave')
        w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL'
        w.inputs['Scale'].default_value = 0.8
        w.inputs['Distortion'].default_value = 13.0
        w.inputs['Detail'].default_value = 10.0
        w.inputs['Detail Scale'].default_value = 1.3
        nt.links.new(mv, w.inputs['Vector'])
        surf = ramp(nt, w.outputs['Fac'], [(0.0, vein), (0.045, base), (1.0, base)])
        n = noise(nt, mv, 3, 6)
        surf = mixc(nt, math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.25), surf, vein)
    elif kind == 'wood':
        wv = tc(nt, (0.04 * scale, 1 * scale, 1 * scale))
        w = nt.nodes.new('ShaderNodeTexWave')
        w.wave_type = 'RINGS'
        w.inputs['Scale'].default_value = 65
        w.inputs['Distortion'].default_value = 2.5
        w.inputs['Detail'].default_value = 2
        nt.links.new(wv, w.inputs['Vector'])
        streak = noise(nt, tc(nt, (0.12 * scale, 3 * scale, 3 * scale)), 60, 6, 0.6)
        n = noise(nt, wv, 5, 3)
        f = math_(nt, 'ADD', math_(nt, 'MULTIPLY', w.outputs['Fac'], 0.35),
                  math_(nt, 'ADD', math_(nt, 'MULTIPLY', streak.outputs['Fac'], 0.45), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.25)))
        surf = ramp(nt, f, [(0.3, base), (0.75, vein)])
    else:  # stone / plain porcelain
        n = noise(nt, tc(nt, (scale, scale, scale)), 6, 8)
        surf = ramp(nt, n.outputs['Fac'], [(0.3, base), (0.7, vein or base)])
    if tint2:
        surf = mixc(nt, math_(nt, 'MULTIPLY', br.outputs['Color'], 1.0), tint2, surf)
    else:
        mm = nt.nodes.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'
        mm.inputs['Factor'].default_value = 1.0
        nt.links.new(surf, mm.inputs[6]); nt.links.new(br.outputs['Color'], mm.inputs[7])
        surf = mm.outputs[2]
    col = mixc(nt, br.outputs['Fac'], surf, hexc(grout))
    nt.links.new(col, b.inputs['Base Color'])
    rr = math_(nt, 'MULTIPLY_ADD', br.outputs['Fac'], 0.6)
    rn = nt.nodes.new('ShaderNodeMath'); rn.operation = 'ADD'
    nt.links.new(rr, rn.inputs[0]); rn.inputs[1].default_value = rough
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = 0.9
    nt.links.new(rn.outputs[0], mn.inputs[0])
    nt.links.new(mn.outputs[0], b.inputs['Roughness'])
    inv = math_(nt, 'SUBTRACT', 1.0, br.outputs['Fac'])
    nt.links.new(bumpn(nt, inv, bump, 0.002), b.inputs['Normal'])
    return m


def fabric(name, col, rough=0.85, sheen=0.5, weave=900.0, bump=0.25, col2=None, tint=None):
    m, nt, b = mk(name)
    v = tc(nt)
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = weave
    nt.links.new(v, ch.inputs['Vector'])
    n = noise(nt, v, 40, 6)
    h = math_(nt, 'ADD', ch.outputs['Fac'], math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.6))
    nt.links.new(bumpn(nt, h, bump, 0.001), b.inputs['Normal'])
    n2 = noise(nt, v, 6, 3)
    c = mixc(nt, math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.35), col, col2 or tuple(x * 0.8 for x in col[:3]) + (1,))
    nt.links.new(c, b.inputs['Base Color'])
    setin(b, 'Roughness', rough)
    setin(b, 'Sheen Weight', sheen)
    setin(b, 'Sheen Roughness', 0.4)
    if tint:
        setin(b, 'Sheen Tint', tint)
    return m


def velvet(name, col):
    m, nt, b = mk(name)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.45
    dark = tuple(x * 0.45 for x in col[:3]) + (1,)
    c = mixc(nt, lw.outputs['Facing'], col, dark)
    nt.links.new(c, b.inputs['Base Color'])
    setin(b, 'Roughness', 0.75)
    setin(b, 'Sheen Weight', 1.0)
    setin(b, 'Sheen Roughness', 0.3)
    setin(b, 'Sheen Tint', tuple(min(1, x * 1.6 + 0.15) for x in col[:3]) + (1,))
    v = tc(nt)
    n = noise(nt, v, 25, 8)
    nt.links.new(bumpn(nt, n.outputs['Fac'], 0.12, 0.002), b.inputs['Normal'])
    return m


def pattern_rug(name, c1, c2, c3, scale=6.0, rot=45, rough=0.95):
    """Kilim-like diamond pattern."""
    m, nt, b = mk(name)
    v = tc(nt, (scale, scale, scale), (0, 0, math.radians(rot)))
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 1.0
    ch.inputs['Color1'].default_value = c1
    ch.inputs['Color2'].default_value = c2
    nt.links.new(v, ch.inputs['Vector'])
    v2 = tc(nt, (scale * 0.5, scale * 2, scale), (0, 0, 0))
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'; w.bands_direction = 'Y'
    w.inputs['Scale'].default_value = 1.2
    nt.links.new(v2, w.inputs['Vector'])
    st = math_(nt, 'GREATER_THAN', w.outputs['Fac'], 0.82)
    c = mixc(nt, st, ch.outputs['Color'], c3)
    fv = tc(nt)
    fch = nt.nodes.new('ShaderNodeTexChecker'); fch.inputs['Scale'].default_value = 700
    nt.links.new(fv, fch.inputs['Vector'])
    nt.links.new(bumpn(nt, fch.outputs['Fac'], 0.3, 0.001), b.inputs['Normal'])
    nt.links.new(c, b.inputs['Base Color'])
    setin(b, 'Roughness', rough)
    setin(b, 'Sheen Weight', 0.6)
    return m


def art(name, cols, scale=2.0, kind='noise'):
    """Abstract painting."""
    m, nt, b = mk(name)
    v = tc(nt, (scale, scale, scale))
    if kind == 'wave':
        w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 1.2
        w.inputs['Distortion'].default_value = 4; nt.links.new(v, w.inputs['Vector']); f = w.outputs['Fac']
    elif kind == 'voronoi':
        w = nt.nodes.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 3
        nt.links.new(v, w.inputs['Vector']); f = w.outputs['Distance']
    else:
        f = noise(nt, v, 1.5, 3, 0.6, 2.0).outputs['Fac']
    st = [(i / (len(cols) - 1) * 0.6 + 0.2, c) for i, c in enumerate(cols)]
    nt.links.new(ramp(nt, f, st), b.inputs['Base Color'])
    setin(b, 'Roughness', 0.7)
    return m


def winglass(name='winglass', tint=(0.92, 0.96, 0.98, 1)):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = tint
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
    fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], _out(nt).inputs[0])
    return m


def realglass(name, tint=(1, 1, 1, 1), rough=0.0):
    m, nt, b = mk(name)
    setin(b, 'Base Color', tint)
    setin(b, 'Transmission Weight', 1.0)
    setin(b, 'Roughness', rough)
    setin(b, 'IOR', 1.5)
    return m


def sheer(name, col, opacity=0.55):
    """Sheer curtain: translucent + transparent."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = col
    df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = col
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = 0.5
    nt.links.new(tl.outputs[0], a.inputs[1]); nt.links.new(df.outputs[0], a.inputs[2])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = opacity
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], _out(nt).inputs[0])
    return m


def shade(name, col, glow=0.0):
    """Lamp shade / paper: lit from inside."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = col
    df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = col
    a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = 0.6
    nt.links.new(df.outputs[0], a.inputs[1]); nt.links.new(tl.outputs[0], a.inputs[2])
    last = a
    if glow:
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 0.78, 0.5, 1); em.inputs['Strength'].default_value = glow
        ad = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(a.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); last = ad
    nt.links.new(last.outputs[0], _out(nt).inputs[0])
    return m


def emit(name, col=(1, 0.8, 0.58, 1), strength=10.0):
    m, nt, b = mk(name)
    setin(b, 'Base Color', (0, 0, 0, 1))
    setin(b, 'Emission Color', col)
    setin(b, 'Emission Strength', strength)
    return m


def leafmat(name, col):
    m, nt, b = mk(name)
    v = tc(nt)
    n = noise(nt, v, 30, 4)
    c = mixc(nt, math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.5), col, tuple(x * 0.6 for x in col[:3]) + (1,))
    nt.links.new(c, b.inputs['Base Color'])
    setin(b, 'Roughness', 0.45)
    setin(b, 'Subsurface Weight', 0.15)
    setin(b, 'Transmission Weight', 0.1)
    return m


# ---------------------------------------------------------------- meshes
def _cube(sx, sy, sz, name):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
         (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    return me


def link(ob, mat=None, parent=None, c=None):
    coll(c or CUR['c']).objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def _finish(ob, mn, bev, seg, soft, smooth=True):
    me = ob.data
    if soft > 0:
        md = ob.modifiers.new('bev', 'BEVEL'); md.width = min(soft, mn * 0.49); md.segments = 1
        ss = ob.modifiers.new('ss', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
        for p in me.polygons:
            p.use_smooth = True
    elif bev > 0:
        md = ob.modifiers.new('bev', 'BEVEL'); md.width = min(bev, mn * 0.45); md.segments = seg
        md.limit_method = 'ANGLE'
        try:
            md.harden_normals = True
        except Exception:
            pass
        for p in me.polygons:
            p.use_smooth = True


def mkbox(sx, sy, sz, loc, mat, rot=(0, 0, 0), bev=0.004, seg=2, soft=0.0, name='b', parent=None, c=None):
    sx, sy, sz = max(sx, 2e-4), max(sy, 2e-4), max(sz, 2e-4)
    me = _cube(sx, sy, sz, name)
    ob = link(bpy.data.objects.new(name, me), mat, parent, c)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    _finish(ob, min(sx, sy, sz), bev, seg, soft)
    return ob


def box(x1, z1, x2, z2, y1, y2, mat, **kw):
    """World box in plan feet (x, z, y)."""
    xa, xb = sorted((x1, x2)); za, zb = sorted((z1, z2)); ya, yb = sorted((y1, y2))
    return mkbox((xb - xa) * F, (zb - za) * F, (yb - ya) * F, P((xa + xb) / 2, (za + zb) / 2, (ya + yb) / 2), mat, **kw)


def grp(x, z, y=0.0, rz=0.0, name='g'):
    """Empty at plan point; local axes X,Y,Z (Z up) in feet via lb/lc."""
    e = bpy.data.objects.new(name, None)
    coll(CUR['c']).objects.link(e)
    e.location = P(x, z, y)
    e.rotation_euler = (0, 0, math.radians(rz))
    return e


def lb(g, x1, x2, y1, y2, z1, z2, mat, **kw):
    xa, xb = sorted((x1, x2)); ya, yb = sorted((y1, y2)); za, zb = sorted((z1, z2))
    return mkbox((xb - xa) * F, (yb - ya) * F, (zb - za) * F,
                 Vector(((xa + xb) / 2 * F, (ya + yb) / 2 * F, (za + zb) / 2 * F)), mat, parent=g, **kw)


def _cylmesh(r1, r2, h, seg, name):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def mkcyl(r1, r2, h, loc, mat, seg=32, rot=(0, 0, 0), bev=0.002, name='c', parent=None, c=None, smooth=True):
    me = _cylmesh(r1, r2, h, seg, name)
    ob = link(bpy.data.objects.new(name, me), mat, parent, c)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    if smooth:
        _finish(ob, min(r1 if r1 > 0 else r2, h), bev, 2, 0)
    return ob


def cyl(x, z, r, y1, y2, mat, seg=32, r2=None, **kw):
    return mkcyl(r * F, (r if r2 is None else r2) * F, (y2 - y1) * F, P(x, z, (y1 + y2) / 2), mat, seg, **kw)


def lc(g, x, y, z1, z2, r, mat, seg=32, r2=None, rot=(0, 0, 0), **kw):
    return mkcyl(r * F, (r if r2 is None else r2) * F, (z2 - z1) * F,
                 Vector((x * F, y * F, (z1 + z2) / 2 * F)), mat, seg, rot=rot, parent=g, **kw)


def hcyl(x1, z1, x2, z2, y, r, mat, seg=24, **kw):
    """Horizontal cylinder between two plan points at height y."""
    a = P(x1, z1, y); b = P(x2, z2, y)
    d = b - a
    rot = d.to_track_quat('Z', 'Y').to_euler()
    ob = mkcyl(r * F, r * F, d.length, (a + b) / 2, mat, seg, **kw)
    ob.rotation_euler = rot
    return ob


def rod(a, b, r, mat, seg=12, parent=None):
    """Cylinder between two Blender-space points (metres)."""
    d = b - a
    ob = mkcyl(r, r, d.length, (a + b) / 2, mat, seg, bev=0, parent=parent)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


def sph(loc, r, mat, scale=(1, 1, 1), seg=24, ring=14, rot=(0, 0, 0), name='s', parent=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me), mat, parent)
    ob.location = loc
    ob.scale = scale
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def torus(loc, R, r, mat, seg=48, rseg=12, rot=(0, 0, 0), name='t', parent=None, arc=1.0):
    v, f = [], []
    n = seg if arc >= 1 else seg + 1
    for i in range(n):
        a = 2 * math.pi * arc * i / seg
        for j in range(rseg):
            bb = 2 * math.pi * j / rseg
            v.append(((R + r * math.cos(bb)) * math.cos(a), (R + r * math.cos(bb)) * math.sin(a), r * math.sin(bb)))
    for i in range(seg if arc >= 1 else seg):
        i2 = (i + 1) % n
        for j in range(rseg):
            j2 = (j + 1) % rseg
            f.append((i * rseg + j, i2 * rseg + j, i2 * rseg + j2, i * rseg + j2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f); me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me), mat, parent)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def curtain(axis, c, a, b, y1, y2, mat, amp=0.14, pw=0.42, name='cur', thick=0.0):
    """Pleated curtain hanging along a wall. axis 'z': runs along z at x=c; 'x': along x at z=c."""
    n = max(8, int(abs(b - a) / 0.05))
    v, f = [], []
    for i in range(n + 1):
        t = a + (b - a) * i / n
        o = c + amp * (1 + math.sin(2 * math.pi * (t - a) / pw)) * 0.5
        for y in (y1, y2):
            p = P(o, t, y) if axis == 'z' else P(t, o, y)
            v.append(tuple(p))
    for i in range(n):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f); me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me), mat)
    if thick:
        s = ob.modifiers.new('sol', 'SOLIDIFY'); s.thickness = thick
    return ob


def disc(loc, r, mat, rot=(0, 0, 0), seg=32, name='disc', parent=None):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=seg, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), mat, parent)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


# ---------------------------------------------------------------- lights
WARM = (1.0, 0.80, 0.60)
NEUTRAL = (1.0, 0.9, 0.8)


def spot(x, z, y, power, col=WARM, angle=80, blend=0.7, radius=0.03, name='spot', aim=None):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = power; ld.color = col; ld.spot_size = math.radians(angle); ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = link(bpy.data.objects.new(name, ld), c='lights')
    ob.location = P(x, z, y)
    if aim is not None:
        ob.rotation_euler = (P(*aim) - ob.location).to_track_quat('-Z', 'Y').to_euler()
    return ob


def point(x, z, y, power, col=WARM, radius=0.05, name='pt'):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = power; ld.color = col; ld.shadow_soft_size = radius
    ob = link(bpy.data.objects.new(name, ld), c='lights')
    ob.location = P(x, z, y)
    return ob


def area(x, z, y, sx, sy, power, col=WARM, rot=(0, 0, 0), name='area', portal=False):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx * F; ld.size_y = sy * F; ld.energy = power; ld.color = col
    if portal:
        for o in (ld, getattr(ld, 'cycles', None)):
            try:
                o.is_portal = True
                break
            except Exception:
                pass
    ob = link(bpy.data.objects.new(name, ld), c='lights')
    ob.location = P(x, z, y)
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


# ---------------------------------------------------------------- plants
_LEAF = {}


def _leafmesh(kind):
    if kind in _LEAF:
        return _LEAF[kind]
    v, f = [], []
    if kind == 'oval':      # rubber / fiddle-leaf shaped leaf, length 1 along +X, slightly cupped
        n = 10
        for i in range(n + 1):
            t = i / n
            w = math.sin(math.pi * t) ** 0.8 * 0.32 * (1.15 - 0.3 * t)
            for s in (-1, 0, 1):
                v.append((t, s * w, -abs(s) * w * 0.25 + 0.05 * math.sin(math.pi * t)))
        for i in range(n):
            for j in range(2):
                a = i * 3 + j
                f.append((a, a + 3, a + 4, a + 1))
    elif kind == 'blade':   # snake-plant blade, height 1 along +Z
        n = 8
        for i in range(n + 1):
            t = i / n
            w = 0.06 * (1 - t ** 2.2) + 0.004
            for s in (-1, 0, 1):
                v.append((s * w, abs(s) * w * 0.3, t))
        for i in range(n):
            for j in range(2):
                a = i * 3 + j
                f.append((a, a + 1, a + 4, a + 3))
    elif kind == 'palm':    # long narrow arching frond leaflet, length 1 along +X
        n = 10
        for i in range(n + 1):
            t = i / n
            w = 0.035 * math.sin(math.pi * t) + 0.002
            z = -0.35 * t * t
            for s in (-1, 1):
                v.append((t, s * w, z))
        for i in range(n):
            a = i * 2
            f.append((a, a + 2, a + 3, a + 1))
    me = bpy.data.meshes.new('leaf_' + kind)
    me.from_pydata(v, [], f); me.update()
    for p in me.polygons:
        p.use_smooth = True
    _LEAF[kind] = me
    return me


def plant(x, z, M, kind='rubber', h=4.5, pot='pot', pot_r=0.55, pot_h=1.3, seed=1, y0=0.0):
    rnd = random.Random(seed)
    cyl(x, z, pot_r, y0, y0 + pot_h, M[pot], 40, r2=pot_r * 0.82 if kind != 'snake' else pot_r * 0.9)
    cyl(x, z, pot_r * 0.92, y0 + pot_h - 0.12, y0 + pot_h - 0.06, M['soil'], 32)
    base = P(x, z, y0 + pot_h - 0.1)
    if kind == 'snake':
        me = _leafmesh('blade')
        for i in range(16):
            a = rnd.uniform(0, 360)
            r = rnd.uniform(0, pot_r * 0.6) * F
            ob = link(bpy.data.objects.new('blade', me), None)
            ob.data.materials.clear() if False else None
            ob.material_slots and None
            ob.location = base + Vector((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, 0))
            s = rnd.uniform(0.55, 1.0) * (h - pot_h) * F
            ob.scale = (s * 1.6, s * 1.6, s)
            ob.rotation_euler = (math.radians(rnd.uniform(-12, 12)), math.radians(rnd.uniform(-12, 12)), math.radians(a))
            _setmat(ob, M['leaf2'])
    elif kind == 'palm':
        me = _leafmesh('palm')
        for i in range(9):
            a = rnd.uniform(0, 360)
            top = base + Vector((0, 0, rnd.uniform(0.45, 1.0) * (h - pot_h) * F))
            rod(base, top, 0.006, M['stem'])
            for k in range(14):
                ob = link(bpy.data.objects.new('frond', me), None)
                t = k / 14
                ob.location = top + Vector((0, 0, -t * 0.25))
                L = (0.55 - 0.3 * t) * F * 2.2
                ob.scale = (L, L, L)
                ob.rotation_euler = (0, math.radians(-20 + rnd.uniform(-10, 10)), math.radians(a + (90 if k % 2 else -90) + rnd.uniform(-25, 25)))
                _setmat(ob, M['leaf'])
    else:  # rubber / fiddle leaf: stems with oval leaves
        me = _leafmesh('oval')
        for st in range(3):
            a0 = rnd.uniform(0, 360)
            top_h = (h - pot_h) * F * rnd.uniform(0.75, 1.0)
            lean = Vector((math.cos(math.radians(a0)) * 0.08, math.sin(math.radians(a0)) * 0.08, 0))
            top = base + Vector((0, 0, top_h)) + lean
            rod(base, top, 0.008, M['stem'])
            nleaf = 12
            for k in range(nleaf):
                t = 0.25 + 0.75 * k / nleaf
                pos = base + (top - base) * t
                ob = link(bpy.data.objects.new('leaf', me), None)
                L = rnd.uniform(0.75, 1.0) * F * (0.9 if kind == 'rubber' else 1.2)
                ob.scale = (L, L, L)
                ob.location = pos
                ob.rotation_euler = (math.radians(rnd.uniform(-15, 15)), math.radians(rnd.uniform(-45, 10)), math.radians(a0 + k * 137.5))
                _setmat(ob, M['leaf'])


def _setmat(ob, mat):
    if len(ob.data.materials) == 0:
        ob.data.materials.append(mat)
    ob.material_slots[0].link = 'OBJECT'
    ob.material_slots[0].material = mat
