# Builds the furnished 2BHK in one of three styles and renders stills / 360 panoramas.
# blender -b --factory-startup -P build.py -- --style=minimal --shots=living,bed2 --pct=50 --samples=64 --out=DIR
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lib import *
import lib
from styles import KITS

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(n, d):
    for a in argv:
        if a.startswith('--' + n + '='):
            return a.split('=', 1)[1]
    return d


STYLE = arg('style', 'minimal')
SHOTS = [s for s in arg('shots', 'living').split(',') if s]
OUT = arg('out', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
PCT = int(arg('pct', '100'))
SAMPLES = int(arg('samples', '160'))
SAVE = arg('save', '')

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
M = KITS[STYLE]()
S = M['name']
TRAD, MIN, LUX = S == 'trad', S == 'minimal', S == 'lux'


# =========================================================== SHELL
def skirting(axis, c, t, a, b, side):
    f = c + side * t / 2
    h = 0.42 if TRAD else (0.12 if LUX else 0.3)
    d = 0.05
    if axis == 'x':
        box(a, f, b, f + side * d, 0, h, M['skirt'], bev=0.003, c='main')
    else:
        box(f, a, f + side * d, b, 0, h, M['skirt'], bev=0.003, c='main')


def window(axis, c, t, a, b, y1, y2, inside, french=False):
    fm = M['frame']
    def bx(lo, hi, d1, d2, ya, yb, mat, **kw):
        if axis == 'x':
            return box(lo, c + d1, hi, c + d2, ya, yb, mat, **kw)
        return box(c + d1, lo, c + d2, hi, ya, yb, mat, **kw)
    fw = 0.16
    # outer frame
    bx(a, b, -0.14, 0.14, y1, y1 + fw, fm); bx(a, b, -0.14, 0.14, y2 - fw, y2, fm)
    bx(a, a + fw, -0.14, 0.14, y1, y2, fm); bx(b - fw, b, -0.14, 0.14, y1, y2, fm)
    mid = (a + b) / 2
    n = 2 if (b - a) < 6 else 3
    w = (b - a - 2 * fw) / n
    for i in range(n):
        lo = a + fw + i * w - (0.05 if i else 0); hi = a + fw + (i + 1) * w + (0.05 if i < n - 1 else 0)
        off = -0.05 if i % 2 == 0 else 0.05
        sw = 0.12
        bx(lo, hi, off - 0.035, off + 0.035, y1 + fw, y1 + fw + sw, fm, bev=0.003)
        bx(lo, hi, off - 0.035, off + 0.035, y2 - fw - sw, y2 - fw, fm, bev=0.003)
        bx(lo, lo + sw, off - 0.035, off + 0.035, y1 + fw, y2 - fw, fm, bev=0.003)
        bx(hi - sw, hi, off - 0.035, off + 0.035, y1 + fw, y2 - fw, fm, bev=0.003)
        bx(lo + sw, hi - sw, off - 0.008, off + 0.008, y1 + fw + sw, y2 - fw - sw, M['glass'], bev=0)
        if TRAD and not french:   # muntins
            for k in (1, 2):
                yy = y1 + fw + sw + (y2 - y1 - 2 * fw - 2 * sw) * k / 3
                bx(lo + sw, hi - sw, off - 0.02, off + 0.02, yy - 0.03, yy + 0.03, fm, bev=0.002)
    # sill on the room side
    sill = M.get('sill', M['counter'] if not TRAD else M['oak'])
    if not french:
        if axis == 'x':
            box(a - 0.2, c + inside * 0.1, b + 0.2, c + inside * (t / 2 + 0.12), y1 - 0.12, y1, sill, bev=0.01)
        else:
            box(c + inside * 0.1, a - 0.2, c + inside * (t / 2 + 0.12), b + 0.2, y1 - 0.12, y1, sill, bev=0.01)
    if axis == 'z':
        lib.area(c + inside * (t / 2 + 0.05), mid, (y1 + y2) / 2, (y2 - y1), (b - a), 1.0, rot=(0, -90 * inside, 0), portal=True, name='portal')
    else:
        lib.area(mid, c + inside * (t / 2 + 0.05), (y1 + y2) / 2, (b - a), (y2 - y1), 1.0, rot=(-90 * inside, 0, 0), portal=True, name='portal')


def doorframe(axis, c, t, a, b, top):
    fm = M['doorframe']
    j, ar = 0.17, 0.25
    def bx(lo, hi, d1, d2, ya, yb, mat, **kw):
        if axis == 'x':
            return box(lo, c + d1, hi, c + d2, ya, yb, mat, **kw)
        return box(c + d1, lo, c + d2, hi, ya, yb, mat, **kw)
    bx(a, a + j, -t / 2, t / 2, 0, top, fm, bev=0.004); bx(b - j, b, -t / 2, t / 2, 0, top, fm, bev=0.004)
    bx(a, b, -t / 2, t / 2, top - j, top, fm, bev=0.004)
    for s in (-1, 1):   # architraves
        d1, d2 = sorted((s * t / 2, s * (t / 2 + 0.05)))
        bx(a - ar, a + j, d1, d2, 0, top + ar, fm, bev=0.006)
        bx(b - j, b + ar, d1, d2, 0, top + ar, fm, bev=0.006)
        bx(a - ar, b + ar, d1, d2, top - j, top + ar, fm, bev=0.006)


def wall(axis, c, t, segs, inside=(-1, 1)):
    for sg in segs:
        a, b, k = sg[0], sg[1], sg[2]
        s1 = sg[3] if len(sg) > 3 else 0
        s2 = sg[4] if len(sg) > 4 else 0
        parts = [(0, H)] if k == 'f' else [(0, s1), (s2, H)] if k == 'w' else [(s1, H)]
        for y1, y2 in parts:
            if axis == 'x':
                box(a, c - t / 2, b, c + t / 2, y1, y2, M['wall'], bev=0, c='walls')
            else:
                box(c - t / 2, a, c + t / 2, b, y1, y2, M['wall'], bev=0, c='walls')
        if k in ('f', 'w'):
            for s in inside:
                skirting(axis, c, t, a, b, s)
        if k == 'w':
            window(axis, c, t, a, b, s1, s2, inside[-1] if len(inside) == 1 else 1)
        if k == 'g':
            window(axis, c, t, a, b, 0.02, s1, inside[0], french=True)
        if k == 'd':
            doorframe(axis, c, t, a, b, s1)


def shell():
    use('main')
    # floors
    box(-1, -1, 15.6, 30.4, -0.4, 0, M['floor'], bev=0)
    box(15.3, 15.3, 22.0, 23.5, -0.4, 0.004, M['kfloor'], bev=0)
    box(11, 3.15, 15, 9, -0.4, 0.03, M['bathfloor'], bev=0.003)
    box(11, 23.6, 15, 29.4, -0.4, 0.03, M['bathfloor'], bev=0.003)
    box(11, 0, 15, 2.85, 0, 0.35, M['wall'], bev=0)
    if TRAD:   # inlaid stone border around the living room
        for (x1, z1, x2, z2) in [(1.0, 11.0, 14.2, 11.25), (1.0, 19.0, 14.2, 19.25), (1.0, 11.0, 1.25, 19.25), (13.95, 11.0, 14.2, 19.25)]:
            box(x1, z1, x2, z2, -0.01, 0.003, M['border'], bev=0)
    # walls (as on the builder's plan)
    wall('z', -0.5, 1, [[-1, 1.9, 'f'], [1.9, 7.2, 'w', 2.6, 7], [7.2, 10.4, 'f'], [10.4, 18.8, 'g', 7.6], [18.8, 22.1, 'f'], [22.1, 27.8, 'w', 2.6, 7], [27.8, 30.4, 'f']], inside=(1,))
    wall('x', -0.5, 1, [[0, 15.6, 'f']], inside=(1,))
    wall('x', 29.9, 1, [[0, 15.6, 'f']], inside=(-1,))
    wall('z', 15.3, .6, [[0, 10.1, 'f'], [10.1, 10.3, 'f'], [10.3, 13.4, 'd', 7], [13.4, 15.0, 'f']], inside=(-1,))
    wall('z', 15.3, .6, [[23.8, 27.5, 'f'], [27.5, 29.2, 'w', 6.2, 7.6], [29.2, 29.4, 'f']], inside=(-1,))
    wall('x', 9.55, 1.1, [[0, 7.8, 'f'], [7.8, 10.7, 'd', 7], [10.7, 15.0, 'f']])
    wall('z', 10.85, .3, [[0, 6.6, 'f'], [6.6, 9.0, 'd', 7]])
    wall('x', 3.0, .3, [[11, 12.8, 'f'], [12.8, 14.3, 'w', 6.2, 7.6], [14.3, 15.0, 'f']], inside=(1,))
    wall('x', 20.25, .3, [[0, 8.1, 'f'], [8.1, 10.9, 'd', 7], [10.9, 11.0, 'f'], [13.0, 15.25, 'f']])
    wall('z', 10.85, .3, [[20.4, 29.4, 'f']])
    wall('x', 23.45, .3, [[11.0, 11.2, 'f'], [11.2, 13.4, 'd', 7], [13.4, 15.0, 'f']])
    wall('x', 15.0, .6, [[15.0, 22.3, 'f']], inside=(1,))
    wall('z', 15.15, .3, [[15.0, 17.1, 'f'], [17.1, 20.1, 'd', 7], [20.1, 23.8, 'f']])
    wall('z', 22.0, .6, [[14.7, 24.1, 'f']], inside=(-1,))
    wall('x', 23.8, .6, [[15.3, 17.2, 'f'], [17.2, 21.7, 'w', 3.6, 7], [21.7, 22.3, 'f']], inside=(-1,))
    # French window: balcony ledge + railing outside
    box(-3.2, 10.0, -1.0, 19.2, -0.5, -0.05, M['lobbyfloor'], bev=0.01)
    box(-3.25, 10.0, -3.1, 19.2, 3.3, 3.42, M['frame'], bev=0.01)
    z = 10.1
    while z < 19.2:
        box(-3.21, z - 0.025, -3.14, z + 0.025, -0.05, 3.3, M['frame'], bev=0)
        z += 0.4
    # ceiling slab
    use('ceil')
    box(-1, -1, 15.6, 30.4, H, H + 0.5, M['ceil'], bev=0)
    box(15.0, 14.7, 22.3, 24.1, H, H + 0.5, M['ceil'], bev=0)
    use('main')


# =========================================================== small parts
def downlight(x, z, power=28, angle=75, col=WARM, room_h=H):
    use('ceil')
    disc(P(x, z, room_h - 0.005), 0.22 * F, M['white'] if not LUX else M['gold'], rot=(180, 0, 0), name='trim')
    disc(P(x, z, room_h - 0.012), 0.15 * F, M['bulb'], rot=(180, 0, 0), name='lens')
    use('main')
    spot(x, z, room_h - 0.05, power, col, angle, 0.8, 0.02)


def ac_unit(x1, x2, wallpos, axis, y=7.75, side=1):
    """Split AC indoor unit on a wall. axis 'x' => wall runs along x at z=wallpos; side = direction into room."""
    d = 0.72
    if axis == 'x':
        z1, z2 = sorted((wallpos, wallpos + side * d))
        box(x1, z1, x2, z2, y, y + 0.95, M['appl'], soft=0.06)
        zf = wallpos + side * (d + 0.005)
        box(x1 + 0.15, zf - 0.02, x2 - 0.15, zf, y + 0.06, y + 0.14, M['matblack'], bev=0.003)
        box(x2 - 0.55, zf - 0.02, x2 - 0.35, zf, y + 0.55, y + 0.62, M['blue'], bev=0)
    else:
        x1_, x2_ = sorted((wallpos, wallpos + side * d))
        box(x1_, x1, x2_, x2, y, y + 0.95, M['appl'], soft=0.06)
        xf = wallpos + side * (d + 0.005)
        box(xf - 0.02, x1 + 0.15, xf, x2 - 0.15, y + 0.06, y + 0.14, M['matblack'], bev=0.003)


def frame_art(axis, pos, a, b, y1, y2, mat, side=1, fmat=None, depth=0.12):
    fmat = fmat or (M['oak'] if MIN else M['brass'] if TRAD else M['gold'])
    fw = 0.12
    if axis == 'x':
        z1, z2 = sorted((pos, pos + side * depth))
        box(a, z1, b, z2, y1, y2, fmat, bev=0.004)
        zc = pos + side * (depth + 0.002)
        box(a + fw, min(zc, zc - side * 0.01), b - fw, max(zc, zc - side * 0.01), y1 + fw, y2 - fw, M['white'], bev=0)
        box(a + fw + 0.25, min(zc, zc + side * 0.005), b - fw - 0.25, max(zc, zc + side * 0.005), y1 + fw + 0.25, y2 - fw - 0.25, mat, bev=0)
    else:
        x1, x2 = sorted((pos, pos + side * depth))
        box(x1, a, x2, b, y1, y2, fmat, bev=0.004)
        xc = pos + side * (depth + 0.002)
        box(min(xc, xc - side * 0.01), a + fw, max(xc, xc - side * 0.01), b - fw, y1 + fw, y2 - fw, M['white'], bev=0)
        box(min(xc, xc + side * 0.005), a + fw + 0.25, max(xc, xc + side * 0.005), b - fw - 0.25, y1 + fw + 0.25, y2 - fw - 0.25, mat, bev=0)


def table_lamp(x, z, y0):
    if TRAD:
        cyl(x, z, 0.28, y0, y0 + 0.08, M['brass'], 32)
        cyl(x, z, 0.12, y0 + 0.08, y0 + 0.9, M['brass'], 24, r2=0.07)
        sph(P(x, z, y0 + 0.5), 0.2 * F, M['brass'])
        cyl(x, z, 0.5, y0 + 0.9, y0 + 1.55, M['lampshade'], 40, r2=0.32, bev=0)
    elif LUX:
        cyl(x, z, 0.25, y0, y0 + 0.06, M['gold'], 32)
        sph(P(x, z, y0 + 0.55), 0.5 * F, M['vase'])
        cyl(x, z, 0.03, y0 + 0.9, y0 + 1.1, M['gold'], 12)
        cyl(x, z, 0.5, y0 + 1.1, y0 + 1.7, M['lampshade'], 40, bev=0)
    else:
        cyl(x, z, 0.22, y0, y0 + 0.6, M['vase'], 32, r2=0.18)
        sph(P(x, z, y0 + 1.0), 0.45 * F, M['paper'], scale=(1, 1, 0.9))
    point(x, z, y0 + 1.2, 9, WARM, 0.05)


def books(x, z, y0, n=5, along='x', mats=None):
    mats = mats or [M['book1'], M['book2'], M['book3']]
    o = 0
    for i in range(n):
        th = 0.08 + (i % 3) * 0.02
        h = 0.55 + (i * 7 % 5) * 0.04
        if along == 'x':
            box(x + o, z, x + o + th, z + 0.45, y0, y0 + h, mats[i % len(mats)], bev=0.004)
        else:
            box(x, z + o, x + 0.45, z + o + th, y0, y0 + h, mats[i % len(mats)], bev=0.004)
        o += th + 0.005


def vase_flowers(x, z, y0, h=1.0):
    cyl(x, z, 0.18, y0, y0 + h * 0.6, M['vase'], 32, r2=0.12)
    for i in range(5):
        a = i * 72
        tip = P(x, z, y0) + Vector((math.cos(math.radians(a)) * 0.08, math.sin(math.radians(a)) * 0.08, h * F))
        rod(P(x, z, y0 + 0.2), tip, 0.003, M['stem'])
        sph(tip, 0.05, M['marigold'] if TRAD else M['cush2'])


# =========================================================== DOORS
def door_leaf(hx, hz, L, a, kind='int', hgt=6.9):
    g = grp(hx, hz, 0, -math.degrees(a), name='door')
    if kind == 'main':
        mat = M['maindoor']
    elif kind == 'bath':
        mat = M['door']
    else:
        mat = M['door']
    th = 0.15 if kind == 'main' else 0.13
    lb(g, 0, L, -th / 2, th / 2, 0, hgt, mat, bev=0.006)
    if TRAD:
        rows = [(0.5, 2.6), (2.9, 4.6), (4.9, 6.4)] if kind != 'main' else [(0.45, 2.2), (2.45, 4.2), (4.45, 6.45)]
        cols = [(0.3, L / 2 - 0.12), (L / 2 + 0.12, L - 0.3)]
        for (z1, z2) in rows:
            for (x1, x2) in cols:
                for s in (-1, 1):
                    y1, y2 = sorted((s * th / 2, s * (th / 2 + 0.04)))
                    lb(g, x1, x2, y1, y2, z1, z2, mat, bev=0.02, seg=3)
                    if kind == 'main':
                        y3, y4 = sorted((s * (th / 2 + 0.04), s * (th / 2 + 0.07)))
                        lb(g, x1 + 0.18, x2 - 0.18, y3, y4, z1 + 0.18, z2 - 0.18, mat, bev=0.015, seg=3)
                        for (px, pz) in [(x1 + 0.09, z1 + 0.09), (x2 - 0.09, z1 + 0.09), (x1 + 0.09, z2 - 0.09), (x2 - 0.09, z2 - 0.09)]:
                            sph(Vector((px * F, s * (th / 2 + 0.05) * F, pz * F)), 0.045 * F * 1.0 + 0.008, M['brass'], parent=g)
    elif LUX:
        for zz in ((1.4, 1.45), (5.4, 5.45)) if kind != 'main' else ((1.2, 1.25), (2.6, 2.65), (4.6, 4.65), (6.0, 6.05)):
            for s in (-1, 1):
                y1, y2 = sorted((s * th / 2, s * (th / 2 + 0.006)))
                lb(g, 0.02, L - 0.02, y1, y2, zz[0], zz[1], M['gold'], bev=0)
    # hardware
    hm = M['handle']
    if kind == 'main':
        for s in (-1, 1):
            y = s * (th / 2 + 0.17)
            lc(g, L - 0.35, y, 1.7, 5.4, 0.05, hm, 16)
            for zz in (2.0, 5.1):
                c = lc(g, L - 0.35, s * (th / 2 + 0.085), zz - 0.03, zz + 0.03, 0.035, hm, 12)
                c.rotation_euler = (math.radians(90), 0, 0)
                c.scale = (1, 1, 1)
        # digital lock pad on the outside face (local -Y side faces the lobby)
        lb(g, L - 0.62, L - 0.48, th / 2, th / 2 + 0.05, 3.0, 3.9, M['black'], bev=0.01)
        lb(g, L - 0.6, L - 0.5, th / 2 + 0.05, th / 2 + 0.055, 3.45, 3.75, M['blue'], bev=0)
        sph(Vector((L / 2 * F, (th / 2 + 0.01) * F, 5.0 * F)), 0.03 * F, hm, scale=(1, 0.5, 1), parent=g)
    else:
        for s in (-1, 1):
            r = lc(g, L - 0.3, s * (th / 2 + 0.02), 0, 0.04, 0.11, hm, 24)
            r.location.z = 3.35 * F; r.rotation_euler = (math.radians(90), 0, 0)
            lb(g, L - 0.8, L - 0.3, s * (th / 2 + 0.06) - 0.025, s * (th / 2 + 0.06) + 0.025, 3.32, 3.38, hm, bev=0.008)
    for zz in (0.8, 3.4, 6.0):   # hinges
        lb(g, -0.02, 0.03, -0.02, 0.02, zz, zz + 0.3, hm, bev=0.002)
    return g


def doors():
    door_leaf(10.62, 9.0, 2.6, math.pi + 1.1)            # bedroom 2 (opens into the room)
    door_leaf(10.95, 8.85, 2.2, -0.35, 'bath')           # attached toilet, nearly closed
    door_leaf(15.28, 10.5, 2.75, math.pi / 2, 'main')    # main door, closed
    door_leaf(10.75, 20.4, 2.6, 2.05)                     # master
    door_leaf(11.2, 23.62, 2.05, 1.5, 'bath')             # common toilet, swung back to the wall


# =========================================================== LIVING
def sofa_modern():
    fab = M['sofa']
    leg = M['matblack'] if MIN else M['gold']
    if LUX:
        box(0.85, 14.6, 3.25, 19.85, 0.0, 0.32, M['matblack'], bev=0.01)
        box(0.85, 17.4, 8.15, 19.85, 0.0, 0.32, M['matblack'], bev=0.01)
        box(0.8, 14.55, 3.3, 14.6, 0.05, 0.3, M['gold'], bev=0)
        box(3.3, 17.35, 8.2, 17.4, 0.05, 0.3, M['gold'], bev=0)
    else:
        for (x, z) in [(0.95, 14.65), (3.15, 14.65), (0.95, 19.8), (8.05, 19.8), (8.05, 17.45), (3.15, 17.45)]:
            cyl(x, z, 0.07, 0, 0.35, leg, 16, r2=0.05)
    box(0.75, 17.2, 8.3, 20.0, 0.32, 1.2, fab, soft=0.08)
    box(0.75, 14.45, 3.35, 17.3, 0.32, 1.2, fab, soft=0.08)
    box(0.75, 19.4, 8.3, 20.05, 0.32, 2.75, fab, soft=0.12)
    box(0.7, 14.45, 1.35, 19.6, 0.32, 2.75, fab, soft=0.12)
    box(7.7, 17.2, 8.35, 20.0, 0.32, 2.15, fab, soft=0.12)
    # seat cushions
    box(1.35, 17.25, 4.5, 19.4, 1.15, 1.62, fab, soft=0.14)
    box(4.55, 17.25, 7.68, 19.4, 1.15, 1.62, fab, soft=0.14)
    box(1.35, 14.5, 3.3, 17.2, 1.15, 1.62, fab, soft=0.14)
    # back cushions, leaning
    for (x1, x2) in [(1.4, 3.5), (3.55, 5.6), (5.65, 7.65)]:
        box(x1, 18.85, x2, 19.4, 1.55, 2.95, fab, soft=0.18, rot=(-9, 0, 0))
    for (z1, z2) in [(14.6, 16.6), (16.65, 18.8)]:
        box(1.35, z1, 1.9, z2, 1.55, 2.95, fab, soft=0.18, rot=(0, -9, 0))
    # throw pillows
    pil = [(1.9, 18.6, M['cush2'], 12), (3.0, 18.65, M['cush1'], -6), (6.6, 18.6, M['cush3'], 8), (5.5, 18.7, M['cush2'], -10)]
    for (x, z, m, r) in pil:
        box(x - 0.6, z - 0.2, x + 0.6, z + 0.2, 1.6, 2.75, m, soft=0.16, rot=(-14, 0, r))
    box(1.75, 15.0, 2.15, 16.2, 1.6, 2.75, M['cush1'], soft=0.16, rot=(0, -14, 8))
    # throw on the chaise
    box(1.5, 15.2, 3.4, 16.4, 1.6, 1.66, M['throw'], soft=0.04, rot=(0, 0, 4))


def sofa_trad():
    T = M['oak']
    # teak 3-seater along the master wall
    x1, x2, z1, z2 = 3.0, 8.3, 17.6, 20.0
    for (x, z) in [(x1 + 0.15, z1 + 0.15), (x2 - 0.15, z1 + 0.15), (x1 + 0.15, z2 - 0.15), (x2 - 0.15, z2 - 0.15)]:
        cyl(x, z, 0.12, 0, 1.3, T, 20, r2=0.09)
        sph(P(x, z, 0.35), 0.15 * F, T)
        sph(P(x, z, 1.25), 0.13 * F, T)
    box(x1, z1, x2, z2, 1.05, 1.25, T, bev=0.02)
    box(x1, z2 - 0.25, x2, z2, 1.25, 3.1, T, bev=0.02)
    box(x1 + 0.35, z2 - 0.3, x2 - 0.35, z2 - 0.25, 1.5, 2.85, M['cane'], bev=0)
    box(x1, z2 - 0.3, x2, z2, 3.0, 3.25, T, bev=0.03)
    for xa in (x1, x2 - 0.3):   # arms
        box(xa, z1, xa + 0.3, z2, 1.25, 2.25, T, bev=0.02)
        box(xa - 0.05, z1 - 0.05, xa + 0.35, z2, 2.25, 2.38, T, bev=0.03)
    box(x1 + 0.3, z1 + 0.05, x2 - 0.3, z2 - 0.3, 1.25, 1.7, M['sofa'], soft=0.12)
    for (xa, xb) in [(x1 + 0.35, x1 + 2.1), (x1 + 2.15, x1 + 3.9), (x1 + 3.95, x2 - 0.35)]:
        box(xa, z2 - 0.75, xb, z2 - 0.3, 1.6, 2.9, M['sofa'], soft=0.16, rot=(-10, 0, 0))
    for (x, m) in [(x1 + 1.1, M['cush1']), (x1 + 2.7, M['cush3']), (x2 - 1.1, M['cush2'])]:
        box(x - 0.55, z2 - 1.05, x + 0.55, z2 - 0.65, 1.7, 2.7, m, soft=0.15, rot=(-14, 0, 6))
    for xa in (x1 + 0.55, x2 - 0.55):   # bolsters
        hcyl(xa, z1 + 0.3, xa, z2 - 0.4, 1.95, 0.3, M['cush1'], 24)
    # wooden jhula (swing) by the French window, hung from the ceiling
    jx1, jx2, jz1, jz2, jy = 1.3, 3.2, 13.4, 17.4, 1.55
    box(jx1, jz1, jx2, jz2, jy, jy + 0.2, T, bev=0.04, seg=3)
    box(jx1 - 0.05, jz1 - 0.05, jx2 + 0.05, jz2 + 0.05, jy - 0.08, jy, M['oakd'], bev=0.02)
    box(jx1 + 0.1, jz1 + 0.15, jx2 - 0.1, jz2 - 0.15, jy + 0.2, jy + 0.45, M['sofa'], soft=0.12)
    hcyl(jx1 + 0.4, jz1 + 0.35, jx2 - 0.4, jz1 + 0.35, jy + 0.6, 0.27, M['cush2'], 24)
    box(jx1 + 0.3, jz2 - 1.2, jx1 + 0.75, jz2 - 0.2, jy + 0.45, jy + 1.4, M['cush1'], soft=0.15, rot=(0, -12, 0))
    for (x, z) in [(jx1 + 0.12, jz1 + 0.12), (jx2 - 0.12, jz1 + 0.12), (jx1 + 0.12, jz2 - 0.12), (jx2 - 0.12, jz2 - 0.12)]:
        rod(P(x, z, jy + 0.2), P((jx1 + jx2) / 2, z, H - 0.05), 0.008, M['brass'], 8)
        for k in range(4):
            yy = jy + 1.2 + k * 1.6
            t = (yy - jy) / (H - jy)
            sph(P(x + ((jx1 + jx2) / 2 - x) * t, z, yy), 0.035, M['brass'])
    for z in (jz1 + 0.12, jz2 - 0.12):
        cyl((jx1 + jx2) / 2, z, 0.12, H - 0.25, H, M['brass'], 16)


def living():
    use('main')
    # rug
    if LUX:
        box(2.4, 12.4, 8.8, 17.3, 0, 0.035, M['rug'], soft=0.01)
    elif TRAD:
        box(2.0, 12.0, 8.6, 17.4, 0, 0.03, M['rug'], soft=0.01)
    else:
        box(2.2, 12.2, 8.7, 17.4, 0, 0.04, M['rug'], soft=0.012)
    # seating
    if TRAD:
        sofa_trad()
    else:
        sofa_modern()
    # coffee table
    if MIN:
        box(4.2, 14.4, 6.9, 16.3, 1.12, 1.28, M['oak'], bev=0.04, seg=4)
        for (x, z) in [(4.45, 14.65), (6.65, 14.65), (4.45, 16.05), (6.65, 16.05)]:
            cyl(x, z, 0.08, 0, 1.12, M['oak'], 20)
        box(4.4, 14.6, 6.7, 16.1, 0.35, 0.42, M['oak'], bev=0.01)
        books(4.6, 14.8, 1.28, 3, 'x'); vase_flowers(6.1, 15.4, 1.28, 1.1)
        box(4.8, 15.6, 5.5, 16.0, 0.42, 0.6, M['book3'], bev=0.005)
    elif TRAD:
        box(4.0, 14.3, 7.0, 16.4, 1.0, 1.22, M['oakd'], bev=0.03)
        box(4.1, 14.4, 6.9, 16.3, 0.75, 1.0, M['oakd'], bev=0.02)
        for (x, z) in [(4.2, 14.5), (6.8, 14.5), (4.2, 16.2), (6.8, 16.2)]:
            cyl(x, z, 0.13, 0, 0.75, M['oakd'], 16, r2=0.09)
        # brass urli with floating flowers and diyas
        cyl(5.5, 15.35, 0.45, 1.22, 1.32, M['brass'], 40, r2=0.85)
        cyl(5.5, 15.35, 0.8, 1.3, 1.31, M['screen'], 40)
        for i in range(9):
            a = i * 40
            sph(P(5.5 + math.cos(math.radians(a)) * 0.45, 15.35 + math.sin(math.radians(a)) * 0.45, 1.35), 0.04, M['marigold' if i % 2 else 'marigold2'], scale=(1, 1, 0.6))
        for (x, z) in [(4.4, 14.7), (6.6, 16.0)]:
            cyl(x, z, 0.14, 1.22, 1.3, M['pot'], 16, r2=0.18)
            sph(P(x, z, 1.36), 0.02, M['bulb'], scale=(0.7, 0.7, 1.4))
            point(x, z, 1.4, 1.5, (1, 0.6, 0.3), 0.01)
    else:
        cyl(5.4, 15.3, 1.35, 1.2, 1.32, M['tvwall'], 64)
        cyl(5.4, 15.3, 0.5, 0, 1.2, M['gold'], 48, r2=0.85)
        cyl(7.0, 16.6, 0.75, 0.9, 1.0, M['tvwall'], 48)
        cyl(7.0, 16.6, 0.3, 0, 0.9, M['gold'], 32, r2=0.5)
        books(4.8, 14.7, 1.32, 3, 'x', [M['book2'], M['book3'], M['book1']])
        sph(P(5.9, 15.6, 1.62), 0.3 * F, M['vase'])
        box(6.0, 14.8, 6.45, 15.2, 1.32, 1.4, M['gold'], bev=0.004)
    # TV wall on the bedroom side (face at z=10.1)
    zf = 10.1
    if MIN:
        box(1.0, zf, 8.2, zf + 0.06, 0, 8.6, M['oakd'], bev=0)
        x = 1.05
        while x < 8.15:
            box(x, zf + 0.06, x + 0.12, zf + 0.18, 0, 8.6, M['tvwall'], bev=0.006)
            x += 0.2
        box(1.5, zf + 0.18, 7.6, 11.45, 0.75, 1.65, M['white'], bev=0.01)
        for xx in (3.0, 4.55, 6.1):
            box(xx - 0.005, 11.44, xx + 0.005, 11.46, 0.78, 1.62, M['matblack'], bev=0)
        box(1.5, zf + 0.18, 7.6, 11.45, 0.72, 0.75, M['oak'], bev=0)
        books(2.0, 10.7, 1.65, 4, 'x'); vase_flowers(6.9, 10.85, 1.65, 1.3)
    elif TRAD:
        box(1.0, zf, 8.2, zf + 0.1, 0, 8.8, M['oakv'], bev=0)
        for (xa, xb) in [(1.15, 2.15), (7.05, 8.05)]:
            box(xa, zf + 0.02, xb, zf + 0.04, 0.4, 8.4, M['glow'], bev=0)       # backlight
            g = grp(xa, zf + 0.16, 0.4)
            n = 0
            for k in range(-12, 40):
                for sgn in (1, -1):
                    pass
            # lattice: diagonal bars clipped to the panel
            w, h = xb - xa, 8.0
            for i in range(-30, 30):
                for ang in (45, -45):
                    pass
            for xi in range(0, 7):
                lb(g, xi * w / 6 - 0.03, xi * w / 6 + 0.03, -0.05, 0.05, 0, h, M['jaali'], bev=0.003)
            for zi in range(0, 33):
                lb(g, 0, w, -0.05, 0.05, zi * h / 32 - 0.03, zi * h / 32 + 0.03, M['jaali'], bev=0.003)
            for xi in range(6):
                for zi in range(32):
                    sph(Vector(((xi + 0.5) * w / 6 * F, 0, (zi + 0.5) * h / 32 * F)), 0.035, M['jaali'], parent=g, scale=(1, 0.6, 1), seg=8, ring=6)
            box(xa - 0.08, zf, xb + 0.08, zf + 0.25, 0.3, 0.42, M['oakv'], bev=0.01)
            box(xa - 0.08, zf, xb + 0.08, zf + 0.25, 8.4, 8.55, M['oakv'], bev=0.01)
        # brass inlay strips on the centre panel
        for yy in (2.0, 7.2):
            box(2.2, zf + 0.1, 7.0, zf + 0.12, yy, yy + 0.05, M['brass'], bev=0)
        # carved console
        box(2.2, zf + 0.1, 7.0, 11.6, 0.3, 1.9, M['oakd'], bev=0.02)
        for (xa, xb) in [(2.35, 3.9), (4.0, 5.2), (5.3, 6.85)]:
            box(xa, 11.6, xb, 11.65, 0.45, 1.75, M['oakd'], bev=0.02)
            sph(P((xa + xb) / 2, 11.68, 1.2), 0.018, M['brass'])
        for (x, z) in [(2.3, 10.3), (6.9, 10.3), (2.3, 11.5), (6.9, 11.5)]:
            cyl(x, z, 0.08, 0, 0.3, M['oakd'], 12)
        # brass samai lamp + diya on console
        cyl(2.8, 11.0, 0.25, 1.9, 1.95, M['brass'], 32)
        cyl(2.8, 11.0, 0.05, 1.95, 3.3, M['brass'], 16)
        cyl(2.8, 11.0, 0.3, 3.2, 3.28, M['brass'], 32, r2=0.18)
        sph(P(2.8, 11.0, 3.45), 0.05, M['brass'])
        vase_flowers(6.4, 11.0, 1.9, 1.2)
    else:
        # marble slab centre + fluted walnut sides + gold dividers
        box(2.6, zf, 6.5, zf + 0.12, 0, 8.7, M['tvwall'], bev=0.003)
        for (xa, xb) in [(1.0, 2.55), (6.55, 8.2)]:
            x = xa
            while x < xb - 0.05:
                box(x, zf, x + 0.14, zf + 0.12, 0, 8.7, M['fluted'], soft=0.04)
                x += 0.15
        for xx in (2.55, 6.5):
            box(xx, zf, xx + 0.05, zf + 0.16, 0, 8.7, M['gold'], bev=0)
        box(1.6, zf + 0.12, 7.5, 11.5, 0.8, 1.6, M['oak'], bev=0.01)
        box(1.6, 11.5, 7.5, 11.52, 1.15, 1.18, M['gold'], bev=0)
        box(1.7, zf + 0.15, 7.4, 11.3, 0.72, 0.74, M['led'], bev=0)          # floating glow
        box(1.0, zf + 0.12, 8.2, zf + 0.15, 8.68, 8.7, M['led'], bev=0)
        books(2.0, 10.8, 1.6, 4, 'x', [M['book2'], M['book3']]); sph(P(6.7, 10.9, 1.9), 0.3 * F, M['vase'], scale=(1, 1, 1.3))
    # TV 55" + soundbar
    box(2.55, zf + 0.16, 6.55, zf + 0.26, 3.4, 5.7, M['black'], bev=0.01)
    box(2.6, zf + 0.26, 6.5, zf + 0.265, 3.45, 5.65, M['screen'], bev=0)
    box(3.3, zf + 0.2, 5.8, zf + 0.45, 2.75, 2.97, M['matblack'], soft=0.03) if not TRAD else None
    # AC above the sofa, near the window
    ac_unit(1.6, 4.4, 20.1, 'x', 7.75, -1)
    # art above the sofa
    frame_art('x', 20.1, 4.9, 7.9, 3.7, 6.1, M['art1'], -1)
    # floor plant by the French window
    if MIN:
        plant(0.95, 11.6, M, 'fiddle', 6.0, 'pot', 0.6, 1.4, seed=3)
    elif TRAD:
        plant(0.95, 11.7, M, 'palm', 6.2, 'pot', 0.6, 1.5, seed=4)
    else:
        plant(0.95, 11.6, M, 'palm', 6.6, 'pot', 0.6, 1.8, seed=6)
    # floor lamp beside the sofa arm
    if not TRAD:
        fx, fz = 1.0, 13.75
        cyl(fx, fz, 0.4, 0, 0.06, M['accentmetal'], 32)
        cyl(fx, fz, 0.04, 0.06, 5.2, M['accentmetal'], 12)
        cyl(fx, fz, 0.55, 4.9, 5.7, M['lampshade'], 40, r2=0.45, bev=0)
        point(fx, fz, 5.2, 18, WARM, 0.05)
    # shoe cabinet + mirror by the main door
    box(13.9, 13.55, 14.95, 14.95, 0.3, 3.2, M['oakv'] if not LUX else M['oak'], bev=0.01)
    box(13.9, 13.55, 14.95, 14.95, 0.0, 0.3, M['matblack'], bev=0)
    box(13.88, 14.24, 13.9, 14.26, 0.35, 3.15, M['matblack'], bev=0)
    box(14.3, 13.8, 14.55, 14.1, 3.2, 3.5, M['vase'], bev=0.02)
    if LUX:
        box(14.9, 13.6, 14.95, 14.9, 4.0, 6.8, M['mirror'], bev=0.003)
        box(14.88, 13.58, 14.95, 13.6, 4.0, 6.8, M['gold'], bev=0)
    # dining
    dining()
    # curtains on the French window
    curtains_on('z', 0.18, 9.9, 19.3)
    # ceiling treatment + lights
    living_ceiling()
    if TRAD:
        mandir()


def curtains_on(axis, c, a, b, rod_y=8.9):
    """Rod + sheer + two side drapes on an outer wall face (axis 'z': along z at x=c)."""
    if axis == 'z':
        hcyl(c + 0.35, a, c + 0.35, b, rod_y, 0.05, M['accentmetal'], 16)
        curtain('z', c, a + 0.3, b - 0.3, 0.05, rod_y - 0.05, M['sheer'], 0.12, 0.38)
        curtain('z', c + 0.22, a, a + 1.3, 0.02, rod_y - 0.05, M['drape'], 0.22, 0.32, thick=0.003)
        curtain('z', c + 0.22, b - 1.3, b, 0.02, rod_y - 0.05, M['drape'], 0.22, 0.32, thick=0.003)


def dining():
    tx1, tx2, tz1, tz2 = 11.0, 14.5, 14.65, 17.25
    if MIN:
        box(tx1, tz1, tx2, tz2, 2.38, 2.5, M['oak'], bev=0.03, seg=3)
        for z in (tz1 + 0.45, tz2 - 0.45):
            box(tx1 + 0.4, z - 0.08, tx1 + 0.55, z + 0.08, 0, 2.38, M['oak'], bev=0.01)
            box(tx2 - 0.55, z - 0.08, tx2 - 0.4, z + 0.08, 0, 2.38, M['oak'], bev=0.01)
        box(tx1 + 0.4, tz1 + 0.37, tx2 - 0.4, tz2 - 0.37, 2.2, 2.38, M['oak'], bev=0.01)
    elif TRAD:
        box(tx1, tz1, tx2, tz2, 2.35, 2.52, M['oakd'], bev=0.03, seg=3)
        box(tx1 + 0.15, tz1 + 0.15, tx2 - 0.15, tz2 - 0.15, 2.05, 2.35, M['oakd'], bev=0.01)
        for (x, z) in [(tx1 + 0.3, tz1 + 0.3), (tx2 - 0.3, tz1 + 0.3), (tx1 + 0.3, tz2 - 0.3), (tx2 - 0.3, tz2 - 0.3)]:
            cyl(x, z, 0.14, 0, 2.05, M['oakd'], 16, r2=0.1)
            sph(P(x, z, 0.5), 0.17 * F, M['oakd']); sph(P(x, z, 1.6), 0.15 * F, M['oakd'])
    else:
        box(tx1, tz1, tx2, tz2, 2.38, 2.5, M['counter'], bev=0.01)
        for z in (tz1 + 0.6, tz2 - 0.6):
            box(tx1 + 0.6, z - 0.1, tx2 - 0.6, z + 0.1, 0, 0.08, M['gold'], bev=0.005)
            box(tx1 + 0.6, z - 0.1, tx2 - 0.6, z + 0.1, 2.3, 2.38, M['gold'], bev=0.005)
            for x in (tx1 + 0.7, tx2 - 0.7):
                box(x - 0.06, z - 0.06, x + 0.06, z + 0.06, 0.08, 2.3, M['gold'], bev=0.005)
    for (x, z, rz) in [(11.9, 13.85, 0), (13.6, 13.85, 0), (11.9, 18.05, 180), (13.6, 18.05, 180)]:
        chair(x, z, rz)
    # table decor
    if TRAD:
        cyl(12.75, 15.95, 0.5, 2.52, 2.62, M['brass'], 40, r2=0.65)
        for i in range(6):
            sph(P(12.75 + math.cos(i) * 0.3, 15.95 + math.sin(i) * 0.3, 2.72), 0.035, M['fruit'] if i % 2 else M['fruit2'])
    else:
        box(12.2, 15.6, 13.3, 16.3, 2.5, 2.52, M['linen'], bev=0) if MIN else None
        vase_flowers(12.75, 15.95, 2.5, 1.3)
    # pendant over the dining table
    px, pz = 12.75, 15.95
    if MIN:
        cyl(px, pz, 0.01, 6.6, H, M['matblack'], 6, bev=0)
        sph(P(px, pz, 6.3), 0.62 * F, M['paper'], scale=(1, 1, 0.85), seg=32, ring=20)
        point(px, pz, 6.3, 30, WARM, 0.12)
    elif TRAD:
        cyl(px, pz, 0.01, 6.9, H, M['brass'], 6, bev=0)
        cyl(px, pz, 0.08, 6.7, 6.95, M['brass'], 16)
        cyl(px, pz, 0.9, 6.0, 6.7, M['brass'], 48, r2=0.18)
        sph(P(px, pz, 6.0), 0.15 * F, M['bulb'])
        point(px, pz, 6.1, 40, WARM, 0.05)
    else:
        for i in range(3):
            a = math.radians(i * 120)
            rod(P(px + math.cos(a) * 1.3, pz + math.sin(a) * 1.3, 6.6), P(px, pz, H), 0.003, M['gold'], 6)
        torus(P(px, pz, 6.6), 1.4 * F, 0.06 * F, M['gold'], 64, 10)
        torus(P(px, pz, 6.57), 1.4 * F, 0.03 * F, M['led'], 64, 8)
        torus(P(px, pz, 6.3), 0.9 * F, 0.05 * F, M['gold'], 48, 10)
        torus(P(px, pz, 6.27), 0.9 * F, 0.025 * F, M['led'], 48, 8)
        point(px, pz, 6.2, 25, WARM, 0.3)


def chair(x, z, rz):
    g = grp(x, z, 0, rz)
    if MIN:
        for (lx, ly) in [(-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)]:
            lc(g, lx, ly, 0, 1.45, 0.06, M['oak'], 12, r2=0.045)
        lb(g, -0.72, 0.72, -0.7, 0.72, 1.45, 1.6, M['oak'], bev=0.02)
        lb(g, -0.66, 0.66, -0.64, 0.6, 1.6, 1.7, M['cush2'], soft=0.04)
        lb(g, -0.7, 0.7, -0.72, -0.6, 2.4, 2.95, M['oak'], soft=0.04)
        for lx in (-0.6, 0.6):
            lc(g, lx, -0.66, 1.6, 2.5, 0.045, M['oak'], 10)
    elif TRAD:
        for (lx, ly) in [(-0.62, -0.6), (0.62, -0.6), (-0.62, 0.62), (0.62, 0.62)]:
            lc(g, lx, ly, 0, 1.45, 0.07, M['oakd'], 12)
        lb(g, -0.75, 0.75, -0.72, 0.75, 1.42, 1.58, M['oakd'], bev=0.02)
        lb(g, -0.6, 0.6, -0.58, 0.6, 1.58, 1.6, M['cane'], bev=0)
        for lx in (-0.66, 0.66):
            lb(g, lx - 0.06, lx + 0.06, -0.72, -0.6, 1.58, 3.35, M['oakd'], bev=0.01)
        lb(g, -0.72, 0.72, -0.72, -0.6, 3.15, 3.4, M['oakd'], bev=0.02)
        lb(g, -0.6, 0.6, -0.68, -0.64, 1.9, 3.15, M['cane'], bev=0)
        lb(g, -0.6, 0.6, -0.5, 0.55, 1.6, 1.78, M['cush1'], soft=0.05)
    else:
        for (lx, ly) in [(-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)]:
            lc(g, lx, ly, 0, 1.4, 0.04, M['gold'], 12)
        lb(g, -0.75, 0.75, -0.72, 0.75, 1.35, 1.8, M['bedfab'], soft=0.12)
        lb(g, -0.75, 0.75, -0.78, -0.48, 1.6, 3.4, M['bedfab'], soft=0.14, rot=(-6, 0, 0))


def living_ceiling():
    use('ceil')
    x1, x2, z1, z2 = 0, 15.0, 10.1, 20.1
    if TRAD:
        z = 11.0
        while z < 19.8:
            box(x1, z - 0.22, x2, z + 0.22, H - 0.55, H, M['oak'], bev=0.01)
            z += 2.2
        box(x1, z1, x2, z1 + 0.35, H - 0.6, H, M['oak'], bev=0.01)
        box(x1, z2 - 0.35, x2, z2, H - 0.6, H, M['oak'], bev=0.01)
        # ceiling fan
        use('main')
        cx, cz = 5.2, 15.2
        cyl(cx, cz, 0.04, 8.0, H - 0.6, M['brass'], 12)
        cyl(cx, cz, 0.42, 7.7, 8.05, M['brass'], 32, r2=0.35)
        cyl(cx, cz, 0.3, 7.55, 7.7, M['lampshade'], 32, r2=0.2)
        for i in range(4):
            a = i * 90 + 20
            g = grp(cx, cz, 7.85, a)
            lb(g, 0.3, 0.75, -0.04, 0.04, 0.12, 0.17, M['brass'], bev=0.003)
            lb(g, 0.6, 2.25, -0.22, 0.22, 0.08, 0.12, M['oak'], bev=0.015)
        point(cx, cz, 7.45, 20, WARM, 0.1)
    else:
        # floating perimeter tray with a cove glow
        w = 1.4 if LUX else 1.0
        yb = H - (0.9 if LUX else 0.7)
        for (a, b, c, d) in [(x1, z1, x2, z1 + w), (x1, z2 - w, x2, z2), (x1, z1 + w, x1 + w, z2 - w), (x2 - w, z1 + w, x2, z2 - w)]:
            box(a, b, c, d, yb, yb + 0.25, M['ceil'], bev=0)
        for (a, b, c, d) in [(x1 + w, z1 + w, x2 - w, z1 + w + 0.12), (x1 + w, z2 - w - 0.12, x2 - w, z2 - w),
                             (x1 + w, z1 + w, x1 + w + 0.12, z2 - w), (x2 - w - 0.12, z1 + w, x2 - w, z2 - w)]:
            box(a, b, c, d, yb + 0.25, yb + 0.45, M['ceil'], bev=0)
        for (a, b, c, d) in [(x1 + w - 0.25, z1 + w, x2 - w + 0.25, z1 + w - 0.06), (x1 + w - 0.25, z2 - w, x2 - w + 0.25, z2 - w + 0.06),
                             (x1 + w, z1 + w - 0.25, x1 + w - 0.06, z2 - w + 0.25), (x2 - w, z1 + w - 0.25, x2 - w + 0.06, z2 - w + 0.25)]:
            box(a, b, c, d, yb + 0.26, yb + 0.3, M['led'], bev=0)
        if LUX:
            # linear profile light over the sofa
            box(2.0, 18.6, 8.0, 18.75, yb - 0.01, yb, M['ledcool'], bev=0)
    use('main')
    yb = H if TRAD else H - (0.9 if LUX else 0.7)
    for (x, z) in [(0.55, 12.0), (0.55, 17.5), (12.8, 11.2), (12.8, 19.4)] if not TRAD else [(1.2, 12.0), (8.8, 12.0), (12.8, 11.2), (12.8, 19.4)]:
        downlight(x, z, 25, 70, WARM, yb)
    if not TRAD:
        for (x, z) in [(4.5, 12.6), (4.5, 17.6), (8.3, 12.6), (8.3, 17.6)]:
            downlight(x, z, 22, 80, WARM, H)


def mandir():
    """Pooja unit on the living-room wall beside the main door (face z=10.1)."""
    x1, x2 = 11.0, 12.75
    zf, d = 10.1, 1
    T = M['oakd']
    box(x1, zf + d * 1.1, x2, zf, 2.6, 2.85, T, bev=0.02)
    box(x1, zf + d * 1.05, x2, zf, 0.2, 2.6, T, bev=0.02)
    for xx in (x1 + 0.3, x2 - 0.3):
        sph(P(xx, zf + d * 1.12, 1.4), 0.04, M['brass'])
    box(x1 + 0.08, zf + d * 0.08, x2 - 0.08, zf + d * 0.02, 2.85, 5.6, M['led'] if False else M['accent2'], bev=0)
    for xx in (x1, x2 - 0.15):
        box(xx, zf + d * 1.0, xx + 0.15, zf, 2.85, 5.6, T, bev=0.01)
        cyl(xx + 0.075, zf + d * 0.95, 0.06, 2.85, 5.6, M['brass'], 12)
    box(x1 - 0.1, zf + d * 1.1, x2 + 0.05, zf, 5.6, 5.85, T, bev=0.02)
    for k in range(4):   # stepped shikhara top
        inset = 0.15 + k * 0.17
        box(x1 + inset, zf + d * 0.95 + k * 0.1, x2 - inset, zf, 5.85 + k * 0.18, 6.03 + k * 0.18, T, bev=0.015)
    sph(P((x1 + x2) / 2, zf + d * 0.4, 6.75), 0.08, M['brass'])
    # brass idol, diya, bells, flowers
    cx = (x1 + x2) / 2
    cyl(cx, zf + d * 0.4, 0.22, 2.85, 2.95, M['brass'], 24)
    sph(P(cx, zf + d * 0.4, 3.35), 0.12, M['brass'], scale=(0.8, 0.6, 1.3))
    sph(P(cx, zf + d * 0.4, 3.85), 0.06, M['brass'])
    cyl(cx - 0.45, zf + d * 0.75, 0.12, 2.85, 2.95, M['brass'], 16, r2=0.16)
    sph(P(cx - 0.45, zf + d * 0.75, 3.02), 0.015, M['bulb'], scale=(0.7, 0.7, 1.6))
    point(cx - 0.45, zf + d * 0.75, 3.1, 3, (1, 0.6, 0.3), 0.01)
    for xx in (x1 + 0.35, x2 - 0.35):
        rod(P(xx, zf + d * 0.6, 5.6), P(xx, zf + d * 0.6, 4.9), 0.002, M['brass'], 6)
        cyl(xx, zf + d * 0.6, 0.1, 4.7, 4.9, M['brass'], 16, r2=0.04)
    for i in range(14):
        t = i / 13
        sph(P(x1 + 0.2 + t * (x2 - x1 - 0.4), zf + d * 1.0, 5.5 - math.sin(t * math.pi) * 0.4), 0.03, M['marigold' if i % 2 else 'marigold2'])
    point(cx, zf + d * 0.5, 5.3, 8, (1, 0.75, 0.45), 0.1)


# =========================================================== BEDROOMS
def bed(x1, z1, x2, z2, head_min):
    hz = z1 if head_min else z2
    d = 1 if head_min else -1
    fz = z2 if head_min else z1
    if MIN:
        box(x1, z1, x2, z2, 0.25, 1.0, M['oak'], bev=0.03)
        box(x1 + 0.2, z1 + 0.2, x2 - 0.2, z2 - 0.2, 0.0, 0.25, M['matblack'], bev=0)
        box(x1 - 1.6, hz, x2 + 1.6, hz + d * 0.25, 0, 3.2, M['oakv'], bev=0.02)
        box(x1 - 0.1, hz + d * 0.25, x2 + 0.1, hz + d * 0.45, 1.0, 3.0, M['bedfab'], soft=0.1)
    elif TRAD:
        box(x1, z1, x2, z2, 0.6, 1.2, M['oakd'], bev=0.02)
        for (x, z) in [(x1 - 0.05, hz), (x2 + 0.05, hz), (x1 - 0.05, fz), (x2 + 0.05, fz)]:
            h = 5.2 if z == hz else 2.6
            cyl(x, z, 0.17, 0, h, M['oakd'], 16, r2=0.13)
            for yy in (0.4, 1.6, h - 0.2):
                sph(P(x, z, yy), 0.2 * F, M['oakd'])
        box(x1, hz, x2, hz + d * 0.22, 1.2, 4.4, M['oakd'], bev=0.02)
        for (xa, xb) in [(x1 + 0.3, x1 + 2.35), (x1 + 2.65, x2 - 0.3)]:
            box(xa, hz + d * 0.22, xb, hz + d * 0.28, 1.6, 3.9, M['oakd'], bev=0.03, seg=3)
            box(xa + 0.25, hz + d * 0.28, xb - 0.25, hz + d * 0.31, 1.85, 3.65, M['cane'], bev=0)
        hcyl((x1 + x2) / 2, hz, (x1 + x2) / 2, hz + d * 0.22, 4.4, 2.5, M['oakd'], 64)
        hcyl((x1 + x2) / 2, hz + d * 0.2, (x1 + x2) / 2, hz + d * 0.27, 4.4, 2.1, M['cane'], 64)
        box(x1, fz - d * 0.22, x2, fz, 1.2, 2.2, M['oakd'], bev=0.02)
    else:
        box(x1, z1, x2, z2, 0.35, 1.05, M['bedfab'], soft=0.08)
        box(x1 + 0.3, z1 + 0.3, x2 - 0.3, z2 - 0.3, 0.0, 0.35, M['gold'], bev=0.005)
        # full-width channel-tufted headboard wall
        n = 12
        wx1, wx2 = x1 - 2.4, x2 + 2.4
        for i in range(n):
            a = wx1 + (wx2 - wx1) * i / n
            b = wx1 + (wx2 - wx1) * (i + 1) / n
            box(a + 0.01, hz, b - 0.01, hz + d * 0.35, 0.6, 5.0, M['bedfab'], soft=0.12)
        box(wx1, hz, wx2, hz + d * 0.38, 5.0, 5.08, M['gold'], bev=0.003)
        box(wx1, hz, wx2, hz + d * 0.38, 0.5, 0.6, M['gold'], bev=0.003)
    # mattress, duvet, pillows, throw
    my = 1.0 if not TRAD else 1.2
    box(x1 + 0.1, z1 + 0.1 if head_min else z1 + 0.05, x2 - 0.1, z2 - 0.05 if head_min else z2 - 0.1, my, my + 0.7, M['linen'], soft=0.12)
    dz1, dz2 = (hz + d * 1.9, fz) if head_min else (fz, hz + d * 1.9)
    box(x1 + 0.02, dz1, x2 - 0.02, dz2, my + 0.35, my + 0.82, M['linen'] if not TRAD else M['bedfab'], soft=0.15)
    box(x1 + 0.4, hz + d * 1.6, x2 - 0.4, hz + d * 2.3, my + 0.7, my + 0.86, M['linen'] if not TRAD else M['bedfab'], soft=0.08, rot=(4 * d, 0, 0))
    w = (x2 - x1 - 0.7) / 2
    for xs in (x1 + 0.3, x1 + 0.4 + w):
        box(xs, hz + d * 0.5, xs + w, hz + d * 1.55, my + 0.7, my + 1.15, M['linen'], soft=0.2, rot=(-12 * d, 0, 0))
    for i, (xs, m) in enumerate([(x1 + 0.9, M['cush1']), (x1 + 2.0, M['cush3']), (x1 + 3.1, M['cush1'])]):
        box(xs, hz + d * 1.4, xs + 1.05, hz + d * 1.75, my + 0.8, my + 1.75, m, soft=0.16, rot=(-18 * d, 0, (i - 1) * 6))
    tz1, tz2 = (fz - d * 2.1, fz + d * 0.05) if True else (0, 0)
    box(x1 - 0.06, min(tz1, tz2), x2 + 0.06, max(tz1, tz2), my + 0.82, my + 0.9, M['throw'], soft=0.04)


def side_table(x1, z1, x2, z2):
    if MIN:
        box(x1, z1, x2, z2, 0.0, 1.9, M['oak'], bev=0.02)
    elif TRAD:
        box(x1, z1, x2, z2, 0.5, 2.0, M['oakd'], bev=0.02)
        for (x, z) in [(x1 + 0.1, z1 + 0.1), (x2 - 0.1, z1 + 0.1), (x1 + 0.1, z2 - 0.1), (x2 - 0.1, z2 - 0.1)]:
            cyl(x, z, 0.07, 0, 0.5, M['oakd'], 12)
        sph(P((x1 + x2) / 2, max(z1, z2) + 0.03, 1.3), 0.015, M['brass'])
    else:
        box(x1, z1, x2, z2, 1.0, 1.95, M['oak'], bev=0.01)
        box(x1, z1, x2, z2, 1.95, 2.0, M['gold'], bev=0.003)
        box(x1 + 0.1, z1 + 0.1, x2 - 0.1, z2 - 0.1, 0.96, 1.0, M['led'], bev=0)


def wardrobe(x1, z1, x2, z2, top=8.9):
    """Against a wall at x=x2 (fronts face -x)."""
    mat = M['wardrobe']
    box(x1, z1, x2, z2, 0.3, top, mat, bev=0.006)
    box(x1 + 0.05, z1, x2, z2, 0, 0.3, M['matblack'], bev=0)
    n = max(2, round((z2 - z1) / 2.0))
    L = (z2 - z1) / n
    for i in range(1, n):
        p = z1 + i * L
        box(x1 - 0.005, p - 0.012, x1 + 0.01, p + 0.012, 0.3, top, M['matblack'], bev=0)
    box(x1 - 0.005, z1, x1 + 0.01, z2, 7.38, 7.42, M['matblack'], bev=0)
    for i in range(n):
        za, zb = z1 + i * L, z1 + (i + 1) * L
        if LUX:
            box(x1 - 0.02, za + 0.15, x1, zb - 0.15, 1.0, 7.2, M['bronzeglass'], bev=0)
            box(x1 - 0.06, zb - 0.1 if i % 2 == 0 else za + 0.06, x1 - 0.02, zb - 0.06 if i % 2 == 0 else za + 0.1, 2.0, 5.5, M['gold'], bev=0.003)
        elif TRAD:
            for (ya, yb) in [(0.6, 3.6), (3.9, 7.1)]:
                box(x1 - 0.04, za + 0.2, x1, zb - 0.2, ya, yb, mat, bev=0.02, seg=3)
            sph(P(x1 - 0.05, zb - 0.25 if i % 2 == 0 else za + 0.25, 3.75), 0.02, M['brass'])
        else:
            box(x1 - 0.05, zb - 0.08 if i % 2 == 0 else za + 0.02, x1, zb - 0.02 if i % 2 == 0 else za + 0.08, 3.0, 4.6, M['matblack'], bev=0.003)


def bedroom2():
    use('main')
    box(1.4, 2.2, 7.8, 8.4, 0, 0.035, M['rug2'], soft=0.01)
    bed(2.1, 0.05, 7.1, 6.6, True)
    side_table(0.4, 0.1, 1.75, 1.45); side_table(7.45, 0.1, 8.6, 1.45)
    table_lamp(1.07, 0.75, 1.9 if not LUX else 2.0); table_lamp(8.0, 0.75, 1.9 if not LUX else 2.0)
    books(7.6, 0.9, 1.9 if not LUX else 2.0, 3, 'x')
    wardrobe(8.7, 0.05, 10.7, 6.4)
    ac_unit(3.2, 6.0, 0.0, 'x', 7.75, 1)
    # accent chair by the window
    g = grp(1.6, 7.7, 0, -40)
    if TRAD:
        for (lx, ly) in [(-0.8, -0.7), (0.8, -0.7), (-0.8, 0.7), (0.8, 0.7)]:
            lc(g, lx, ly, 0, 1.2, 0.07, M['oakd'], 12)
        lb(g, -0.9, 0.9, -0.85, 0.85, 1.1, 1.3, M['oakd'], bev=0.02)
        lb(g, -0.8, 0.8, -0.75, 0.75, 1.3, 1.6, M['cush2'], soft=0.1)
        lb(g, -0.9, 0.9, -0.85, -0.65, 1.3, 3.2, M['oakd'], bev=0.02)
        lb(g, -0.75, 0.75, -0.66, -0.62, 1.6, 3.0, M['cane'], bev=0)
        for lx in (-0.9, 0.75):
            lb(g, lx, lx + 0.15, -0.85, 0.85, 1.3, 2.2, M['oakd'], bev=0.02)
    else:
        mat = M['cush1'] if LUX else M['bedfab']
        for (lx, ly) in [(-0.75, -0.65), (0.75, -0.65), (-0.75, 0.75), (0.75, 0.75)]:
            lc(g, lx, ly, 0, 0.9, 0.06, M['oak'] if MIN else M['gold'], 12, r2=0.04)
        lb(g, -1.0, 1.0, -0.9, 0.9, 0.85, 1.6, mat, soft=0.2)
        lb(g, -1.0, 1.0, -0.95, -0.45, 1.4, 3.0, mat, soft=0.25, rot=(-8, 0, 0))
        for lx in (-1.0, 0.65):
            lb(g, lx, lx + 0.35, -0.9, 0.8, 1.4, 2.25, mat, soft=0.15)
    plant(0.55, 8.6, M, 'snake', 3.2, 'pot', 0.4, 1.0, seed=11)
    frame_art('x', 9.0, 3.0, 5.6, 3.6, 5.8, M['art2'], -1)
    curtains_on('z', 0.18, 1.4, 7.7, 8.7)
    if not TRAD:
        use('ceil')
        box(0.0, 0.0, 8.6, 9.0, H - 0.5, H - 0.48, M['ceil'], bev=0) if False else None
        use('main')
    for (x, z) in [(2.2, 2.8), (6.8, 2.8), (4.5, 7.6)]:
        downlight(x, z, 22, 75)


def master():
    use('main')
    box(1.4, 21.6, 7.8, 27.6, 0, 0.035, M['rug2'], soft=0.01)
    bed(2.1, 22.85, 7.1, 29.35, False)
    side_table(0.4, 28.0, 1.75, 29.35); side_table(7.45, 28.0, 8.6, 29.35)
    table_lamp(1.07, 28.65, 1.9 if not LUX else 2.0); table_lamp(8.0, 28.65, 1.9 if not LUX else 2.0)
    wardrobe(8.7, 23.0, 10.7, 29.35)
    ac_unit(3.2, 6.0, 29.4, 'x', 7.75, -1)
    # dresser + mirror + stool
    zf = 20.4
    if TRAD:
        box(0.9, zf, 4.6, zf + 1.4, 0.4, 2.7, M['oakd'], bev=0.02)
        for (x1, x2) in [(1.0, 2.7), (2.8, 4.5)]:
            box(x1, zf + 1.4, x2, zf + 1.44, 0.55, 2.55, M['oakd'], bev=0.02, seg=3)
            sph(P((x1 + x2) / 2, zf + 1.47, 2.3), 0.015, M['brass'])
        box(1.3, zf, 4.2, zf + 0.15, 2.7, 7.0, M['oakd'], bev=0.02)
        box(1.55, zf + 0.15, 3.95, zf + 0.18, 3.0, 6.7, M['mirror'], bev=0)
        cyl(2.75, zf + 0.12, 1.2, 6.5, 7.0, M['oakd'], 32, r2=0.6)
    elif LUX:
        box(0.9, zf, 4.6, zf + 1.4, 1.0, 2.6, M['oak'], bev=0.01)
        box(0.9, zf, 4.6, zf + 1.4, 2.6, 2.7, M['counter'], bev=0.005)
        box(1.4, zf, 4.1, zf + 0.08, 3.2, 7.4, M['mirror'], bev=0.003)
        box(1.35, zf, 1.4, zf + 0.1, 3.2, 7.4, M['led'], bev=0); box(4.1, zf, 4.15, zf + 0.1, 3.2, 7.4, M['led'], bev=0)
    else:
        box(0.9, zf, 4.6, zf + 1.4, 0.4, 2.7, M['white'], bev=0.01)
        box(0.9, zf, 4.6, zf + 1.4, 2.7, 2.8, M['oak'], bev=0.01)
        sph(P(2.75, zf + 0.06, 5.0), 1.3 * F, M['mirror'], scale=(1, 0.03, 1.25), seg=48, ring=24)
    cyl(2.75, zf + 2.2, 0.55, 0, 1.5, M['cush1'] if not TRAD else M['cush2'], 32)
    for (x, z, m) in [(1.4, zf + 0.6, M['vase']), (4.0, zf + 0.5, M['book3'])]:
        cyl(x, z, 0.12, 2.8, 3.3, m, 16)
    plant(9.6, 21.7, M, 'snake' if not LUX else 'fiddle', 3.6, 'pot', 0.45, 1.1, seed=21)
    curtains_on('z', 0.18, 21.6, 28.3, 8.7)
    for (x, z) in [(2.2, 26.6), (6.8, 26.6), (4.5, 22.0)]:
        downlight(x, z, 22, 75)


# =========================================================== KITCHEN
def kitchen():
    use('main')
    KB, CT, SP = M['k_base'], M['counter'], M['splash']
    top = 2.85
    # backsplash
    box(21.66, 15.3, 21.7, 23.5, top, 5.1, SP, bev=0)
    box(17.3, 15.3, 21.7, 15.34, top, 5.1, SP, bev=0)
    # base units (long run on the far wall, short leg with the sink)
    box(19.75, 15.3, 21.7, 23.5, 0.35, top - 0.13, KB, bev=0.006)
    box(17.3, 15.3, 19.75, 17.25, 0.35, top - 0.13, KB, bev=0.006)
    box(19.85, 15.3, 21.7, 23.5, 0, 0.35, M['matblack'], bev=0)
    box(17.3, 15.3, 19.75, 17.15, 0, 0.35, M['matblack'], bev=0)
    z = 15.3 + 1.9
    while z < 23.4:
        box(19.73, z - 0.012, 19.76, z + 0.012, 0.35, top - 0.13, M['matblack'], bev=0)
        z += 1.6
    for yy in (1.3, 2.05):
        box(19.73, 18.6, 19.76, 21.0, yy - 0.012, yy + 0.012, M['matblack'], bev=0)
    box(18.5, 17.24, 18.52, 17.27, 0.35, top - 0.13, M['matblack'], bev=0)
    # handles
    def handle_z(xf, z1, z2, y):
        if TRAD:
            sph(P(xf - 0.03, (z1 + z2) / 2, y), 0.016, M['brass'])
        elif LUX:
            box(xf - 0.03, z1, xf, z2, y - 0.02, y + 0.02, M['gold'], bev=0.002)
        else:
            box(xf - 0.04, z1, xf, z2, y - 0.015, y + 0.015, M['matblack'], bev=0.002)
    z = 15.3 + 1.9
    while z < 23.4:
        handle_z(19.73, z + 0.2, z + 0.9, top - 0.35)
        z += 1.6
    # counter top with a hole for the sink
    box(19.6, 15.3, 21.72, 23.52, top - 0.13, top, CT, bev=0.006)
    sx1, sx2, sz1, sz2 = 17.75, 19.3, 15.6, 16.95
    box(17.2, 15.3, 19.6, sz1, top - 0.13, top, CT, bev=0.006)
    box(17.2, sz2, 19.6, 17.4, top - 0.13, top, CT, bev=0.006)
    box(17.2, sz1, sx1, sz2, top - 0.13, top, CT, bev=0.006)
    box(sx2, sz1, 19.6, sz2, top - 0.13, top, CT, bev=0.006)
    sb = top - 0.75
    box(sx1, sz1, sx2, sz2, sb, sb + 0.03, M['steel'], bev=0)
    for (a, b, c, d) in [(sx1, sz1, sx1 + 0.03, sz2), (sx2 - 0.03, sz1, sx2, sz2), (sx1, sz1, sx2, sz1 + 0.03), (sx1, sz2 - 0.03, sx2, sz2)]:
        box(a, b, c, d, sb, top, M['steel'], bev=0)
    cyl((sx1 + sx2) / 2, (sz1 + sz2) / 2, 0.08, sb + 0.03, sb + 0.035, M['chrome'], 24)
    # tap
    tx, tz = (sx1 + sx2) / 2, 15.45
    cyl(tx, tz, 0.07, top, top + 1.2, M['chrome'] if not LUX else M['gold'], 20)
    torus(P(tx, tz + 0.3, top + 1.2), 0.3 * F, 0.06 * F, M['chrome'] if not LUX else M['gold'], 24, 10, rot=(0, 90, 0), arc=0.5)
    cyl(tx, tz + 0.6, 0.06, top + 0.95, top + 1.2, M['chrome'] if not LUX else M['gold'], 16)
    # gas hob (3 burners) with cast-iron grates
    hx1, hx2, hz1, hz2 = 20.0, 21.45, 18.75, 21.05
    box(hx1, hz1, hx2, hz2, top, top + 0.05, M['screen'], bev=0.004)
    for (bz, r) in [(19.2, 0.28), (19.9, 0.35), (20.6, 0.28)]:
        cyl(20.72, bz, r, top + 0.05, top + 0.1, M['steel'] if not TRAD else M['brass'], 32)
        cyl(20.72, bz, r * 0.5, top + 0.1, top + 0.13, M['black'], 24)
        for k in range(4):
            g = grp(20.72, bz, top + 0.13, k * 45)
            lb(g, -r - 0.1, r + 0.1, -0.02, 0.02, 0, 0.05, M['black'], bev=0.002)
    for z in (19.0, 19.55, 20.25, 20.85):
        c = cyl(20.15, z, 0.07, top + 0.05, top + 0.14, M['steel'], 16)
    # pressure cooker + kadhai on the hob
    cyl(20.72, 19.2, 0.38, top + 0.18, top + 0.9, M['steel'], 32)
    cyl(20.72, 19.2, 0.12, top + 0.9, top + 1.02, M['black'], 16)
    hcyl(20.72, 19.2, 20.72, 18.4, top + 0.85, 0.05, M['black'], 12)
    cyl(20.72, 20.6, 0.42, top + 0.16, top + 0.42, M['black'] if not TRAD else M['copper'], 32, r2=0.5)
    # chimney
    if LUX:
        box(20.6, 18.75, 21.7, 21.05, 5.4, 6.0, M['black'], bev=0.01)
        g = grp(20.6, 19.9, 5.4, 0)
        sl = lb(g, -0.15, 1.1, -1.15, 1.15, 0, 0.06, M['screen'], bev=0.005)
        sl.rotation_euler = (0, math.radians(-35), 0)
        box(21.1, 19.4, 21.7, 20.4, 6.0, H, M['black'], bev=0.005)
    else:
        box(20.2, 18.75, 21.7, 21.05, 6.0, 6.4, M['steel'] if MIN else M['black'], bev=0.01)
        box(21.0, 19.45, 21.7, 20.35, 6.4, H, M['steel'] if MIN else M['black'], bev=0.005)
        box(20.22, 18.8, 20.24, 21.0, 6.05, 6.35, M['ledcool'], bev=0) if False else None
    # wall cabinets
    for (a, b) in [(15.3, 18.65), (21.15, 22.6)]:
        box(20.45, a, 21.7, b, 5.1, 7.6, KB if not MIN else M['k_top'], bev=0.006)
        z = a + 1.6
        while z < b - 0.3:
            box(20.43, z - 0.01, 20.46, z + 0.01, 5.1, 7.6, M['matblack'], bev=0)
            z += 1.6
        handle_z(20.45, a + 0.3, a + 0.9, 5.3)
        box(20.5, a, 21.7, b, 5.06, 5.1, M['ledcool'], bev=0)
    box(17.3, 15.3, 19.6, 16.55, 5.1, 7.6, KB if not MIN else M['k_top'], bev=0.006)
    box(18.44, 16.55, 18.46, 16.58, 5.1, 7.6, M['matblack'], bev=0)
    box(17.3, 15.35, 19.6, 16.55, 5.06, 5.1, M['ledcool'], bev=0)
    point(20.9, 17.0, 4.95, 6, NEUTRAL, 0.2); point(20.9, 22.0, 4.95, 5, NEUTRAL, 0.2)
    point(18.4, 15.9, 4.95, 5, NEUTRAL, 0.2)
    # fridge (double door) + loft above
    fmat = M['steel'] if not LUX else M['black']
    box(15.35, 15.35, 17.2, 17.25, 0.0, 6.0, fmat, bev=0.03, seg=3)
    box(17.19, 16.29, 17.22, 16.31, 0.1, 5.9, M['matblack'], bev=0)
    for (z1, z2) in [(16.1, 16.2), (16.4, 16.5)]:
        box(17.2, z1, 17.3, z2, 2.4, 4.6, M['chrome'] if not LUX else M['gold'], bev=0.01)
    box(17.21, 15.6, 17.23, 16.0, 4.0, 4.8, M['screen'], bev=0)
    box(15.35, 15.35, 17.25, 17.3, 6.6, H, KB if not MIN else M['k_top'], bev=0.006)
    # microwave + mixer + kettle + jars + RO purifier
    box(20.15, 21.5, 21.55, 23.1, top, top + 1.0, M['black'], bev=0.02)
    box(20.13, 21.65, 20.15, 22.6, top + 0.12, top + 0.88, M['screen'], bev=0)
    box(20.13, 22.7, 20.15, 22.95, top + 0.3, top + 0.8, M['steel'], bev=0)
    cyl(21.1, 16.0, 0.3, top, top + 0.35, M['plastic'], 24)
    cyl(21.1, 16.0, 0.22, top + 0.35, top + 1.05, M['cglass'], 24, r2=0.25)
    cyl(21.1, 16.0, 0.25, top + 1.05, top + 1.15, M['black'], 24)
    cyl(21.2, 17.0, 0.3, top, top + 0.7, M['steel'] if not TRAD else M['copper'], 24, r2=0.26)
    for i in range(5):
        cyl(21.45, 21.2 - 0.0 + i * 0.0, 0, 0, 0, M['steel']) if False else None
    for i in range(4):
        cyl(18.0 + i * 0.4, 16.0 if i > 10 else 17.05, 0.14, top, top + 0.55, M['cglass'], 20)
        cyl(18.0 + i * 0.4, 17.05, 0.15, top + 0.55, top + 0.62, M['oak'], 20)
    # masala dabba
    cyl(20.4, 22.0 - 0.0, 0.0, 0, 0, M['steel']) if False else None
    box(21.36, 17.35, 21.66, 18.35, 3.4, 4.9, M['appl'], soft=0.04)
    box(21.34, 17.55, 21.36, 18.15, 4.1, 4.6, M['blue'], bev=0)
    cyl(21.2, 17.85, 0.03, 3.2, 3.4, M['chrome'], 8)
    # utensil rail
    hcyl(21.62, 21.2, 21.62, 22.5, 4.4, 0.025, M['steel'] if not LUX else M['gold'], 12)
    for i in range(4):
        z = 21.4 + i * 0.32
        box(21.58, z - 0.03, 21.6, z + 0.03, 3.5, 4.4, M['steel'], bev=0.003)
        sph(P(21.55, z, 3.5), 0.05, M['steel'], scale=(0.6, 1, 0.5))
    # herbs on the window sill
    for i, x in enumerate((18.0, 19.0, 20.0)):
        plant(x, 23.52, M, 'snake' if i == 1 else 'rubber', 1.5, 'pot', 0.18, 0.4, seed=30 + i, y0=3.6)
    # roller blind on the kitchen window
    box(17.3, 23.42, 21.6, 23.47, 6.1, 7.0, M['linen'], bev=0)
    hcyl(17.25, 23.45, 21.65, 23.45, 7.0, 0.08, M['white'], 16)
    for (x, z) in [(17.3, 19.0), (19.6, 21.0), (17.6, 22.6)]:
        downlight(x, z, 18, 85, NEUTRAL)
    # kitchen ceiling slab already in shell


# =========================================================== PASSAGE + TOILETS
def passage():
    use('main')
    box(13.3, 20.7, 14.95, 22.3, 0, 2.8, M['appl'], bev=0.03, seg=3)
    torus(P(13.28, 21.5, 1.45), 0.55 * F, 0.06 * F, M['chrome'], 48, 10, rot=(0, 90, 0))
    disc(P(13.27, 21.5, 1.45), 0.5 * F, M['cglass'], rot=(0, -90, 0))
    disc(P(13.29, 21.5, 1.45), 0.48 * F, M['black'], rot=(0, -90, 0))
    box(13.28, 20.8, 13.3, 21.7, 2.4, 2.65, M['screen'], bev=0)
    cyl(13.27, 22.0, 0.1, 2.45, 2.6, M['steel'], 16, rot=(0, 90, 0)) if False else None
    box(13.3, 20.7, 14.95, 22.3, 4.8, 4.9, M['oak'], bev=0.005)
    for i, m in enumerate((M['plastic'], M['blue'] if False else M['cush1'], M['plastic'])):
        box(13.6 + i * 0.45, 21.0, 13.95 + i * 0.45, 21.4, 4.9, 5.5 - i * 0.1, m, soft=0.04)
    downlight(12.0, 21.8, 18, 85)


def toilet(zWC, zB, zSh1, zSh2, door_z):
    use('main')
    # wall tiles to 6'2" (below the vent windows), leaving the door openings clear
    first = zWC < 15
    za, zb = (3.15, 9.0) if first else (23.6, 29.4)
    TW = M['bathwall']; th = 6.2
    box(14.96, za, 15.0, zb, 0, th, TW, bev=0)
    if first:
        box(11.0, za, 11.04, 6.45, 0, th, TW, bev=0)
        box(11.0, za, 15.0, za + 0.04, 0, th, TW, bev=0)
        box(11.0, zb - 0.04, 15.0, zb, 0, th, TW, bev=0)
    else:
        box(11.0, za, 11.04, zb, 0, th, TW, bev=0)
        box(13.55, za, 15.0, za + 0.04, 0, th, TW, bev=0)
        box(11.0, zb - 0.04, 15.0, zb, 0, th, TW, bev=0)
    # wall-hung WC + concealed cistern ledge + flush plate
    box(14.4, zWC - 0.9, 14.96, zWC + 0.9, 0, 3.4, TW, bev=0.004)
    box(14.39, zWC - 0.25, 14.4, zWC + 0.25, 3.6, 3.95, M['chrome'], bev=0) if False else box(14.38, zWC - 0.25, 14.4, zWC + 0.25, 2.6, 3.0, M['chrome'] if not LUX else M['gold'], bev=0.003)
    box(13.2, zWC - 0.6, 14.4, zWC + 0.6, 1.0, 1.32, M['ceramic'], soft=0.2)
    box(13.4, zWC - 0.55, 14.4, zWC + 0.55, 1.32, 1.4, M['ceramic'], soft=0.1)
    box(14.1, zWC - 0.45, 14.4, zWC + 0.45, 0.6, 1.0, M['ceramic'], soft=0.1)
    cyl(14.6, zWC + 1.1, 0.03, 2.5, 3.0, M['chrome'], 8) if False else None
    # health faucet
    box(14.9, zWC + 1.05, 14.96, zWC + 1.2, 2.2, 2.6, M['chrome'], bev=0.01)
    # vanity + basin + mirror
    vt = M['oak'] if not LUX else M['k_base']
    box(14.0, zB - 0.75, 14.96, zB + 0.75, 1.6, 2.6, vt, bev=0.01)
    box(13.95, zB - 0.8, 14.96, zB + 0.8, 2.6, 2.7, M['counter'], bev=0.005)
    cyl(14.45, zB, 0.55, 2.7, 3.05, M['ceramic'], 40, r2=0.62)
    cyl(14.45, zB, 0.5, 2.95, 3.06, M['screen'], 40) if False else None
    cyl(14.85, zB, 0.04, 2.7, 3.35, M['chrome'] if not LUX else M['gold'], 12)
    hcyl(14.85, zB, 14.55, zB, 3.35, 0.035, M['chrome'] if not LUX else M['gold'], 12)
    if LUX:
        box(14.9, zB - 0.8, 14.96, zB + 0.8, 3.6, 6.4, M['mirror'], bev=0.005)
        box(14.88, zB - 0.82, 14.96, zB + 0.82, 3.55, 3.6, M['led'], bev=0)
    else:
        sph(P(14.94, zB, 5.0), 0.8 * F, M['mirror'], scale=(0.03, 1, 1.25), seg=40, ring=20)
    # shower: glass partition, rain head, mixer, drain
    box(12.78, zSh1, 12.82, zSh2, 0.03, 6.6, M['cglass'], bev=0)
    box(12.76, zSh1, 12.84, zSh1 + 0.06, 0.03, 6.6, M['chrome'] if not LUX else M['gold'], bev=0)
    zc = (zSh1 + zSh2) / 2
    wallz = za + 0.04 if zSh1 < za + 0.5 else zb - 0.04
    cyl(11.7, zc, 0.38, 7.25, 7.3, M['chrome'] if not LUX else M['gold'], 32)
    hcyl(11.04, zc, 11.7, zc, 7.35, 0.04, M['chrome'], 10)
    box(11.04, zc - 0.2, 11.12, zc + 0.2, 3.6, 4.0, M['chrome'] if not LUX else M['gold'], bev=0.01)
    box(11.6, zc - 0.3, 12.4, zc + 0.3, 0.03, 0.035, M['steel'], bev=0)
    # geyser high on the wall over the WC + towel rail + exhaust
    box(14.2, zWC - 0.9, 14.96, zWC + 0.6, 7.2, 8.6, M['appl'], soft=0.08)
    box(14.18, zWC - 0.2, 14.2, zWC - 0.1, 7.6, 7.7, M['redled'], bev=0)
    hcyl(11.1, zWC - 0.8, 11.1, zWC + 0.8, 4.6, 0.03, M['chrome'], 10)
    box(11.04, zWC - 0.7, 11.16, zWC + 0.7, 3.2, 4.6, M['towel'], soft=0.05)
    downlight(13.0, (za + zb) / 2, 16, 90, NEUTRAL)


# =========================================================== ENTRANCE (lobby outside the main door)
def entrance():
    use('main')
    lx1, lx2, lz1, lz2 = 15.6, 24.6, 3.5, 14.7
    box(lx1, lz1, lx2, lz2, -0.4, 0, M['lobbyfloor'], bev=0)
    box(lx2, lz1, lx2 + 0.6, lz2, 0, H, M['lobbywall'], bev=0)
    box(lx1, lz1 - 0.6, lx2 + 0.6, lz1, 0, H, M['lobbywall'], bev=0)
    box(lx1, lz2, lx2, lz2 + 0.3, 0, H, M['lobbywall'], bev=0)
    use('ceil')
    box(lx1, lz1, lx2, lz2, H, H + 0.4, M['ceil'], bev=0)
    use('main')
    wx = 15.6      # lobby face of the flat's back wall
    dz1, dz2 = 10.3, 13.4
    # door surround / cladding
    if TRAD:
        # carved teak surround, brass bells, toran, rangoli, diyas
        box(wx, dz1 - 0.7, wx + 0.12, dz1, 0, 7.6, M['maindoor'], bev=0.02)
        box(wx, dz2, wx + 0.12, dz2 + 0.7, 0, 7.6, M['maindoor'], bev=0.02)
        box(wx, dz1 - 0.7, wx + 0.18, dz2 + 0.7, 7.0, 7.9, M['maindoor'], bev=0.03)
        for zz in (dz1 - 0.35, dz2 + 0.35):
            for yy in (1.0, 2.5, 4.0, 5.5):
                sph(P(wx + 0.13, zz, yy), 0.022, M['brass'], scale=(0.6, 1, 1))
        box(wx + 0.12, dz1 - 0.6, wx + 0.15, dz2 + 0.6, 7.25, 7.3, M['brass'], bev=0)
        # toran: mango leaves + marigold strings
        me = lib._leafmesh('oval')
        n = 22
        for i in range(n):
            t = i / (n - 1)
            z = dz1 - 0.3 + t * (dz2 - dz1 + 0.6)
            sag = math.sin(t * math.pi) * 0.25
            sph(P(wx + 0.25, z, 6.95 - sag), 0.035, M['marigold' if i % 2 else 'marigold2'])
            ob = link(bpy.data.objects.new('toranleaf', me), None)
            ob.location = P(wx + 0.25, z, 6.9 - sag)
            ob.scale = (0.6 * F, 0.6 * F, 0.6 * F)
            ob.rotation_euler = (0, math.radians(90), math.radians(90 + (i % 3 - 1) * 8))
            lib._setmat(ob, M['leaf'])
        for z in (dz1 - 0.25, dz2 + 0.25):
            for k in range(6):
                sph(P(wx + 0.22, z, 6.9 - k * 0.12), 0.035, M['marigold' if k % 2 else 'marigold2'])
        # hanging brass bells
        for z in (dz1 - 0.35, dz2 + 0.35):
            rod(P(wx + 0.3, z, 7.6), P(wx + 0.3, z, 6.6), 0.002, M['brass'], 6)
            cyl(wx + 0.3, z, 0.15, 6.3, 6.6, M['brass'], 24, r2=0.05)
        # rangoli on the floor
        disc(P(18.0, 11.85, 0.006), 1.3 * F, M['rangoli1'], seg=64)
        torus(P(18.0, 11.85, 0.006), 1.3 * F, 0.04 * F, M['marigold'], 64, 6)
        for i in range(8):
            a = math.radians(i * 45)
            x, z = 18.0 + math.cos(a) * 1.6, 11.85 + math.sin(a) * 1.6
            cyl(x, z, 0.1, 0, 0.08, M['pot'], 16, r2=0.14)
            sph(P(x, z, 0.14), 0.012, M['bulb'], scale=(0.7, 0.7, 1.6))
            point(x, z, 0.2, 0.8, (1, 0.6, 0.3), 0.01)
        # brass lanterns as wall lights
        for z in (dz1 - 1.3, dz2 + 0.9):
            box(wx, z - 0.1, wx + 0.3, z + 0.1, 6.0, 6.1, M['brass'], bev=0.005)
            cyl(wx + 0.45, z, 0.25, 5.1, 5.9, M['lampshade'], 6, r2=0.25)
            cyl(wx + 0.45, z, 0.3, 5.9, 6.1, M['brass'], 6, r2=0.05)
            point(wx + 0.45, z, 5.5, 14, (1, 0.7, 0.4), 0.05)
        plant(16.3, 4.4, M, 'palm', 5.0, 'pot2', 0.55, 1.4, seed=41)
        plant(16.3, 14.1, M, 'rubber', 3.0, 'pot', 0.4, 1.4, seed=42)
    elif LUX:
        # book-matched marble portal with gold reveals, backlit nameplate
        box(wx, dz1 - 1.6, wx + 0.15, dz1, 0, 8.6, M['tvwall'], bev=0.003)
        box(wx, dz2, wx + 0.15, dz2 + 1.1, 0, 8.6, M['tvwall'], bev=0.003)
        box(wx, dz1, wx + 0.15, dz2, 7.0, 8.6, M['tvwall'], bev=0.003)
        box(wx + 0.15, dz1 - 0.08, wx + 0.2, dz1, 0, 7.05, M['gold'], bev=0)
        box(wx + 0.15, dz2, wx + 0.2, dz2 + 0.08, 0, 7.05, M['gold'], bev=0)
        box(wx + 0.15, dz1 - 0.08, wx + 0.2, dz2 + 0.08, 7.0, 7.08, M['gold'], bev=0)
        box(wx, dz1 - 1.65, wx + 0.18, dz1 - 1.6, 0, 8.6, M['gold'], bev=0)
        box(wx, dz2 + 1.1, wx + 0.18, dz2 + 1.15, 0, 8.6, M['gold'], bev=0)
        box(wx + 0.15, dz1 - 1.35, wx + 0.22, dz1 - 0.35, 5.0, 5.4, M['black'], bev=0.005)
        box(wx + 0.15, dz1 - 1.3, wx + 0.18, dz1 - 0.4, 4.98, 5.0, M['led'], bev=0)
        box(wx + 0.22, dz1 - 1.25, wx + 0.225, dz1 - 0.45, 5.15, 5.25, M['gold'], bev=0)
        # console + round mirror + vase
        box(wx + 0.2, 4.6, wx + 1.3, 8.2, 2.6, 2.75, M['tvwall'], bev=0.005)
        for z in (4.8, 8.0):
            box(wx + 0.3, z - 0.05, wx + 1.2, z + 0.05, 0, 2.6, M['gold'], bev=0.003)
        sph(P(wx + 0.22, 6.4, 5.0), 1.4 * F, M['mirror'], scale=(0.02, 1, 1), seg=48, ring=24)
        torus(P(wx + 0.23, 6.4, 5.0), 1.4 * F, 0.04 * F, M['gold'], 64, 8, rot=(0, 90, 0))
        vase_flowers(wx + 0.7, 7.4, 2.75, 1.3)
        for z in (dz1 - 1.9, dz2 + 1.4):
            box(wx, z - 0.12, wx + 0.18, z + 0.12, 4.6, 6.6, M['gold'], bev=0.01)
            box(wx + 0.18, z - 0.08, wx + 0.2, z + 0.08, 4.7, 6.5, M['led'], bev=0)
            point(wx + 0.35, z, 5.6, 6, WARM, 0.1)
        plant(16.5, 4.4, M, 'palm', 5.6, 'pot', 0.55, 1.8, seed=43)
    else:
        # oak-slat surround, minimalist house number, planter
        z = dz1 - 1.4
        while z < dz1 - 0.05:
            box(wx, z, wx + 0.12, z + 0.1, 0, 8.6, M['oakv'], bev=0.004)
            z += 0.16
        box(wx + 0.12, dz1 - 1.1, wx + 0.13, dz1 - 0.5, 5.4, 5.9, M['matblack'], bev=0)
        box(wx + 0.12, dz1 - 1.05, wx + 0.135, dz1 - 0.95, 5.5, 5.8, M['white'], bev=0)
        box(wx + 0.12, dz1 - 0.85, wx + 0.135, dz1 - 0.6, 5.5, 5.8, M['white'], bev=0)
        box(wx, dz1 - 0.05, wx + 0.06, dz2 + 0.05, 7.0, 7.12, M['matblack'], bev=0)
        cyl(16.3, 8.2, 0.5, 0, 1.6, M['pot'], 40, r2=0.42)
        plant(16.3, 8.2, M, 'fiddle', 5.8, 'pot', 0.5, 1.6, seed=44)
        box(15.65, 4.6, 16.9, 7.4, 1.4, 1.55, M['oak'], bev=0.02)
        for z in (4.8, 7.2):
            box(15.75, z - 0.08, 16.8, z + 0.08, 0, 1.4, M['oak'], bev=0.01)
        for z in (dz1 - 1.8, dz2 + 0.75):
            cyl(wx + 0.12, z, 0.18, 6.0, 6.6, M['matblack'], 24, rot=(0, 0, 0))
            point(wx + 0.25, z, 5.9, 8, WARM, 0.05)
    # doormat (the traditional entrance has a rangoli instead)
    if not TRAD:
        box(16.0, 10.5, 18.0, 13.2, 0, 0.05, M['rug'], soft=0.01)
    # video doorbell (camera + bell button) on the latch side
    vz = dz2 + 0.42
    box(wx, vz - 0.14, wx + 0.12, vz + 0.14, 4.3, 5.05, M['black'] if not MIN else M['white'], soft=0.04)
    cyl(wx + 0.12, vz, 0.07, 4.85, 4.95, M['screen'], 24, rot=(0, 90, 0)) if False else None
    sph(P(wx + 0.12, vz, 4.88), 0.06 * F, M['screen'], scale=(0.6, 1, 1))
    torus(P(wx + 0.125, vz, 4.88), 0.075 * F, 0.012 * F, M['steel'], 24, 6, rot=(0, 90, 0))
    sph(P(wx + 0.12, vz, 4.5), 0.08 * F, M['steel'], scale=(0.4, 1, 1))
    torus(P(wx + 0.12, vz, 4.5), 0.09 * F, 0.012 * F, M['blue'], 24, 6, rot=(0, 90, 0))
    box(wx + 0.1, vz - 0.02, wx + 0.125, vz + 0.02, 4.7, 4.72, M['blue'], bev=0)
    # nameplate above the bell
    np_mat = M['brass'] if TRAD else (M['gold'] if LUX else M['oak'])
    if not LUX:
        box(wx, vz - 0.32, wx + 0.06, vz + 0.32, 5.5, 6.0, np_mat, bev=0.01)
        box(wx + 0.06, vz - 0.25, wx + 0.065, vz + 0.25, 5.62, 5.7, M['black'], bev=0)
        box(wx + 0.06, vz - 0.18, wx + 0.065, vz + 0.18, 5.78, 5.86, M['black'], bev=0)
    # CCTV dome camera on the ceiling, covering the door
    cx_, cz_ = 16.3, 14.25
    cyl(cx_, cz_, 0.32, H - 0.1, H, M['appl'], 32)
    sph(P(cx_, cz_, H - 0.1), 0.27 * F, M['cglass'], scale=(1, 1, 0.8))
    sph(P(cx_, cz_, H - 0.15), 0.16 * F, M['black'])
    sph(P(cx_ + 0.1, cz_ - 0.05, H - 0.25), 0.05 * F, M['screen'])
    # lobby lights
    for (x, z) in [(17.2, 11.85), (21.0, 11.85), (21.0, 6.5), (17.2, 6.5)]:
        downlight(x, z, 30 if (x, z) != (17.2, 11.85) else 45, 75, WARM)


# =========================================================== WORLD / RENDER
WORLD = {}


def world():
    w = bpy.data.worlds.new('W')
    scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = nt.nodes['Background']
    out = [n for n in nt.nodes if n.type == 'OUTPUT_WORLD'][0]
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    try:
        sky.sun_disc = False
        sky.sun_elevation = math.radians(32)
        sky.sun_rotation = math.radians(200)
        sky.altitude = 40
    except Exception as e:
        print('sky', e)
    bgs = nt.nodes.new('ShaderNodeBackground')
    bgs.inputs['Strength'].default_value = 0.35
    nt.links.new(sky.outputs[0], bgs.inputs[0])
    # what the camera sees through windows: the city HDRI
    path = os.path.join(bpy.utils.system_resource('DATAFILES', path='studiolights/world'), 'city.exr')
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(path)
    tcn = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(170))
    nt.links.new(tcn.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], env.inputs['Vector'])
    bgc = nt.nodes.new('ShaderNodeBackground')
    bgc.inputs['Strength'].default_value = 1.6
    nt.links.new(env.outputs[0], bgc.inputs[0])
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(bgs.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    WORLD['bgc'] = bgc; WORLD['env'] = env; WORLD['nt'] = nt
    # sun through the windows (windows face -x)
    ld = bpy.data.lights.new('sun', 'SUN')
    ld.energy = 4.0; ld.angle = math.radians(0.8); ld.color = (1.0, 0.93, 0.84)
    ob = link(bpy.data.objects.new('sun', ld), c='lights')
    d = Vector((1.0, 0.35, -0.62)).normalized()
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def setup_render():
    r = scene.render
    r.engine = 'CYCLES'
    c = scene.cycles
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = t
            prefs.refresh_devices()
            ok = False
            for d in prefs.devices:
                d.use = d.type == t
                ok = ok or d.use
            if ok:
                c.device = 'GPU'
                print('DEVICE', t)
                break
        except Exception as e:
            print('dev', t, e)
    c.samples = SAMPLES
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        c.denoising_use_gpu = True
    except Exception as e:
        print('den', e)
    c.max_bounces = 10; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 8
    c.transparent_max_bounces = 16
    c.caustics_reflective = False; c.caustics_refractive = False
    c.blur_glossy = 1.0
    c.sample_clamp_indirect = 8.0
    c.light_sampling_threshold = 0.01
    try:
        c.use_light_tree = True
    except Exception:
        pass
    vs = scene.view_settings
    try:
        vs.view_transform = 'AgX'
        vs.look = 'AgX - Medium High Contrast'
    except Exception as e:
        print('look', e)
    r.image_settings.file_format = 'JPEG'
    r.image_settings.quality = 90
    r.resolution_percentage = PCT


SHOTS_DEF = {
    'living':   dict(pos=(14.5, 19.6, 4.4), tgt=(1.0, 11.2, 4.4), lens=16, shift=-0.06, ev=0.9),
    'living3':  dict(pos=(14.4, 11.0, 4.4), tgt=(1.0, 18.0, 4.4), lens=16, shift=-0.06, ev=0.9),
    'living2':  dict(pos=(1.8, 13.1, 4.4), tgt=(14.5, 18.3, 4.4), lens=16, shift=-0.06, ev=0.9),
    'bed2':     dict(pos=(8.4, 8.6, 4.5), tgt=(1.0, 1.4, 4.5), lens=15, shift=-0.08, ev=1.0),
    'master':   dict(pos=(7.9, 21.2, 4.5), tgt=(1.0, 28.4, 4.5), lens=15, shift=-0.08, ev=1.0),
    'kitchen':  dict(pos=(15.55, 18.6, 4.8), tgt=(21.7, 21.4, 4.8), lens=14, shift=-0.1, ev=1.0),
    'entrance': dict(pos=(23.9, 12.6, 4.9), tgt=(15.6, 11.3, 4.9), lens=18, shift=-0.1, ev=0.6),
    'bath':     dict(pos=(11.35, 29.05, 5.0), tgt=(14.6, 24.3, 5.0), lens=12, shift=-0.16, ev=1.1),
    'overview': dict(pos=(-15.0, 38.0, 40.0), tgt=(9.0, 15.5, 0.0), lens=27, free=True, ev=0.3),
}
PANOS = {'living': (9.0, 14.6, 4.7), 'bed2': (4.8, 7.8, 4.7), 'master': (5.6, 22.0, 4.7), 'kitchen': (18.2, 20.2, 4.9)}


def camera(name):
    cd = bpy.data.cameras.new('cam')
    cam = link(bpy.data.objects.new('cam', cd), c='lights')
    scene.camera = cam
    cd.clip_start = 0.05; cd.clip_end = 200
    if name.startswith('pano_'):
        k = name[5:]
        cd.type = 'PANO'
        try:
            cd.panorama_type = 'EQUIRECTANGULAR'
        except Exception:
            cd.cycles.panorama_type = 'EQUIRECTANGULAR'
        cam.location = P(*PANOS[k])
        cam.rotation_euler = (math.radians(90), 0, math.radians(-90))
        scene.render.resolution_x, scene.render.resolution_y = 2560, 1280
        scene.view_settings.exposure = 1.0
        return
    s = dict(SHOTS_DEF[name])
    if TRAD and name == 'living2':    # keep the jhula chains out of the lens
        s['pos'] = (4.2, 12.3, 4.4)
    if TRAD and name == 'living3':    # step clear of the pooja unit
        s['pos'] = (14.4, 12.3, 4.4)
    cd.lens = s['lens']; cd.sensor_width = 36
    cam.location = P(*s['pos'])
    t = P(*s['tgt'])
    d = t - cam.location
    if s.get('free'):
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    else:
        yaw = math.atan2(d.y, d.x) - math.pi / 2
        cam.rotation_euler = (math.radians(90), 0, yaw)
        cd.shift_y = s.get('shift', 0)
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.view_settings.exposure = s.get('ev', 0.8)


def build():
    t0 = time.time()
    for c in ('main', 'walls', 'ceil', 'lights'):
        coll(c)
    shell(); doors(); living(); bedroom2(); master(); kitchen(); passage()
    toilet(6.2, 8.2, 3.15, 5.0, 6.6)
    toilet(26.8, 24.4, 27.6, 29.4, 23.45)
    entrance()
    world(); setup_render()
    print('BUILD', S, len(bpy.data.objects), 'objects', round(time.time() - t0, 1), 's')


build()
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
os.makedirs(OUT, exist_ok=True)
for shot in SHOTS:
    for o in list(bpy.data.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o)
    camera(shot)
    ov = shot == 'overview'
    COL['ceil'].hide_render = ov
    lk = [l for l in WORLD['nt'].links if l.to_socket == WORLD['bgc'].inputs[0]]
    if ov:
        for l in lk:
            WORLD['nt'].links.remove(l)
        WORLD['bgc'].inputs[0].default_value = (0.82, 0.82, 0.8, 1)
        WORLD['bgc'].inputs['Strength'].default_value = 1.0
    elif not lk:
        WORLD['nt'].links.new(WORLD['env'].outputs[0], WORLD['bgc'].inputs[0])
        WORLD['bgc'].inputs['Strength'].default_value = 1.6
    t0 = time.time()
    scene.render.filepath = os.path.join(OUT, f'{S}_{shot}.jpg')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', shot, round(time.time() - t0, 1), 's')
