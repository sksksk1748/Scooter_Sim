# -*- coding: utf-8 -*-
"""
勁戰四代拆裝學徒 — Blender 建模用的共用函式庫（由 build_cygnus4.py 匯入）

用法（在專案根目錄）：
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python blender/build_cygnus4.py -- [選項]

選項：
  --preview DIR   另外算幾張預覽圖到 DIR
  --paint NAME    預覽用車色（blue/yellow/white/red/grey/black）
  --no-export     不匯出 glTF

輸出：
  models/cygnus4.glb   遊戲讀取的模型
  models/cygnus4.js    同一份模型的 base64 版本（直接雙擊 index.html 時用）
  blender/cygnus4.blend  可以用 Blender 打開編修的檔案

座標：程式裡的數字都用遊戲座標（公尺；+x 車頭、+y 上、+z 騎士右手邊），
建立物件時才轉成 Blender 座標（+z 朝上）。匯出 glTF（+Y 朝上）後剛好回到遊戲座標。

結構：每個零件是一個以零件 ID 命名的空物件（例如 "seat"），掛在 "scooter" 底下，
零件本身維持在原點、不旋轉；網格直接用車體座標。會動的部分是名字以 a_ 開頭、
帶有自訂屬性 anim 的空物件，遊戲會依 anim 找到它們。
"""
import bpy
import bmesh
import math
import os
import sys
import base64
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
ROOTDIR = os.path.dirname(HERE)


def argval(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


PI = math.pi


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def deg(d):
    return d * PI / 180.0


def sp(v, p):
    return math.copysign(abs(v) ** p, v) if v != 0 else 0.0


def cr(arr, f):
    """Catmull-Rom 取樣（純量陣列，f 為小數索引）"""
    n = len(arr)
    i = max(0, min(n - 2, int(math.floor(f))))
    t = clamp(f - i, 0.0, 1.0)
    p0 = arr[max(0, i - 1)]
    p1 = arr[i]
    p2 = arr[i + 1]
    p3 = arr[min(n - 1, i + 2)]
    t2 = t * t
    t3 = t2 * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def V(x, y, z):
    return Vector((x, y, z))


# 遊戲座標 → Blender 座標
C3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def toB(v):
    return Vector((v[0], -v[2], v[1]))


def T(x, y=0.0, z=0.0):
    if isinstance(x, Vector):
        return Matrix.Translation(x)
    return Matrix.Translation((x, y, z))


def Rx(a):
    return Matrix.Rotation(a, 4, 'X')


def Ry(a):
    return Matrix.Rotation(a, 4, 'Y')


def Rz(a):
    return Matrix.Rotation(a, 4, 'Z')


def rot_xyz(rx, ry, rz):
    """three.js 的 Euler 'XYZ'：R = Rx · Ry · Rz"""
    return Rx(rx) @ Ry(ry) @ Rz(rz)


def rot_to(src, dst):
    """把方向 src 轉到 dst 的 4x4 旋轉"""
    q = Vector(src).normalized().rotation_difference(Vector(dst).normalized())
    return q.to_matrix().to_4x4()


# ---------------- 車體常數（與 js/model-base.js 一致） ----------------
FA = V(0.6525, 0.229, 0.0)
FR, FW = 0.229, 0.11
RA = V(-0.6525, 0.236, 0.0)
RR, RW = 0.236, 0.12
RAKE = deg(26)
CC = V(-0.25, 0.28, 0.0)
CYL = deg(8)
CL = V(-0.555, 0.265, 0.0)
CRANK_R = 0.0579 / 2
ROD = 0.095


def steer(s):
    return V(FA.x - math.sin(RAKE) * s, FA.y + math.cos(RAKE) * s, 0.0)


def eng(X, Y, Z=0.0):
    return V(CC.x + X * math.cos(CYL) - Y * math.sin(CYL), CC.y + X * math.sin(CYL) + Y * math.cos(CYL), Z)


ENG = T(CC) @ Rz(CYL)
STEER = T(FA) @ Rz(RAKE)
# xSquare：形狀 x → -Z、y → Y、擠出方向 → 引擎 X
XSQ = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))


def slider(theta):
    r, L = CRANK_R, ROD
    px, py = r * math.cos(theta), r * math.sin(theta)
    X = px + math.sqrt(L * L - py * py)
    return X, px, py


# =====================================================================
# 幾何產生器：全部回傳 (verts, faces, face_uvs)，座標為遊戲座標
# =====================================================================

def loft(rings, closed=True, cap0=False, cap1=False, loop=False):
    """把多個截面環蒙皮。closed：環本身封閉；loop：最後一環接回第一環"""
    R = len(rings)
    N = len(rings[0])
    verts = [Vector(p) for r in rings for p in r]
    faces, fuv = [], []
    rows = R if loop else R - 1
    cols = N if closed else N - 1
    for i in range(rows):
        i2 = (i + 1) % R
        for j in range(cols):
            j2 = (j + 1) % N
            a, b, c, d = i * N + j, i * N + j2, i2 * N + j, i2 * N + j2
            faces.append((a, b, d, c))
            u0, u1 = j / cols, (j + 1) / cols
            v0, v1 = i / rows, (i + 1) / rows
            fuv.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    capuv = lambda n: tuple((0.5 + 0.5 * math.cos(2 * PI * k / n), 0.5 + 0.5 * math.sin(2 * PI * k / n)) for k in range(n))
    if cap0 and closed:
        faces.append(tuple(reversed(range(0, N))))
        fuv.append(tuple(reversed(capuv(N))))
    if cap1 and closed:
        faces.append(tuple(range((R - 1) * N, R * N)))
        fuv.append(capuv(N))
    return verts, faces, fuv


def sring(cx, cy, cz, a, b, n, e, plane='zy', phase=0.0):
    out = []
    p = 2.0 / (e or 2.0)
    for j in range(n):
        t = (j / n) * PI * 2 + phase
        u, v = a * sp(math.cos(t), p), b * sp(math.sin(t), p)
        if plane == 'xy':
            out.append(V(cx + u, cy + v, cz))
        elif plane == 'xz':
            out.append(V(cx + u, cy, cz + v))
        else:
            out.append(V(cx, cy + v, cz + u))
    return out


def axis_frame(d):
    d = Vector(d).normalized()
    up = V(0, 1, 0) if abs(d.y) < 0.95 else V(1, 0, 0)
    u = up.cross(d).normalized()
    w = d.cross(u).normalized()
    return u, w


def cyl(p1, p2, r1, r2=None, seg=24, cap=True):
    """圓柱：p1 處半徑 r1、p2 處半徑 r2"""
    r2 = r1 if r2 is None else r2
    p1, p2 = Vector(p1), Vector(p2)
    u, w = axis_frame(p2 - p1)
    ring = lambda c, r: [c + (u * math.cos(2 * PI * k / seg) + w * math.sin(2 * PI * k / seg)) * r for k in range(seg)]
    return loft([ring(p1, r1), ring(p2, r2)], closed=True, cap0=cap, cap1=cap)


def cylc(c, axis, h, rb, rt=None, seg=24, cap=True):
    """以中心、軸向、長度定義的圓柱（rb 底、rt 頂，同 three.js CylinderGeometry）"""
    a = Vector(axis).normalized()
    c = Vector(c)
    return cyl(c - a * (h / 2), c + a * (h / 2), rb, rb if rt is None else rt, seg, cap)


def hexnut(c, axis, across, h):
    return cylc(c, axis, h, across / math.sqrt(3), seg=6)


def box(c, size, M=None):
    w, h, d = size[0] / 2, size[1] / 2, size[2] / 2
    vs = [V(x, y, z) for x in (-w, w) for y in (-h, h) for z in (-d, d)]
    # 索引：x*4 + y*2 + z
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    M = (M or Matrix.Identity(4))
    verts = [M @ (T(c) @ v) for v in vs]
    fuv = [((0, 0), (1, 0), (1, 1), (0, 1))] * 6
    return verts, faces, fuv


def rbox(c, size, r, M=None, segs=2):
    """圓角方塊（同 three.js RoundedBoxGeometry 的做法）"""
    hw, hh, hd = size[0] / 2, size[1] / 2, size[2] / 2
    r = max(1e-5, min(r, hw - 1e-5, hh - 1e-5, hd - 1e-5))

    def coords(h):
        a = [-h + r * (1 - math.cos(PI / 2 * i / segs)) for i in range(segs + 1)]
        return a + [-x for x in reversed(a)]
    xs, ys, zs = coords(hw), coords(hh), coords(hd)
    verts, faces, fuv = [], [], []
    M = (M or Matrix.Identity(4))
    TM = M @ T(c)

    def mapped(p):
        q = V(clamp(p.x, -hw + r, hw - r), clamp(p.y, -hh + r, hh - r), clamp(p.z, -hd + r, hd - r))
        n = p - q
        if n.length > 1e-9:
            q = q + n.normalized() * r
        return TM @ q

    def face(axis, sign):
        if axis == 0:
            A, Bv = ys, zs
            mk = lambda a, b: V(sign * hw, a, b)
        elif axis == 1:
            A, Bv = zs, xs
            mk = lambda a, b: V(b, sign * hh, a)
        else:
            A, Bv = xs, ys
            mk = lambda a, b: V(a, b, sign * hd)
        o = len(verts)
        na, nb = len(A), len(Bv)
        for a in A:
            for b in Bv:
                verts.append(mapped(mk(a, b)))
        for i in range(na - 1):
            for j in range(nb - 1):
                q = (o + i * nb + j, o + (i + 1) * nb + j, o + (i + 1) * nb + j + 1, o + i * nb + j + 1)
                faces.append(q if sign > 0 else tuple(reversed(q)))
                fuv.append(((0, 0), (1, 0), (1, 1), (0, 1)))
    for ax in range(3):
        face(ax, 1)
        face(ax, -1)
    return verts, faces, fuv


def sphere(c, r, seg=20, rings=12):
    c = Vector(c)
    rs = []
    for i in range(1, rings):
        ph = PI * i / rings
        y = math.cos(ph) * r
        rr = math.sin(ph) * r
        rs.append([c + V(rr * math.cos(2 * PI * k / seg), y, rr * math.sin(2 * PI * k / seg)) for k in range(seg)])
    verts, faces, fuv = loft(rs, closed=True)
    top, bot = len(verts), len(verts) + 1
    verts += [c + V(0, r, 0), c + V(0, -r, 0)]
    N = seg
    last = (len(rs) - 1) * N
    for k in range(N):
        k2 = (k + 1) % N
        faces.append((top, k2, k))
        fuv.append(((0.5, 1), (0, 1), (1, 1)))
        faces.append((bot, last + k, last + k2))
        fuv.append(((0.5, 0), (0, 0), (1, 0)))
    return verts, faces, fuv


def torus(c, R, r, normal, seg=32, tseg=8, arc=2 * PI, phase=0.0):
    c = Vector(c)
    n = Vector(normal).normalized()
    u, w = axis_frame(n)
    rings = []
    cnt = seg if arc >= 2 * PI - 1e-6 else seg + 1
    for i in range(cnt):
        a = phase + arc * i / seg
        d = u * math.cos(a) + w * math.sin(a)
        center = c + d * R
        rings.append([center + (d * math.cos(2 * PI * k / tseg) + n * math.sin(2 * PI * k / tseg)) * r for k in range(tseg)])
    return loft(rings, closed=True, loop=(arc >= 2 * PI - 1e-6))


def lathe(profile, origin, axis, seg=48, closed_profile=False):
    """profile: [(半徑, 沿軸距離)]，繞 origin+axis 旋轉"""
    o = Vector(origin)
    ax = Vector(axis).normalized()
    u, w = axis_frame(ax)
    rings = []
    for i in range(seg):
        a = 2 * PI * i / seg
        d = u * math.cos(a) + w * math.sin(a)
        rings.append([o + d * max(1e-5, pr) + ax * pa for (pr, pa) in profile])
    v, f, uv = loft(rings, closed=closed_profile, loop=True)
    # 同 three.js LatheGeometry：u 沿圓周、v 沿輪廓（輪胎胎紋貼圖靠這個）
    uv = [tuple((b, a) for (a, b) in q) for q in uv]
    return v, f, uv


def latheZ(profile, c, seg=48, closed_profile=False):
    return lathe(profile, c, V(0, 0, 1), seg, closed_profile)


def extrude(poly, z0, z1, M=None):
    """2D 多邊形（逆時針）沿區域 z 擠出，M 轉到遊戲座標"""
    M = (M or Matrix.Identity(4))
    n = len(poly)
    verts = [M @ V(a, b, z0) for (a, b) in poly] + [M @ V(a, b, z1) for (a, b) in poly]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    fuv = [tuple((0.5, 0.5) for _ in range(n))] * 2
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
        fuv.append(((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)))
    return verts, faces, fuv


def ring_extrude(outer, inner, z0, z1, M=None):
    """外框與內框（點數相同）之間的環形擠出"""
    M = (M or Matrix.Identity(4))
    n = len(outer)
    v = []
    for (z, poly) in ((z0, outer), (z1, outer), (z0, inner), (z1, inner)):
        v += [M @ V(a, b, z) for (a, b) in poly]
    O0, O1, I0, I1 = 0, n, 2 * n, 3 * n
    faces, fuv = [], []
    q = ((0, 0), (1, 0), (1, 1), (0, 1))
    for i in range(n):
        j = (i + 1) % n
        faces += [(O0 + i, O0 + j, O1 + j, O1 + i), (I0 + j, I0 + i, I1 + i, I1 + j),
                  (O0 + j, O0 + i, I0 + i, I0 + j), (O1 + i, O1 + j, I1 + j, I1 + i)]
        fuv += [q] * 4
    return v, faces, fuv


def rrect(w, h, r, n=5):
    """圓角矩形（逆時針）"""
    hw, hh = w / 2, h / 2
    pts = []
    for (cx, cy, a0) in ((hw - r, -hh + r, -PI / 2), (hw - r, hh - r, 0), (-hw + r, hh - r, PI / 2), (-hw + r, -hh + r, PI)):
        for k in range(n + 1):
            a = a0 + (PI / 2) * k / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle_pts(cx, cy, r, n=32, a0=0.0, a1=2 * PI, endpoint=False):
    cnt = n + 1 if endpoint else n
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(cnt)]


def capsule_pts(x1, y1, r1, x2, y2, r2, na=28, nb=24, nl=8):
    """兩圓的外公切線外框（逆時針），點數固定，內外框可一一對應"""
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    phi = math.acos(clamp((r1 - r2) / d, -1, 1))
    pts = []
    a0, a1 = th + phi, th - phi + 2 * PI
    for k in range(na):
        a = a0 + (a1 - a0) * k / na
        pts.append((x1 + r1 * math.cos(a), y1 + r1 * math.sin(a)))
    P = (x1 + r1 * math.cos(th - phi), y1 + r1 * math.sin(th - phi))
    Q = (x2 + r2 * math.cos(th - phi), y2 + r2 * math.sin(th - phi))
    for k in range(nl):
        t = k / nl
        pts.append((lerp(P[0], Q[0], t), lerp(P[1], Q[1], t)))
    b0, b1 = th - phi, th + phi
    for k in range(nb):
        a = b0 + (b1 - b0) * k / nb
        pts.append((x2 + r2 * math.cos(a), y2 + r2 * math.sin(a)))
    P2 = (x2 + r2 * math.cos(th + phi), y2 + r2 * math.sin(th + phi))
    Q2 = (x1 + r1 * math.cos(th + phi), y1 + r1 * math.sin(th + phi))
    for k in range(nl):
        t = k / nl
        pts.append((lerp(P2[0], Q2[0], t), lerp(P2[1], Q2[1], t)))
    return pts


def resample_closed(pts, n):
    """沿封閉折線等距取 n 點"""
    seg = []
    total = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        seg.append((a, b, L))
        total += L
    out = []
    for k in range(n):
        tgt = total * k / n
        acc = 0.0
        for (a, b, L) in seg:
            if acc + L >= tgt:
                t = (tgt - acc) / L if L > 0 else 0
                out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
                break
            acc += L
    return out


def gear_pts(r_root, r_tip, teeth):
    n = teeth * 4
    pts = []
    for i in range(n):
        a = 2 * PI * i / n
        k = i % 4
        r = r_tip if k in (1, 2) else r_root
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def cr_curve(points, samples):
    """均勻 Catmull-Rom 曲線（同 three.js 'catmullrom'，tension 0.5）"""
    P = [Vector(p) for p in points]
    n = len(P)
    out = []
    for s in range(samples + 1):
        t = s / samples * (n - 1)
        i = min(n - 2, int(math.floor(t)))
        u = t - i
        p0 = P[max(0, i - 1)] if i > 0 else P[0] * 2 - P[1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < n else P[n - 1] * 2 - P[n - 2]
        u2, u3 = u * u, u * u * u
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    return out


def tube(points, r, samples=None, radial=10, cap=True):
    pts = cr_curve(points, samples or max(8, len(points) * 10))
    rings = []
    # 平行傳輸框架，避免扭轉
    t0 = (pts[1] - pts[0]).normalized()
    u, w = axis_frame(t0)
    prev_t = t0
    for i, p in enumerate(pts):
        if i == 0:
            t = t0
        elif i == len(pts) - 1:
            t = (pts[i] - pts[i - 1]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if i > 0:
            q = prev_t.rotation_difference(t)
            u = (q @ u).normalized()
            w = t.cross(u).normalized()
            u = w.cross(t).normalized()
        prev_t = t
        rings.append([p + (u * math.cos(2 * PI * k / radial) + w * math.sin(2 * PI * k / radial)) * r for k in range(radial)])
    return loft(rings, closed=True, cap0=cap, cap1=cap)


def helix_pts(radius, length, turns, per_turn=16):
    n = max(16, int(round(turns * per_turn)))
    return [V(radius * math.cos(i / n * turns * 2 * PI), i / n * length, radius * math.sin(i / n * turns * 2 * PI)) for i in range(n + 1)]


def helix(radius, length, turns, wire, M=None, per_turn=16):
    pts = helix_pts(radius, length, turns, per_turn)
    if M is not None:
        pts = [M @ p for p in pts]
    v, f, uv = tube(pts, wire, samples=len(pts), radial=6)
    return v, f, uv


def xf(g, M):
    v, f, uv = g
    return [M @ p for p in v], f, uv


# =====================================================================
# Blender 物件
# =====================================================================
COL = None
MAT = {}


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_mat(name, hexc, metal=0.0, rough=0.5, alpha=1.0, coat=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    rgb = [srgb_to_lin(((hexc >> s) & 255) / 255.0) for s in (16, 8, 0)]
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    if coat and 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    if emit is not None:
        e = [srgb_to_lin(((emit >> s) & 255) / 255.0) for s in (16, 8, 0)]
        bsdf.inputs['Emission Color'].default_value = (*e, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 0.0
    m.diffuse_color = (*rgb, alpha)
    MAT[name] = m
    return m


PAINTS = {
    'blue': (0x1b4db8, 0.45, 0.30, 1.0), 'yellow': (0xeeb400, 0.25, 0.30, 1.0), 'white': (0xe4e7ea, 0.12, 0.26, 1.0),
    'red': (0xb3121f, 0.40, 0.30, 1.0), 'grey': (0x6b7076, 0.35, 0.55, 0.15), 'black': (0x2a2c2f, 0.20, 0.62, 0.0),
}


def build_materials(paint='blue'):
    pc, pm, prr, pcoat = PAINTS.get(paint, PAINTS['blue'])
    make_mat('paint', pc, pm, prr, coat=pcoat)
    for name, hexc, metal, rough in (
        ('plastic', 0x18191b, 0.0, 0.66), ('plasticSolid', 0x18191b, 0.0, 0.66), ('gloss', 0x0d0e0f, 0.1, 0.22),
        ('grey', 0x45494e, 0.05, 0.6), ('lightGrey', 0xb9bdc2, 0.0, 0.5), ('rubber', 0x121212, 0.0, 0.92),
        ('tire', 0x161616, 0.0, 0.88), ('tireTread', 0x161616, 0.0, 0.86), ('chrome', 0xe8eaec, 1.0, 0.08), ('alu', 0xc9cdd1, 1.0, 0.3),
        ('cast', 0x9da2a8, 0.8, 0.55), ('castDark', 0x5c6167, 0.75, 0.5), ('case', 0x7c8187, 0.75, 0.5),
        ('steel', 0x8c9197, 1.0, 0.35), ('darkSteel', 0x3b3f44, 0.9, 0.4), ('frame', 0x1e2023, 0.55, 0.45),
        ('blackMetal', 0x1b1c1e, 0.6, 0.42), ('fins', 0x55595f, 0.7, 0.55), ('copper', 0xb8733a, 1.0, 0.35),
        ('brass', 0xc9a23c, 1.0, 0.3), ('zinc', 0xd4c784, 1.0, 0.35), ('seat', 0x141415, 0.0, 0.78),
        ('ceramic', 0xf1efe8, 0.0, 0.3), ('hose', 0x131313, 0.0, 0.6), ('wire', 0x101010, 0.0, 0.7),
        ('wireRed', 0xa3161a, 0.0, 0.55), ('redCap', 0xc0282a, 0.0, 0.45), ('fanPlastic', 0xd8d9d4, 0.0, 0.55),
        ('roller', 0xe9e4d8, 0.0, 0.45), ('yellowCap', 0xe0a800, 0.0, 0.45), ('pad', 0x5a4a3c, 0.1, 0.9),
        ('mirror', 0xdfe6ee, 1.0, 0.02), ('reflector', 0xbfc7cf, 0.85, 0.16), ('plate', 0xf2f2ee, 0.1, 0.5),
        ('grilleMat', 0x0f1011, 0.0, 0.7), ('lightGuide', 0x9fb4c8, 0.0, 0.3),
    ):
        make_mat(name, hexc, metal, rough)
    make_mat('lensClear', 0xeaf4ff, 0.0, 0.04, alpha=0.22)
    make_mat('lensRed', 0x9e0f17, 0.0, 0.08, alpha=0.66)
    make_mat('lensAmber', 0xd97a10, 0.0, 0.15, alpha=0.85)
    make_mat('bulb', 0xfff6d8, 0.0, 0.2, emit=0xfff0cc)
    make_mat('tailGuide', 0x5a0a0e, 0.0, 0.3, emit=0xff2020)


class Geo:
    """把多個幾何累積成一個網格物件（每個面帶材質索引）"""

    def __init__(self):
        self.v, self.f, self.fuv, self.fm = [], [], [], []

    def add(self, g, mi=0, M=None):
        verts, faces, fuv = g
        o = len(self.v)
        for p in verts:
            self.v.append((M @ Vector(p)) if M is not None else Vector(p))
        for k, fc in enumerate(faces):
            self.f.append(tuple(i + o for i in fc))
            self.fuv.append(fuv[k] if fuv is not None else None)
            self.fm.append(mi)
        return self

    def empty(self):
        return not self.f


def apply_mods(o, mods):
    for m in mods:
        kind = m[0]
        if kind == 'sub':
            md = o.modifiers.new('Subdivision', 'SUBSURF')
            md.levels = m[1]
            md.render_levels = m[1]
        elif kind == 'solid':
            md = o.modifiers.new('Solidify', 'SOLIDIFY')
            md.thickness = m[1]
            md.offset = m[2] if len(m) > 2 else 0.0
            md.use_even_offset = True
            md.use_rim = True
        elif kind == 'bevel':
            md = o.modifiers.new('Bevel', 'BEVEL')
            md.width = m[1]
            md.segments = m[2] if len(m) > 2 else 2
            md.limit_method = 'ANGLE'
            md.angle_limit = deg(m[3] if len(m) > 3 else 35)
            try:
                md.harden_normals = True
            except Exception:
                pass
        elif kind == 'wn':
            md = o.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL')
            md.keep_sharp = True


def shade(me, sharp_deg=40.0, smooth=True, recalc=False, merge=True):
    bm = bmesh.new()
    bm.from_mesh(me)
    if merge:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    th = deg(sharp_deg)
    for f in bm.faces:
        f.smooth = smooth
    for e in bm.edges:
        if len(e.link_faces) == 2:
            try:
                e.smooth = e.calc_face_angle(0.0) <= th
            except Exception:
                pass
    bm.to_mesh(me)
    bm.free()


def mkobj(name, geo, mats, parent, mods=(), sharp=40.0, smooth=True, recalc=True, props=None):
    if isinstance(geo, tuple):
        geo = Geo().add(geo)
    if geo.empty():
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata([toB(p) for p in geo.v], [], geo.f)
    if any(u is not None for u in geo.fuv):
        uvl = me.uv_layers.new(name='UVMap')
        for pi, poly in enumerate(me.polygons):
            uvs = geo.fuv[pi]
            for k, li in enumerate(poly.loop_indices):
                if uvs and k < len(uvs):
                    uvl.data[li].uv = uvs[k]
    for m in mats:
        me.materials.append(MAT[m])
    for pi, poly in enumerate(me.polygons):
        poly.material_index = geo.fm[pi]
    me.validate()
    shade(me, sharp, smooth, recalc)
    o = bpy.data.objects.new(name, me)
    COL.objects.link(o)
    o.parent = parent
    # 有厚度的車殼自動加 0.9mm 導角：邊緣才會有一道細亮線，不會像紙板
    if any(m[0] == 'solid' for m in mods) and not any(m[0] == 'bevel' for m in mods):
        th = next(m[1] for m in mods if m[0] == 'solid')
        mods = list(mods) + [('bevel', min(0.0009, th * 0.32), 2, 50)]
    apply_mods(o, mods)
    for k, v in (props or {}).items():
        o[k] = v
    # 沒有厚度的開放曲面（貼片、燈殼、鏡面）：標記給遊戲改用雙面材質
    if not any(m[0] == 'solid' for m in mods):
        bm = bmesh.new()
        bm.from_mesh(me)
        if any(e.is_boundary for e in bm.edges):
            o['ds'] = 1
        bm.free()
    return o


def empty(name, parent=None, loc=(0, 0, 0), rotz=0.0, R=None, props=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.03
    COL.objects.link(o)
    o.parent = parent
    o.location = toB(Vector(loc))
    if R is not None:
        Rb = C3 @ R.to_3x3() @ C3.transposed()
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Rb.to_quaternion()
    elif rotz:
        o.rotation_euler = (0.0, -rotz, 0.0)
    for k, v in (props or {}).items():
        o[k] = v
    return o


def bake(o):
    """套用修改器（布林運算後用）"""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    oe = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=dg)
    old = o.data
    o.modifiers.clear()
    o.data = me
    bpy.data.meshes.remove(old)


def cut(o, cutters_geo, sharp=40.0):
    """用 cutters_geo（Geo 或 tuple）對 o 做布林差集，然後烘焙"""
    c = mkobj(o.name + '_cutter', cutters_geo, ['steel'], None, recalc=True, smooth=False)
    md = o.modifiers.new('Cut', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = c
    try:
        md.solver = 'EXACT'
    except Exception:
        pass
    bake(o)
    bpy.data.objects.remove(c, do_unlink=True)
    shade(o.data, sharp, True, False, merge=False)
    return o


ROOT = None
PARTS = {}


def part(pid):
    o = empty(pid, ROOT)
    PARTS[pid] = o
    return o


def anim_empty(pid, name, parent, loc=(0, 0, 0), rotz=0.0, R=None, **props):
    props['anim'] = name
    return empty('a_%s_%s' % (pid, name), parent, loc, rotz, R, props)


def sub_side(pid, parent, s):
    return empty('%s_%s' % (pid, 'L' if s < 0 else 'R'), parent, props={'side': s})


NAMES = {}


def nm(pid, tag=''):
    k = (pid, tag)
    NAMES[k] = NAMES.get(k, 0) + 1
    return 'm_%s_%s%d' % (pid, tag, NAMES[k])


# =====================================================================
# 擺放與 2D 形狀擠出（支援挖孔，透過 Blender 曲線填面）
# =====================================================================
Y_AX, Z_AX, X_AX = V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)


def M_at(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    """three.js 的 position + rotation（Euler XYZ）"""
    return T(x, y, z) @ rot_xyz(rx, ry, rz)


def M_place(p1, p2, start=False):
    """區域 +Y 指向 p1→p2；start=False 時原點在中點（同 G.place），True 時在 p1"""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    o = p1 if start else (p1 + p2) / 2
    return T(o) @ rot_to(Y_AX, d), d.length


def S(sx, sy, sz):
    return Matrix.Diagonal((sx, sy, sz, 1.0))


def ycyl(rt, rb, h, seg=24, cap=True):
    """同 three.js CylinderGeometry(rt, rb, h)：沿 Y、置中、頂端半徑 rt"""
    return cylc(V(0, 0, 0), Y_AX, h, rb, rt, seg, cap)


def zcyl(r, h, seg=20):
    return cylc(V(0, 0, 0), Z_AX, h, r, seg=seg)


def xcyl(r, h, seg=20):
    return cylc(V(0, 0, 0), X_AX, h, r, seg=seg)


def yhex(across, h):
    return hexnut(V(0, 0, 0), Y_AX, across, h)


def zhex(across, h):
    return hexnut(V(0, 0, 0), Z_AX, across, h)


def xhex(across, h):
    return hexnut(V(0, 0, 0), X_AX, across, h)


def tube_wall(r_out, r_in, z0, z1, seg=48):
    """有厚度的圓筒（取代 three.js 的開口圓柱），軸為 Z"""
    return lathe([(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)], V(0, 0, 0), Z_AX, seg, closed_profile=True)


def shape_geo(polys, depth, bevel=0.0, M=None, uv_scale=8.0):
    """polys：外框與孔的 2D 點列（巢狀即為孔）；沿區域 z 擠出到 [0, depth]，再套 M"""
    import bpy as _bpy
    cu = _bpy.data.curves.new('tmp_shape', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = max(1e-5, depth / 2 - bevel)
    cu.bevel_depth = bevel
    cu.bevel_resolution = 2 if bevel > 0 else 0
    for poly in polys:
        spn = cu.splines.new('POLY')
        spn.points.add(len(poly) - 1)
        for i, (x, y) in enumerate(poly):
            spn.points[i].co = (x, y, 0.0, 1.0)
        spn.use_cyclic_u = True
    ob = _bpy.data.objects.new('tmp_shape', cu)
    _bpy.context.scene.collection.objects.link(ob)
    dg = _bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = _bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    M = M or Matrix.Identity(4)
    verts = [M @ V(v.co.x, v.co.y, v.co.z + depth / 2) for v in me.vertices]
    faces, fuv = [], []
    for p in me.polygons:
        faces.append(tuple(p.vertices))
        fuv.append(tuple((me.vertices[i].co.x * uv_scale, me.vertices[i].co.y * uv_scale) for i in p.vertices))
    _bpy.data.objects.remove(ob, do_unlink=True)
    _bpy.data.curves.remove(cu)
    _bpy.data.meshes.remove(me)
    return verts, faces, fuv


def arc_pts(cx, cy, r, a0, a1, n=None, clockwise=False):
    """同 Shape.absarc 的取點（含頭尾）"""
    if clockwise:
        while a1 > a0:
            a1 -= 2 * PI
    else:
        while a1 < a0:
            a1 += 2 * PI
    n = n or max(4, int(abs(a1 - a0) / (2 * PI) * 48))
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def rsquare(w, h, r, n=4):
    return rrect(w, h, r, n)


def ring_holes(r_out, r_in, holes=(), seg=64):
    polys = [circle_pts(0, 0, r_out, seg)]
    if r_in:
        polys.append(circle_pts(0, 0, r_in, max(16, seg // 2)))
    for hh in holes:
        for k in range(hh['count']):
            a = 2 * PI * k / hh['count'] + hh.get('phase', 0.0)
            polys.append(circle_pts(hh['r'] * math.cos(a), hh['r'] * math.sin(a), hh['size'], 12))
    return polys


def gear_poly(r_root, r_tip, teeth, hole=0.0):
    polys = [gear_pts(r_root, r_tip, teeth)]
    if hole:
        polys.append(circle_pts(0, 0, hole, 16))
    return polys


def annulus_planar(r_in, r_out, seg=48, rings=3, M=None):
    """平面環（法線 +z），UV 為平面投影（同 three.js RingGeometry），給格柵 alphaMap 用"""
    M = M or Matrix.Identity(4)
    verts, faces, fuv = [], [], []
    for i in range(rings + 1):
        r = lerp(r_in, r_out, i / rings)
        for k in range(seg):
            a = 2 * PI * k / seg
            verts.append(V(r * math.cos(a), r * math.sin(a), 0))
    uv = lambda p: (p.x / (2 * r_out) + 0.5, p.y / (2 * r_out) + 0.5)
    for i in range(rings):
        for k in range(seg):
            k2 = (k + 1) % seg
            q = (i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k)
            faces.append(q)
            fuv.append(tuple(uv(verts[j]) for j in q))
    return [M @ p for p in verts], faces, fuv


# =====================================================================
# 控制點曲面：把照片量到的特徵線排成格子，Catmull-Rom 內插成光滑曲面
# =====================================================================

class Srf:
    """rows[b][a] = (x, y, z)。a 沿橫向、b 沿縱向，參數單位就是控制點編號。
    inside：曲面內側的一個點（或回傳點的函式），用來決定法線朝外。"""
    DENSITY = 0.64       # 取樣密度倍率（影響面數）

    def __init__(self, rows, inside=(0.0, 0.5, 0.0)):
        self.g = [[V(*p) for p in r] for r in rows]
        self.nb, self.na = len(rows) - 1, len(rows[0]) - 1
        self.inside = inside
        self.cols = [[[r[a][k] for r in self.g] for k in range(3)] for a in range(self.na + 1)]

    def pt(self, a, b, s=1.0):
        a, b = clamp(a, 0, self.na), clamp(b, 0, self.nb)
        q = [[cr(c[k], b) for c in self.cols] for k in range(3)]
        return V(cr(q[0], a), cr(q[1], a), cr(q[2], a) * s)

    def n(self, a, b, s=1.0):
        e = 0.02
        a, b = clamp(a, 0, self.na), clamp(b, 0, self.nb)
        da = self.pt(a + e, b) - self.pt(a - e, b)
        db = self.pt(a, b + e) - self.pt(a, b - e)
        n = da.cross(db)
        if n.length < 1e-12:
            return V(0, 1, 0)
        n.normalize()
        p = self.pt(a, b)
        ref = self.inside(p) if callable(self.inside) else V(*self.inside)
        if n.dot(p - ref) < 0:
            n = -n
        return V(n.x, n.y, n.z * s)

    def grid(self, na, nb, a0=0.0, a1=None, b0=0.0, b1=None, off=0.0, s=1.0):
        """取樣成點陣。b0、b1、off 可以是 a 的函式；off 沿法線往外（公尺）"""
        a1 = self.na if a1 is None else a1
        b1 = self.nb if b1 is None else b1
        call = lambda f, a: f(a) if callable(f) else f
        na, nb = [max(8, int(round(k * Srf.DENSITY))) if k > 8 else k for k in (na, nb)]
        rows = []
        for j in range(nb + 1):
            row = []
            for i in range(na + 1):
                a = lerp(a0, a1, i / na)
                b = lerp(call(b0, a), call(b1, a), j / nb)
                p = self.pt(a, b, s)
                o = off(a, b) if callable(off) else off
                if o:
                    p = p + self.n(a, b, s) * o
                row.append(p)
            rows.append(row)
        return rows

    def skin(self, na, nb, **kw):
        return loft(self.grid(na, nb, **kw), closed=False)

    def slot(self, na, a0, a1, b0, b1, depth, s=1.0, wall=0.12):
        """沿 b0(a)..b1(a) 凹下去 depth 的槽（含側壁），邊緣剛好接上 skin(b1=b0) 與 skin(b0=b1)"""
        call = lambda f, a: f(a) if callable(f) else f
        rows = []
        for t, o in ((0.0, 0.0), (wall * 0.35, -depth), (0.5, -depth), (1 - wall * 0.35, -depth), (1.0, 0.0)):
            rows.append(self.grid(na, 1, a0=a0, a1=a1, b0=lambda a: lerp(call(b0, a), call(b1, a), t), b1=b1, off=o, s=s)[0])
        return loft(rows, closed=False)


def strip(edge_a, edge_b, n=1):
    """兩條等長點列之間的帶狀面"""
    return loft([[p.lerp(q, k / n) for p, q in zip(edge_a, edge_b)] for k in range(n + 1)], closed=False)


def disc_at(p, n, r, h, seg=24, dome=0.0):
    """貼在表面上的圓片；dome 為中央隆起"""
    return lathe([(0.0001, h + dome), (r * 0.6, h + dome * 0.64), (r * 0.94, h + dome * 0.1), (r, h * 0.5), (r, -0.002)], p, n, seg)


def text_mesh(body, size, depth):
    """文字 → 立體網格（XY 平面、置中，z 從 0 到 depth）。用 Blender 內建字型"""
    cu = bpy.data.curves.new('tmp_text', 'FONT')
    cu.body, cu.size, cu.align_x, cu.resolution_u = body, size, 'CENTER', 2
    cu.extrude = depth / 2
    ob = bpy.data.objects.new('tmp_text', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    g = ([V(v.co.x, v.co.y, v.co.z + depth / 2) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], None)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    return g


def text_ring(body, size, r, z, depth, side=1, a0=PI / 2):
    """沿圓周排的浮雕字（胎壁用）。side=1 從 +z 側看是正的"""
    verts, faces, _ = text_mesh(body, size, depth)
    out = []
    for p in verts:
        a = a0 - side * p.x / r
        out.append(V((r + p.y) * math.cos(a), (r + p.y) * math.sin(a), side * (z + p.z)))
    return out, faces, None
