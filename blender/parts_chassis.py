# -*- coding: utf-8 -*-
"""車架與底盤：車架、前叉、把手、煞車拉桿、輪子、碟盤、卡鉗、避震、後搖臂、腳架、引擎吊架。"""
from cylib import *


def build_frame():
    P = part('frame')
    g = Geo()   # 0 frame, 1 alu
    down = [V(0.49, 0.61, 0), V(0.482, 0.52, 0), V(0.462, 0.43, 0), V(0.436, 0.345, 0), V(0.405, 0.272, 0), V(0.365, 0.222, 0), V(0.32, 0.198, 0)]
    g.add(tube(down, 0.021, samples=60, radial=16))
    for s in (-1, 1):
        pts = [V(0.32, 0.198, 0), V(0.29, 0.182, 0.08 * s), V(0.2, 0.172, 0.118 * s), V(0.08, 0.172, 0.12 * s), V(-0.02, 0.205, 0.124 * s),
               V(-0.09, 0.325, 0.126 * s), V(-0.2, 0.44, 0.126 * s), V(-0.38, 0.568, 0.13 * s), V(-0.54, 0.650, 0.128 * s), V(-0.66, 0.700, 0.112 * s),
               V(-0.750, 0.732, 0.080 * s), V(-0.785, 0.742, 0.040 * s), V(-0.792, 0.744, 0)]
        g.add(tube(pts, 0.0155, samples=140, radial=12))
        g.add(rbox(V(-0.648, 0.660, s * 0.102), (0.044, 0.090, 0.006), 0.002))
        g.add(zcyl(0.0075, 0.046, 16), M=T(-0.648, 0.628, s * 0.122))
    g.add(cyl(steer(0.35), steer(0.56), 0.028, seg=28))
    g.add(cyl(steer(0.345), steer(0.355), 0.031, seg=28))
    g.add(cyl(steer(0.555), steer(0.565), 0.031, seg=28))
    g.add(shape_geo([[(0, 0), (0.07, 0.05), (0.07, -0.06), (0.01, -0.1)]], 0.006, 0.0015, M=M_at(0.455, 0.63, -0.003, rz=-0.4)))
    g.add(cyl(V(0.25, 0.176, -0.12), V(0.25, 0.176, 0.12), 0.012, seg=14))
    g.add(cyl(V(-0.03, 0.212, -0.125), V(-0.03, 0.212, 0.125), 0.014, seg=14))
    g.add(cyl(V(-0.45, 0.57, -0.13), V(-0.45, 0.57, 0.13), 0.011, seg=14))
    for s in (-1, 1):
        g.add(rbox(V(-0.04, 0.198, s * 0.058), (0.035, 0.04, 0.006), 0.002))
    g.add(rbox(V(0.0, 0.195, -0.128), (0.05, 0.04, 0.008), 0.002))
    g.add(rbox(V(-0.668, 0.660, 0), (0.09, 0.006, 0.20), 0.002))
    g.add(box(V(0, 0, 0), (0.05, 0.02, 0.002), M=M_at(0.46, 0.5, 0.022, rz=-1.3)), 1)
    mkobj(nm('frame'), g, ['frame', 'alu'], P, sharp=50)


def build_front_fork():
    P = part('front_fork')
    g = Geo()   # 0 gloss, 1 rubber, 2 chrome, 3 blackMetal, 4 steel, 5 cast
    OX = 0.030                                        # 前叉中心線在輪軸前方 3 公分（量自側面照）
    for s in (-1, 1):
        z = s * 0.099
        # 外管：上圓下方、往下漸收，亮黑
        rings = []
        for y, a, b, e, dx in ((-.066, .0125, .0130, 3.0, .002), (-.062, .0165, .0160, 3.2, .002), (-.045, .0190, .0175, 3.4, .001), (.000, .0205, .0180, 3.4, 0),
                               (.050, .0205, .0180, 3.0, 0), (.110, .0205, .0190, 2.5, 0), (.165, .0215, .0205, 2.2, 0), (.182, .0235, .0225, 2.0, 0), (.192, .0235, .0225, 2.0, 0), (.196, .0215, .0205, 2.0, 0)):
            rings.append([V(OX + dx + a * sp(math.cos(2 * PI * j / 32), 2 / e), y, z + b * sp(math.sin(2 * PI * j / 32), 2 / e)) for j in range(32)])
        g.add(loft(rings, cap0=True, cap1=True), 0, STEER)
        # 輪軸座：從外管往後伸
        g.add(rbox(V(0.012, 0, z), (0.046, 0.034, 0.030), 0.010, segs=3), 0, STEER)
        g.add(zcyl(0.0175, 0.034, 24), 0, STEER @ T(0, 0, z))
        # 外側加強肋、鎖土除的凸台
        g.add(rbox(V(OX, 0.045, z + s * 0.0175), (0.010, 0.170, 0.006), 0.0025), 0, STEER)
        for y in (0.092, 0.161):
            g.add(zcyl(0.0085, 0.012, 18), 0, STEER @ T(OX - 0.008, y - 0.010, z + s * 0.0215))
        g.add(ycyl(0.0195, 0.0205, 0.010, 28), 1, STEER @ T(OX, 0.200, z))
        g.add(ycyl(0.0150, 0.0150, 0.150, 28), 2, STEER @ T(OX, 0.275, z))
    # 下三角台：連接轉向柱與兩支前叉
    g.add(rbox(V(0.016, 0.333, 0), (0.052, 0.034, 0.150), 0.010, segs=3), 3, STEER)
    for s in (-1, 1):
        g.add(ycyl(0.0235, 0.0235, 0.036, 28), 3, STEER @ T(OX, 0.333, s * 0.099))
        g.add(rbox(V(OX - 0.004, 0.333, s * 0.078), (0.040, 0.026, 0.040), 0.008, segs=3), 3, STEER)
        g.add(cylc(STEER @ V(OX - 0.026, 0.333, s * 0.099), V(-1, -.4, 0), 0.006, 0.006, seg=6), 4)
    g.add(ycyl(0.0135, 0.0135, 0.29, 20), 4, STEER @ T(0, 0.47, 0))
    g.add(ycyl(0.03, 0.03, 0.012, 24), 4, STEER @ T(0, 0.345, 0))
    g.add(ycyl(0.03, 0.03, 0.012, 24), 4, STEER @ T(0, 0.565, 0))
    g.add(yhex(0.036, 0.014), 4, STEER @ T(0, 0.585, 0))
    mkobj(nm('front_fork'), g, ['gloss', 'rubber', 'chrome', 'blackMetal', 'steel', 'cast'], P, sharp=42)


def grip_geo(L=0.118, r=0.0168):
    """握把：中段一圈圈細溝，內端有擋環、外端收圓"""
    prof = [(0.011, -L / 2), (r + 0.0045, -L / 2), (r + 0.0055, -L / 2 + 0.003), (r + 0.0045, -L / 2 + 0.006), (r + 0.0005, -L / 2 + 0.008)]
    n = 26
    for i in range(n):
        z = lerp(-L / 2 + 0.013, L / 2 - 0.014, i / (n - 1))
        prof.append((r + (0.0010 if i % 2 else -0.0004) + 0.0008 * math.sin(PI * i / (n - 1)), z))
    prof += [(r + 0.0012, L / 2 - 0.009), (r + 0.0014, L / 2 - 0.003), (r - 0.0010, L / 2), (0.011, L / 2)]
    return lathe(prof, V(0, 0, 0), Z_AX, 36, closed_profile=True)


GRIP_IN, GRIP_OUT = (.2225, 1.0255, .218), (.1560, .9935, .327)


def build_handlebar():
    P = part('handlebar')
    g = Geo()   # 0 blackMetal, 1 steel, 2 rubber, 3 gloss, 4 plasticSolid, 5 redCap, 6 hose, 7 lightGrey
    g.add(cyl(steer(0.6), steer(0.868), 0.017, seg=20), 0)
    g.add(rbox(V(.270, 1.008, 0), (.034, .034, .052), .008, segs=3), 0)
    half = [V(.272, 1.012, 0), V(.270, 1.016, .050), V(.256, 1.028, .120), V(.238, 1.031, .180), V(*GRIP_IN), V(*GRIP_OUT)]
    bar = [V(p.x, p.y, -p.z) for p in reversed(half[1:])] + half
    g.add(tube(bar, 0.011, samples=110, radial=14), 1)
    for s in (-1, 1):
        a, b = V(GRIP_IN[0], GRIP_IN[1], s * GRIP_IN[2]), V(GRIP_OUT[0], GRIP_OUT[1], s * GRIP_OUT[2])
        d = (b - a).normalized()
        g.add(grip_geo((b - a).length - .008), 2, T((a + b) / 2) @ rot_to(Z_AX, d))
        # 平衡端子
        g.add(lathe([(.0001, 0), (.0135, 0), (.0165, .003), (.0165, .012), (.0140, .017), (.0085, .0185), (.0001, .0185)], b - d * .004, d, 28), 3)
        # 開關座：兩半夾在握把內側
        c = a - d * .021
        Mh = T(c) @ rot_to(Z_AX, d)
        g.add(xf(rbox(V(0, 0, 0), (.050, .058, .034), .013, segs=4), Mh), 4)
        g.add(xf(rbox(V(0, 0, -.0005), (.0508, .0588, .0016), .0006), Mh), 3)
        g.add(rbox(c + V(-.026, .012, 0), (.008, .015, .016), .003, segs=3), 7 if s < 0 else 5)
        g.add(rbox(c + V(-.027, -.008, 0), (.007, .010, .018), .0028, segs=3), 3)
    g.add(tube([V(.262, 1.004, .165), V(.292, .972, .110), V(.312, .930, .060), V(.330, .880, .045)], 0.0042, samples=36, radial=8), 6)
    mkobj(nm('handlebar'), g, ['blackMetal', 'steel', 'rubber', 'gloss', 'plasticSolid', 'redCap', 'hose', 'lightGrey'], P, sharp=42)


def build_brake_levers():
    P = part('brake_levers')
    g = Geo()   # 0 castDark, 1 gloss, 2 alu, 3 hose
    for s in (-1, 1):
        # 總泵／拉桿座
        g.add(rbox(V(.272, 1.012, s * .176), (.046, .030, .044), .008, segs=3), 0)
        g.add(rbox(V(.268, 1.030, s * .172), (.038, .008, .036), .003), 1)
        g.add(ycyl(.0055, .0055, .034, 14), 2, T(.294, 1.006, s * .190))
        # 拉桿：扁的弧形桿，末端一顆圓球
        pts = cr_curve([V(.290, 1.005, s * .178), V(.309, 1.004, s * .205), V(.316, .999, s * .240), V(.307, .990, s * .280), V(.290, .980, s * .314), V(.274, .972, s * .334)], 40)
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, 40)] - pts[max(i - 1, 0)]).normalized()
            up = V(0, 1, 0)
            sd = t.cross(up).normalized()
            up = sd.cross(t).normalized()
            u = i / 40
            w, h = lerp(.0085, .0050, smooth_(u * 1.6)), lerp(.0062, .0046, u)
            rings.append([p + sd * (w * sp(math.cos(a), .8)) + up * (h * sp(math.sin(a), .8)) for a in (2 * PI * k / 16 for k in range(16))])
        g.add(loft(rings, cap0=True, cap1=True), 2)
        g.add(sphere(pts[-1], .0082, 18, 12), 2)
    # 前後煞車油管
    g.add(tube([V(.270, 1.004, .158), V(.296, .965, .090), V(.322, .905, .045), V(.360, .820, .030), V(.440, .680, -.010), V(.520, .540, -.060), V(.560, .420, -.078), V(.566, .320, -.072)], 0.0045, samples=90, radial=8), 3)
    g.add(tube([V(.270, 1.004, -.158), V(.296, .965, -.090), V(.322, .905, -.045), V(.360, .820, -.045), V(.440, .640, -.060), V(.450, .450, -.070), V(.415, .300, -.085), V(.350, .200, -.110),
                V(0.1, 0.18, -0.1), V(-0.12, 0.15, 0.02), V(-0.35, 0.15, 0.07), V(-0.5, 0.2, 0.075), V(-0.57, 0.28, 0.06)], 0.0045, samples=150, radial=8), 3)
    mkobj(nm('brake_levers'), g, ['castDark', 'gloss', 'alu', 'hose'], P, sharp=42)


def smooth_(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------- 輪子 ----------------
_SPOKE = None


def spoke_geo():
    """一根輪輻：中間一道深溝，兩側的稜往輪框張開（原廠五爪框的樣子）。沿 +X 伸出"""
    global _SPOKE
    if _SPOKE is None:
        #      半徑   半寬    溝半寬  半厚   溝深
        ST_ = [(.034, .0215, .0080, .0215, .0040), (.050, .0175, .0075, .0205, .0075), (.070, .0150, .0072, .0190, .0100), (.092, .0142, .0076, .0178, .0108),
               (.114, .0150, .0088, .0170, .0108), (.132, .0172, .0110, .0165, .0100), (.146, .0215, .0145, .0165, .0080), (.156, .0275, .0190, .0170, .0055)]
        cols = [[r[k] for r in ST_] for k in range(5)]
        rings = []
        for i in range(29):
            r, w, gw, h, gd = [cr(c, i / 28 * (len(ST_) - 1)) for c in cols]
            half = [(-w, h * .30), (-w * .97, h * .72), (-w * .84, h * .96), (-(w + gw) / 2, h), (-gw * .92, h * .93), (-gw * .62, h - gd * .82), (-gw * .28, h - gd), (gw * .28, h - gd),
                    (gw * .62, h - gd * .82), (gw * .92, h * .93), ((w + gw) / 2, h), (w * .84, h * .96), (w * .97, h * .72), (w, h * .30)]
            ring = half + [(a, -b) for a, b in reversed(half)]
            rings.append([V(r, a, b) for a, b in ring])
        _SPOKE = loft(rings)
    return _SPOKE


def tire_geo(R, W, rimR, pitches=22):
    """輪胎：胎紋是真的凹下去的溝。每個花紋節距左右各一條彎溝、彼此錯開半節，網格直線沿著溝走，邊緣才會俐落"""
    hw = W / 2
    prof = [(rimR + .0095, -hw * .70), (rimR + .0125, -hw * .80), (rimR + .020, -hw * .915), (rimR + .0245, -hw * .955), (rimR + .0265, -hw * .945), (rimR + .034, -hw * .992),
            (R - .0350, -hw), (R - .0250, -hw * .972), (R - .0165, -hw * .90), (R - .0095, -hw * .76), (R - .0045, -hw * .56), (R - .0013, -hw * .30), (R, 0.0)]
    pts = cr_curve([V(a, b, 0) for a, b in prof], 19)
    half = [(p.x, p.y) for p in pts]
    full = half + [(r, -z) for r, z in reversed(half[:-1])]
    nz = len(full)
    zs = [z / hw for _, z in full]
    cols = []                                             # (基準角, 溝編號 0 左 / 1 右, 橫向偏移)
    p_ang = 2 * PI / pitches
    gw = .0026 / R                                        # 溝半寬（弧度）
    for k in range(pitches):
        for side in (0, 1):
            c = (k + side * .5) * p_ang
            for o in (-gw, -gw * .55, gw * .55, gw):
                cols.append((c, side, o))
            cols.append((c + p_ang * .25, side, None))

    def groove(side, zz, rad):
        """回傳 (溝中心的角度偏移, 深度)"""
        t = -zz if side == 0 else zz                       # 0 中央 → 1 胎肩
        if rad < R - .024:                                 # 胎壁、胎唇不刻溝
            t = max(t, 1.0)
        shift = .30 * (t - .10) - .16 * max(0, t) ** 2.4
        depth = .0042 * smooth_((t - .10) / .07) * smooth_((.955 - t) / .06)
        return shift, depth
    verts, faces, fuv = [], [], []
    nc = len(cols)
    for i, (r, z) in enumerate(full):
        for (c, side, o) in cols:
            s0, d0 = groove(0, zs[i], r)
            s1, d1 = groove(1, zs[i], r)
            # 溝中心沿曲線歪斜：左右胎肩各自的方向相反，在中央歸零所以接得起來
            shift = (s0 if zs[i] < 0 else -s1) if abs(zs[i]) > .10 else 0.0
            a = c + shift + (o or 0.0)
            depth = 0.0
            if o is not None and abs(o) < gw * .9:
                depth = d0 if side == 0 else d1
            rr = r - depth
            verts.append(V(rr * math.cos(a), rr * math.sin(a), z))
    for i in range(nz - 1):
        for j in range(nc):
            j2 = (j + 1) % nc
            faces.append((i * nc + j, i * nc + j2, (i + 1) * nc + j2, (i + 1) * nc + j))
            fuv.append(((j / nc, i / (nz - 1)), ((j + 1) / nc, i / (nz - 1)), ((j + 1) / nc, (i + 1) / (nz - 1)), (j / nc, (i + 1) / (nz - 1))))
    return verts, faces, fuv


def wheel_meshes(pid, holder, R, W, rimR):
    hw = W / 2
    t = Geo().add(tire_geo(R, W, rimR))
    size = '110/70-12 47L' if pid == 'front_wheel' else '120/70-12 58L'
    for s in (-1, 1):                                                    # 胎壁：規格字樣與兩圈細環
        t.add(text_ring(size, .0125, R - .0405, hw * .985, .0022, s))
        t.add(text_ring('TUBELESS', .0105, R - .0398, hw * .985, .0022, s, a0=-PI / 2))
        t.add(text_ring('SCOOTER  TIRE', .0085, R - .0390, hw * .985, .0022, s, a0=PI))
        t.add(text_ring('ROTATION  >>>', .0085, R - .0390, hw * .985, .0022, s, a0=0))
        for r_, zz in ((R - .0445, .990), (R - .0265, .982)):
            t.add(torus(V(0, 0, s * hw * zz), r_, .0009, Z_AX, seg=110, tseg=6))
    mkobj(nm(pid, 'tire'), t, ['tireTread'], holder, sharp=38)
    # 輪框：外緣圓唇、胎唇座、中間下凹的框底。lip 為外唇半寬
    lip = hw * 0.80
    out = [(rimR + .0135, lip - .0030), (rimR + .0142, lip - .0010), (rimR + .0135, lip + .0008), (rimR + .0112, lip + .0012), (rimR + .0085, lip - .0004), (rimR + .0062, lip - .0040),
           (rimR + .0048, lip - .0085), (rimR + .0020, lip - .0140), (rimR - .0030, lip - .0190), (rimR - .0045, lip - .0240)]
    inner = out + [(rimR - .0050, 0.0)] + [(r, -z) for r, z in reversed(out)]
    back = [(rimR + .0120, -lip + .0040), (rimR + .0050, -lip + .0100), (rimR + .0010, -lip * .4), (rimR + .0010, lip * .4), (rimR + .0050, lip - .0100), (rimR + .0120, lip - .0040)]
    g = Geo()   # 0 blackMetal, 1 steel, 2 chrome
    g.add(lathe(inner + back, V(0, 0, 0), Z_AX, 120, closed_profile=True), 0)
    hub = [(.0120, -.0385), (.0230, -.0385), (.0265, -.0365), (.0290, -.0310), (.0330, -.0255), (.0400, -.0215), (.0430, -.0170), (.0430, .0170), (.0400, .0215), (.0330, .0255),
           (.0290, .0310), (.0265, .0365), (.0230, .0385), (.0120, .0385)]
    g.add(lathe(hub, V(0, 0, 0), Z_AX, 60, closed_profile=True), 0)
    for f in (-1, 1):                                                    # 軸承油封
        g.add(lathe([(.0120, .0378 * f), (.0205, .0378 * f), (.0205, .0392 * f), (.0120, .0392 * f)], V(0, 0, 0), Z_AX, 40, closed_profile=True), 1)
    sp_ = spoke_geo()
    for k in range(5):
        g.add(sp_, 0, Rz(k * 2 * PI / 5 + PI / 2))
    a = PI / 2 + PI / 5
    Mv = Rz(a - PI / 2) @ T(0, rimR - .0045, 0)
    g.add(ycyl(.0032, .0046, .010, 14), 1, Mv @ T(0, -.005, 0))
    g.add(ycyl(.0034, .0034, .016, 14), 2, Mv @ T(0, -.017, 0))
    mkobj(nm(pid, 'rim'), g, ['blackMetal', 'steel', 'chrome'], holder, sharp=42)


def build_front_wheel():
    P = part('front_wheel')
    spin = anim_empty('front_wheel', 'frontWheel', P, loc=FA)
    wheel_meshes('front_wheel', spin, FR, FW, 0.1524)
    g = Geo()
    g.add(zcyl(0.0075, 0.250, 16))
    g.add(zcyl(0.0135, 0.0025, 24), M=T(0, 0, 0.1175))
    g.add(zhex(0.019, 0.010), M=T(0, 0, 0.1235))
    g.add(zcyl(0.0055, 0.006, 16), M=T(0, 0, 0.130))
    g.add(zhex(0.017, 0.010), M=T(0, 0, -0.1225))
    for s in (-1, 1):
        g.add(zcyl(0.0125, 0.042, 20), M=T(0, 0, s * 0.0605))
    ax = empty('front_wheel_axle', P, loc=FA)
    mkobj(nm('front_wheel', 'axle'), g, ['steel'], ax)


def build_rear_wheel():
    P = part('rear_wheel')
    spin = anim_empty('rear_wheel', 'rearWheel', P, loc=RA)
    wheel_meshes('rear_wheel', spin, RR, RW, 0.1524)


def disc_meshes(pid, holder, rOut, rIn, holes, waves=10, amp=0.0032):
    """花瓣碟：外緣起伏、兩排散熱孔，中間是五爪鋁座，浮動鉚釘鎖在一起"""
    g = Geo()   # 0 steel, 1 castDark, 2 blackMetal
    polys = ring_holes(rOut, rIn, holes, seg=96)
    n = waves * 16
    edge = []
    for k in range(n):
        a = 2 * PI * k / n
        w = (k % 16) / 16
        dip = max(0.0, 1 - ((w - .5) / .24) ** 2) ** .7          # 每瓣中間挖一個圓缺口
        edge.append(((rOut - amp * dip) * math.cos(a), (rOut - amp * dip) * math.sin(a)))
    polys[0] = edge
    inn = []
    for k in range(100):                                          # 內緣五個凸耳
        a = 2 * PI * k / 100
        inn.append(((rIn - .006 * max(0, math.cos(5 * a - 1.5)) ** 4) * math.cos(a), (rIn - .006 * max(0, math.cos(5 * a - 1.5)) ** 4) * math.sin(a)))
    polys[1] = inn
    g.add(shape_geo(polys, 0.0038, 0.0, M=T(0, 0, -0.0019)), 0)
    # 碟座：五爪
    star = []
    for k in range(120):
        a = 2 * PI * k / 120
        c = max(0.0, math.cos(5 * a - 1.5))
        r = lerp(.0385, rIn - .0010, c ** 1.6)
        star.append((r * math.cos(a), r * math.sin(a)))
    g.add(shape_geo([star, circle_pts(0, 0, .0225, 40)] + [circle_pts(.0325 * math.cos(k / 5 * 2 * PI + .3 + PI / 5), .0325 * math.sin(k / 5 * 2 * PI + .3 + PI / 5), .0032, 12) for k in range(5)], 0.0060, 0.0010, M=T(0, 0, -0.0030)), 1)
    for k in range(5):
        a = k / 5 * 2 * PI + 0.3
        r = rIn - .0055
        g.add(zcyl(0.0062, 0.0086, 20), 2, T(r * math.cos(a), r * math.sin(a), 0))
        g.add(zcyl(0.0032, 0.0096, 14), 0, T(r * math.cos(a), r * math.sin(a), 0))
    mkobj(nm(pid), g, ['steel', 'castDark', 'blackMetal'], holder, sharp=42)


def build_front_disc():
    P = part('front_disc')
    sp_ = anim_empty('front_disc', 'frontDisc', P, loc=FA + V(0, 0, -0.052))
    disc_meshes('front_disc', sp_, 0.1225, 0.080, [{'r': 0.0895, 'count': 20, 'size': 0.0031}, {'r': 0.1010, 'count': 20, 'size': 0.0034, 'phase': 0.10}, {'r': 0.1115, 'count': 20, 'size': 0.0028, 'phase': 0.20}])


def build_rear_disc():
    P = part('rear_disc')
    sp_ = anim_empty('rear_disc', 'rearDisc', P, loc=RA + V(0, 0, 0.052))
    disc_meshes('rear_disc', sp_, 0.1, 0.064, [{'r': 0.0725, 'count': 16, 'size': 0.0029}, {'r': 0.0815, 'count': 16, 'size': 0.0031, 'phase': 0.12}, {'r': 0.0905, 'count': 16, 'size': 0.0026, 'phase': 0.24}], waves=8, amp=0.0028)


def caliper(g, center, angle, zIn, zOut):
    """單向雙活塞卡鉗：弧形本體跨在碟盤上，外側有活塞凸包、來令片插銷、放油螺絲"""
    M = T(center) @ Rz(angle + PI / 2)
    out = 1 if center.z > 0 else -1
    zc = (zIn + zOut) / 2 - center.z
    w = abs(zOut - zIn)
    zo = zc + out * w / 2
    g.add(rbox(V(0, .014, zc), (.082, .020, w), .007, segs=3), 0, M)                       # 跨過碟緣的橋
    g.add(rbox(V(0, -.002, zo - out * .009), (.084, .042, .018), .008, segs=3), 0, M)      # 外側本體
    g.add(rbox(V(0, -.002, zc - out * (w / 2 - .006)), (.070, .036, .012), .005, segs=3), 0, M)
    for s in (-1, 1):
        g.add(xf(lathe([(.0001, .0055), (.0125, .0055), (.0155, .0035), (.0165, 0), (.0165, -.006)], V(s * .0195, -.004, zo), V(0, 0, out), 32), M), 0)
        g.add(xf(cylc(V(s * .0195, -.004, zo + out * .0056), V(0, 0, 1), .0012, .0095, seg=24), M), 3)
        g.add(rbox(V(0, -.006, -zc * 0 + s * .0052), (.056, .026, .0055), .002), 1, M)      # 來令片
        g.add(xf(cylc(V(s * .031, .0145, zo + out * .001), V(0, 0, 1), .006, .0055, seg=6), M), 2)
    g.add(ycyl(.0032, .0040, .012, 12), 2, M @ T(.026, .027, zc + out * .004))
    g.add(ycyl(.0046, .0046, .006, 14), 2, M @ T(-.022, .026, zc + out * .004))


def build_front_caliper():
    P = part('front_caliper')
    a = deg(160)
    p = V(FA.x + 0.103 * math.cos(a), FA.y + 0.103 * math.sin(a), -0.052)
    g = Geo()   # 0 castDark, 1 pad, 2 steel, 3 cast
    caliper(g, p, a, -0.080, -0.034)
    g.add(rbox(V(.592, .285, -.088), (.066, .024, .009), .004, segs=3, M=T(.592, .285, -.088) @ Rz(.35) @ T(-.592, -.285, .088)), 3)
    for x, y in ((.570, .277), (.612, .293)):
        g.add(zhex(.011, .006), 2, T(x, y, -.095))
    mkobj(nm('front_caliper'), g, ['castDark', 'pad', 'steel', 'cast'], P, sharp=42)


def build_rear_caliper():
    P = part('rear_caliper')
    a = deg(38)
    p = V(RA.x + 0.083 * math.cos(a), RA.y + 0.083 * math.sin(a), 0.052)
    g = Geo()
    caliper(g, p, a, 0.032, 0.076)
    g.add(cyl(V(p.x, p.y, 0.076), V(p.x + 0.02, p.y - 0.03, 0.08), 0.008, seg=12), 3)
    mkobj(nm('rear_caliper'), g, ['castDark', 'pad', 'steel', 'cast'], P)


def shock(pid, P, bottom, top):
    Mh, L = M_place(bottom, top)
    M = Mh @ T(0, -L / 2, 0)
    g = Geo()   # 0 gloss, 1 chrome, 2 blackMetal, 3 rubber, 4 castDark
    for y in (0, L):
        g.add(tube_wall(.0150, .0095, -.0140, .0140, 28), 4, M @ T(0, y, 0))
        g.add(tube_wall(.0095, .0050, -.0165, .0165, 24), 3, M @ T(0, y, 0))
    g.add(ycyl(.0095, .0130, .020, 20), 4, M @ T(0, .022, 0))
    g.add(ycyl(.0185, .0185, L * .44, 30), 0, M @ T(0, .030 + L * .22, 0))
    g.add(ycyl(.0062, .0062, L * .42, 16), 1, M @ T(0, L * .72, 0))
    g.add(ycyl(.0125, .0110, .026, 20), 3, M @ T(0, L * .84, 0))                             # 緩衝膠
    y0, y1 = L * .19, L * .895
    pts = []                                                                                    # 漸進式彈簧：下密上疏
    for i in range(241):
        t = i / 240
        a = 2 * PI * 9.2 * (t ** .86)
        pts.append(V(.0262 * math.cos(a), lerp(y0, y1, t), .0262 * math.sin(a)))
    g.add(tube(pts, .0043, samples=240, radial=10), 2, M)
    g.add(lathe([(.0186, -.006), (.0320, -.004), (.0335, 0), (.0320, .003), (.0186, .004)], V(0, y0 - .004, 0), Y_AX, 36, closed_profile=True), 2, M)
    for k in range(5):                                                                          # 預載調整環的缺口
        a = 2 * PI * k / 5
        g.add(rbox(V(.0215 * math.cos(a), y0 - .014, .0215 * math.sin(a)), (.008, .012, .008), .002), 2, M)
    g.add(lathe([(.0070, -.004), (.0320, -.003), (.0335, .001), (.0290, .007), (.0140, .013), (.0070, .013)], V(0, y1 + .003, 0), Y_AX, 36, closed_profile=True), 2, M)
    mkobj(nm(pid), g, ['gloss', 'chrome', 'blackMetal', 'rubber', 'castDark'], P, sharp=42)


def build_rear_shock_l():
    shock('rear_shock_l', part('rear_shock_l'), V(-0.69, 0.33, -0.125), V(-0.648, 0.628, -0.125))


def build_rear_shock_r():
    shock('rear_shock_r', part('rear_shock_r'), V(-0.69, 0.335, 0.121), V(-0.648, 0.628, 0.121))


def build_rear_arm():
    P = part('rear_arm')
    outline = [(-0.22, 0.225), (-0.24, 0.245), (-0.34, 0.25), (-0.5, 0.255), (-0.6, 0.27), (-0.655, 0.305), (-0.672, 0.345), (-0.7, 0.352),
               (-0.716, 0.325), (-0.706, 0.26), (-0.69, 0.215), (-0.655, 0.196), (-0.6, 0.2), (-0.5, 0.214), (-0.34, 0.19), (-0.24, 0.186), (-0.22, 0.2)]
    g = Geo()   # 0 cast, 1 steel
    g.add(shape_geo([outline, circle_pts(-0.6525, 0.236, 0.009, 20)], 0.02, 0.003, M=T(0, 0, 0.078)), 0)
    for (x, y) in ((-0.232, 0.205), (-0.33, 0.22)):
        g.add(zhex(0.014, 0.008), 1, T(x, y, 0.1))
    g.add(zhex(0.024, 0.014), 1, T(-0.6525, 0.236, 0.106))
    g.add(zcyl(0.0075, 0.03, 12), 1, T(-0.6525, 0.236, 0.1))
    mkobj(nm('rear_arm'), g, ['cast', 'steel'], P, sharp=50)


def build_center_stand():
    P = part('center_stand')
    g = Geo()   # 0 blackMetal, 1 rubber, 2 steel
    g.add(cyl(V(-0.31, 0.165, -0.1), V(-0.31, 0.165, 0.1), 0.011, seg=14), 0)
    for s in (-1, 1):
        g.add(cyl(V(-0.31, 0.165, s * 0.095), V(-0.335, 0.02, s * 0.13), 0.013, seg=14), 0)
        g.add(rbox(V(-0.338, 0.008, s * 0.13), (0.05, 0.012, 0.03), 0.004), 1)
        Ms, _ = M_place(V(-0.3, 0.12, s * 0.07), V(-0.25, 0.17, s * 0.06), start=True)
        g.add(helix(0.006, 0.07, 9, 0.0016), 2, Ms)
    g.add(cyl(V(-0.335, 0.035, -0.12), V(-0.335, 0.035, 0.12), 0.01, seg=12), 0)
    g.add(cyl(V(-0.33, 0.06, -0.12), V(-0.37, 0.085, -0.2), 0.009, seg=12), 0)
    mkobj(nm('center_stand'), g, ['blackMetal', 'rubber', 'steel'], P)


def build_kickstand():
    P = part('kickstand')
    g = Geo()
    g.add(cyl(V(0.0, 0.19, -0.14), V(-0.24, 0.205, -0.152), 0.012, 0.009, seg=14), 0)
    g.add(rbox(V(-0.25, 0.2, -0.155), (0.04, 0.008, 0.035), 0.003), 0)
    g.add(zcyl(0.014, 0.025, 14), 0, T(0.0, 0.19, -0.14))
    Ms, _ = M_place(V(-0.02, 0.185, -0.15), V(-0.1, 0.17, -0.145), start=True)
    g.add(helix(0.005, 0.08, 10, 0.0014), 1, Ms)
    mkobj(nm('kickstand'), g, ['blackMetal', 'steel'], P)


def build_engine_hanger():
    P = part('engine_hanger')
    g = Geo()   # 0 blackMetal, 1 rubber, 2 steel
    for s in (-1, 1):
        g.add(rbox(V(0, 0, 0), (0.12, 0.032, 0.006), 0.006, M=M_at(-0.095, 0.194, s * 0.05, rz=0.02)), 0)
    g.add(zcyl(0.016, 0.12, 18), 1, T(-0.045, 0.192, 0))
    g.add(zcyl(0.016, 0.12, 18), 1, T(-0.145, 0.196, 0))
    g.add(zcyl(0.006, 0.14, 10), 2, T(-0.045, 0.192, 0))
    mkobj(nm('engine_hanger'), g, ['blackMetal', 'rubber', 'steel'], P)


BUILDERS = [build_frame, build_front_fork, build_handlebar, build_brake_levers, build_front_wheel, build_rear_wheel,
            build_front_disc, build_rear_disc, build_front_caliper, build_rear_caliper, build_rear_shock_l, build_rear_shock_r,
            build_rear_arm, build_center_stand, build_kickstand, build_engine_hanger]
