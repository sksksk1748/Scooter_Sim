# -*- coding: utf-8 -*-
"""引擎：曲軸箱、曲軸連桿、活塞、汽缸、汽缸頭、汽門、凸輪、正時、飛輪、定子、風扇、導風罩、火星塞等。
汽缸相關零件建在「引擎座標」（X 沿汽缸軸、仰角 8°）裡。"""
from cylib import *


def xsq(w, h, depth, r, hole=0.0, bevel=0.0):
    """圓角方形（可含圓孔）沿引擎 X 擠出（形狀 x → -Z、y → Y）"""
    polys = [rrect(w, h, r, 4)]
    if hole:
        polys.append(circle_pts(0, 0, hole, 32))
    return shape_geo(polys, depth, bevel, M=XSQ)


def xframe(w, h, depth, r, iw, ih):
    ir = r * 0.6
    a, b = iw / 2, ih / 2
    inner = [(-a + ir, -b), (a - ir, -b), (a, -b + ir), (a, b - ir), (a - ir, b), (-a + ir, b), (-a, b - ir), (-a, -b + ir)]
    return shape_geo([rrect(w, h, r, 4), inner], depth, 0.0, M=XSQ)


def eng_frame(pid, parent):
    return empty('%s_eng' % pid, parent, loc=CC, rotz=CYL)


def build_crankcase_l():
    P = part('crankcase_l')
    g = Geo()   # 0 case, 1 steel
    c = (CC.x, CC.y, 0.108, -0.6, 0.255, 0.098)
    g.add(extrude(capsule_pts(*c), -0.075, -0.07), 0)
    g.add(ring_extrude(capsule_pts(*c), capsule_pts(CC.x, CC.y, 0.1, -0.6, 0.255, 0.09), -0.14, -0.075), 0)
    g.add(rbox(V(-0.2625, 0.28, -0.0375), (0.155, 0.22, 0.075), 0.03), 0)
    g.add(xsq(0.09, 0.09, 0.03, 0.015), 0, ENG @ T(0.03, 0, -0.0225) @ S(1, 1, 0.5))
    g.add(zcyl(0.019, 0.06, 22), 0, T(-0.145, 0.196, -0.03))
    g.add(rbox(V(-0.18, 0.2, -0.03), (0.06, 0.03, 0.05), 0.006), 0)
    g.add(rbox(V(-0.688, 0.31, -0.122), (0.04, 0.06, 0.012), 0.004), 0)
    g.add(zcyl(0.011, 0.03, 14), 0, T(-0.69, 0.33, -0.125))
    g.add(zcyl(0.014, 0.03, 14), 0, T(-0.31, 0.168, -0.085))
    g.add(zcyl(0.03, 0.01, 24), 0, T(RA.x, RA.y, -0.07))
    for a in (-1, 1):
        for b in (-1, 1):
            g.add(xcyl(0.003, 0.2, 8), 1, ENG @ T(0.1, a * 0.032, b * 0.032 - 0.004))
    mkobj(nm('crankcase_l'), g, ['case', 'steel'], P, sharp=50)


def build_crankcase_r():
    P = part('crankcase_r')
    g = Geo()   # 0 case, 1 cast, 2 yellowCap
    g.add(rbox(V(-0.2625, 0.28, 0.0425), (0.155, 0.22, 0.085), 0.03), 0)
    g.add(xsq(0.09, 0.09, 0.03, 0.015), 0, ENG @ T(0.03, 0, 0.0225) @ S(1, 1, 0.5))
    g.add(zcyl(0.019, 0.06, 22), 0, T(-0.145, 0.196, 0.03))
    g.add(rbox(V(-0.18, 0.2, 0.03), (0.06, 0.03, 0.05), 0.006), 0)
    g.add(ycyl(0.022, 0.022, 0.012, 28), 1, T(-0.3, 0.166, 0.05))
    g.add(yhex(0.022, 0.006), 1, T(-0.3, 0.157, 0.05))
    g.add(ycyl(0.013, 0.013, 0.014, 18), 0, T(-0.19, 0.39, 0.065))
    for (x, y) in ((-0.232, 0.205), (-0.33, 0.22)):
        g.add(zcyl(0.012, 0.03, 14), 0, T(x, y, 0.07))
    g.add(rbox(V(-0.28, 0.21, 0.07), (0.12, 0.03, 0.018), 0.005), 0)
    g.add(zcyl(0.014, 0.03, 14), 0, T(-0.31, 0.168, 0.085))
    g.add(box(V(0, 0, 0), (0.012, 0.004, 0.004)), 2, M_at(CC.x + 0.07 * math.cos(CYL), CC.y + 0.07 * math.sin(CYL), 0.088, rz=CYL))
    mkobj(nm('crankcase_r'), g, ['case', 'cast', 'yellowCap'], P, sharp=50)


def build_crankshaft():
    P = part('crankshaft')
    E = eng_frame('crankshaft', P)
    rot = anim_empty('crankshaft', 'crank', E)
    g = Geo()   # 0 steel, 1 chrome
    g.add(zcyl(0.011, 0.265, 18), 0, T(0, 0, -0.0025))
    web = arc_pts(0, 0, 0.047, deg(40), deg(320), 36)[:] + arc_pts(0.02, 0, 0.022, deg(-60), deg(60), 12)
    for s in (-1, 1):
        g.add(shape_geo([web], 0.013, 0.002, M=T(0, 0, 0.0225 if s > 0 else -0.0355)), 0)
    g.add(zcyl(0.0095, 0.046, 18), 1, T(CRANK_R, 0, 0))
    g.add(shape_geo(gear_poly(0.0115, 0.0135, 14, 0.011 * 0.0), 0.007, M=T(0, 0, 0.0465)), 0)
    mkobj(nm('crankshaft', 'crank'), g, ['steel', 'chrome'], rot, sharp=45)
    # 連桿：I 字斷面的輪廓，大頭與小頭各有一個孔
    X0, px, py = slider(0)
    rod = anim_empty('crankshaft', 'conrod', E, loc=(px, py, 0))
    L = ROD
    g = Geo()
    out = capsule_pts(0, 0, 0.018, L, 0, 0.0105, na=32, nb=24, nl=10)
    g.add(shape_geo([out, circle_pts(0, 0, 0.0098, 24), circle_pts(L, 0, 0.0068, 16)], 0.011, 0.0015, M=T(0, 0, -0.0055)), 0)
    g.add(box(V(L / 2, 0, 0), (L - 0.045, 0.006, 0.0125)), 0)
    mkobj(nm('crankshaft', 'rod'), g, ['steel'], rod, sharp=45)


def build_piston():
    P = part('piston')
    E = eng_frame('piston', P)
    X0, _, _ = slider(0)
    p = anim_empty('piston', 'piston', E, loc=(X0, 0, 0))
    g = Geo()   # 0 alu, 1 darkSteel, 2 chrome
    prof = [(0.0, -0.016), (0.0255, -0.016), (0.0259, -0.012), (0.0259, 0.014), (0.0255, 0.0175), (0.024, 0.019), (0.0, 0.019)]
    g.add(lathe(prof, V(0, 0, 0), X_AX, 40, closed_profile=True), 0)
    for x in (0.0145, 0.011, 0.0065):
        g.add(lathe([(0.0255, x - 0.0007), (0.02605, x - 0.0007), (0.02605, x + 0.0007), (0.0255, x + 0.0007)], V(0, 0, 0), X_AX, 40, closed_profile=True), 1)
    g.add(zcyl(0.0065, 0.046, 16), 2)
    mkobj(nm('piston'), g, ['alu', 'darkSteel', 'chrome'], p, sharp=45)


def build_cylinder():
    P = part('cylinder')
    g = Geo()   # 0 cast, 1 fins
    g.add(xsq(0.078, 0.078, 0.085, 0.012, 0.0262), 0, ENG @ T(0.06, 0, 0))
    for k in range(8):
        g.add(xsq(0.112, 0.11, 0.0032, 0.02, 0.03), 1, ENG @ T(0.066 + k * 0.0105, 0, 0))
    g.add(rbox(V(0.1025, 0, 0.047), (0.085, 0.036, 0.022), 0.004), 0, ENG)
    mkobj(nm('cylinder'), g, ['cast', 'fins'], P, sharp=50)


def build_cyl_head():
    P = part('cyl_head')
    g = Geo()   # 0 cast, 1 fins, 2 steel
    g.add(xsq(0.13, 0.11, 0.05, 0.016, 0, 0.003), 0, ENG @ T(0.145, 0, 0.004))
    for k in range(4):
        g.add(xsq(0.146, 0.126, 0.003, 0.02), 1, ENG @ T(0.151 + k * 0.011, 0, 0.004))
    g.add(xframe(0.13, 0.115, 0.025, 0.016, 0.11, 0.086), 0, ENG @ T(0.195, 0, 0.004))
    g.add(ycyl(0.017, 0.017, 0.024, 22), 0, ENG @ T(0.183, 0.064, 0))
    g.add(rbox(V(0.183, 0.074, 0), (0.04, 0.008, 0.05), 0.004), 0, ENG)
    g.add(ycyl(0.016, 0.016, 0.02, 22), 0, ENG @ T(0.183, -0.062, 0))
    g.add(rbox(V(0.183, -0.072, 0), (0.036, 0.008, 0.05), 0.004), 0, ENG)
    for s in (-1, 1):
        g.add(ycyl(0.003, 0.003, 0.02, 8), 2, ENG @ T(0.183, -0.078, s * 0.019))
    g.add(ycyl(0.013, 0.013, 0.03, 18), 0, ENG @ T(0.172, 0.016, 0.07) @ rot_to(Y_AX, V(0, 0.3, 1)))
    for a in (-1, 1):
        for b in (-1, 1):
            g.add(xhex(0.012, 0.007), 2, ENG @ T(0.198, a * 0.036, b * 0.044 + 0.004))
    mkobj(nm('cyl_head'), g, ['cast', 'fins', 'steel'], P, sharp=50)


def build_valves():
    P = part('valves')
    E = eng_frame('valves', P)

    def mk(vtype, base, d, z, headR):
        b = V(base[0], base[1], z)
        vg = anim_empty('valves', 'valve', E, loc=b, R=rot_to(Y_AX, d), vtype=vtype, dir='%.6f,%.6f,%.6f' % tuple(d))
        vg.name = 'a_valves_valve_%s%s' % (vtype, 'L' if z < 0 else 'R')
        g = Geo()   # 0 steel, 1 darkSteel
        g.add(ycyl(headR, headR, 0.0022, 24), 0)
        g.add(ycyl(0.003, headR * 0.8, 0.008, 16), 0, T(0, 0.005, 0))
        g.add(ycyl(0.0025, 0.0025, 0.062, 10), 0, T(0, 0.034, 0))
        g.add(helix(0.0075, 0.024, 6, 0.0011, per_turn=12), 1, T(0, 0.034, 0))
        g.add(ycyl(0.0085, 0.006, 0.004, 16), 0, T(0, 0.06, 0))
        mkobj(nm('valves'), g, ['steel', 'darkSteel'], vg)
    dIn, dEx = V(0.057, 0.017, 0).normalized(), V(0.057, -0.017, 0).normalized()
    for s in (-1, 1):
        mk('in', (0.1456, 0.0135), dIn, s * 0.0115, 0.0105)
        mk('ex', (0.1456, -0.0135), dEx, s * 0.0105, 0.009)


def build_head_cover():
    P = part('head_cover')
    g = Geo()   # 0 cast, 1 steel, 2 alu
    g.add(rbox(V(0.2375, 0, 0.004), (0.035, 0.118, 0.13), 0.012), 0, ENG)
    for a in (-1, 1):
        for b in (-1, 1):
            g.add(xhex(0.01, 0.005), 1, ENG @ T(0.256, a * 0.044, b * 0.044 + 0.004))
    for s in (-1, 1):
        g.add(ycyl(0.013, 0.013, 0.008, 22), 2, ENG @ T(0.236, s * 0.061, 0.004))
    mkobj(nm('head_cover'), g, ['cast', 'steel', 'alu'], P, sharp=50)


def lobe_poly():
    return [arc_pts(0, 0, 0.0105, deg(50), deg(310), 24) + arc_pts(0.0085, 0, 0.0045, deg(-55), deg(55), 10)]


def build_camshaft():
    P = part('camshaft')
    E = eng_frame('camshaft', P)
    rot = anim_empty('camshaft', 'cam', E, loc=(0.207, 0, 0))
    g = Geo()
    g.add(zcyl(0.008, 0.085, 16), 0, T(0, 0, 0.003))
    g.add(shape_geo(lobe_poly(), 0.008, M=T(0, 0, 0.004)), 0)
    g.add(shape_geo(lobe_poly(), 0.008, M=T(0, 0, -0.014) @ Rz(PI * 0.72)), 0)
    mkobj(nm('camshaft', 'cam'), g, ['steel'], rot, sharp=45)
    g = Geo()
    for s in (-1, 1):
        g.add(rbox(V(0.214, s * 0.03, 0), (0.012, 0.009, 0.034), 0.003), 0, ENG)
        g.add(zcyl(0.004, 0.06, 12), 0, ENG @ T(0.214, s * 0.036, 0.004))
    mkobj(nm('camshaft', 'rocker'), g, ['steel'], P)


def build_cam_sprocket():
    P = part('cam_sprocket')
    E = eng_frame('cam_sprocket', P)
    rot = anim_empty('cam_sprocket', 'camSprocket', E, loc=(0.207, 0, 0.05))
    g = Geo()   # 0 steel, 1 ceramic
    g.add(shape_geo(gear_poly(0.0265, 0.0292, 28, 0.006), 0.006, M=T(0, 0, -0.003)), 0)
    g.add(zhex(0.01, 0.005), 0, T(0, 0, 0.006))
    g.add(box(V(0.018, 0, 0.0035), (0.012, 0.002, 0.001)), 1)
    mkobj(nm('cam_sprocket'), g, ['steel', 'ceramic'], rot, sharp=45)


def build_tensioner():
    P = part('tensioner')
    g = Geo()   # 0 cast, 1 steel
    g.add(ycyl(0.009, 0.009, 0.036, 18), 0, ENG @ T(0.11, 0.058, 0.05))
    g.add(rbox(V(0.11, 0.04, 0.05), (0.036, 0.006, 0.024), 0.004), 0, ENG)
    for s in (-1, 1):
        g.add(yhex(0.008, 0.004), 1, ENG @ T(0.11 + s * 0.014, 0.044, 0.05))
    g.add(yhex(0.01, 0.005), 1, ENG @ T(0.11, 0.078, 0.05))
    mkobj(nm('tensioner'), g, ['cast', 'steel'], P)


def build_flywheel():
    P = part('flywheel')
    rot = anim_empty('flywheel', 'flywheel', P, loc=CC)
    g = Geo()   # 0 blackMetal, 1 darkSteel, 2 steel, 3 ceramic
    g.add(tube_wall(0.062, 0.058, 0.087, 0.123, 56), 0)
    g.add(zcyl(0.062, 0.004, 56), 1, T(0, 0, 0.123))
    g.add(zcyl(0.02, 0.012, 22), 2, T(0, 0, 0.13))
    g.add(zhex(0.017, 0.008), 2, T(0, 0, 0.139))
    for k in range(6):
        a = k / 6 * 2 * PI + 0.3
        g.add(zcyl(0.007, 0.0012, 14), 1, T(0.04 * math.cos(a), 0.04 * math.sin(a), 0.1253))
    g.add(box(V(0, 0, 0), (0.004, 0.004, 0.02)), 3, M_at(0.0628 * math.cos(CYL), 0.0628 * math.sin(CYL), 0.1, rz=CYL))
    mkobj(nm('flywheel'), g, ['blackMetal', 'darkSteel', 'steel', 'ceramic'], rot, sharp=45)


def build_stator():
    P = part('stator')
    h = empty('stator_hub', P, loc=CC)
    g = Geo()   # 0 darkSteel, 1 copper, 2 gloss
    g.add(shape_geo(ring_holes(0.027, 0.017, seg=40), 0.016, M=T(0, 0, 0.088)), 0)
    for k in range(12):
        a = k / 12 * 2 * PI
        g.add(box(V(0, 0, 0), (0.021, 0.008, 0.016)), 0, M_at(0.037 * math.cos(a), 0.037 * math.sin(a), 0.096, rz=a))
        g.add(rbox(V(0, 0, 0), (0.013, 0.014, 0.019), 0.003), 1, M_at(0.035 * math.cos(a), 0.035 * math.sin(a), 0.096, rz=a))
    g.add(rbox(V(0.068 * math.cos(1.7), 0.068 * math.sin(1.7), 0.096), (0.014, 0.01, 0.016), 0.003), 2)
    mkobj(nm('stator'), g, ['darkSteel', 'copper', 'gloss'], h)
    mkobj(nm('stator', 'wire'), tube([V(CC.x + 0.02, CC.y + 0.03, 0.096), V(CC.x + 0.05, CC.y + 0.075, 0.09), V(-0.17, 0.395, 0.07)], 0.005, samples=16, radial=6), ['wire'], P)


def build_cooling_fan():
    P = part('cooling_fan')
    rot = anim_empty('cooling_fan', 'fan', P, loc=CC)
    g = Geo()   # 0 fanPlastic, 1 steel
    g.add(zcyl(0.03, 0.02, 26), 0, T(0, 0, 0.136))
    g.add(tube_wall(0.074, 0.071, 0.126, 0.146, 56), 0)
    for k in range(12):
        a = k / 12 * 2 * PI
        g.add(box(V(0, 0, 0), (0.046, 0.003, 0.018)), 0, Rz(a) @ M_at(0.052, 0, 0.136, rx=0.55))
    for k in range(4):
        a = k / 4 * 2 * PI + 0.4
        g.add(zcyl(0.005, 0.006, 10), 1, T(0.022 * math.cos(a), 0.022 * math.sin(a), 0.147))
    mkobj(nm('cooling_fan'), g, ['fanPlastic', 'steel'], rot)


def build_shroud():
    P = part('shroud')
    h = empty('shroud_hub', P, loc=CC)
    g = Geo()   # 0 plastic, 1 plasticSolid, 2 steel
    # 進風口：外圈喇叭口、裡面一圈彎曲的導風葉片，中間圓蓋
    g.add(lathe([(.0870, .085), (.0960, .085), (.0990, .110), (.1010, .150), (.1000, .1600), (.0960, .1640), (.0905, .1635), (.0850, .1570), (.0820, .1470), (.0835, .1400), (.0870, .1360)], V(0, 0, 0), Z_AX, 72, closed_profile=True), 0)
    N = 26
    for k in range(N):
        a0 = 2 * PI * k / N
        rows = []
        for i in range(9):
            t = i / 8
            r = lerp(.0300, .0845, t)
            a = a0 + .55 * t ** 1.3
            zf = .1565 - .006 * math.sin(PI * t)
            q = V(-math.sin(a), math.cos(a), 0)
            c = V(r * math.cos(a), r * math.sin(a), 0)
            rows.append([c + q * .0011 + V(0, 0, zf), c - q * .0011 + V(0, 0, zf), c - q * .0011 + q * -.0035 + V(0, 0, zf - .013), c + q * .0011 + q * -.0035 + V(0, 0, zf - .013)])
        g.add(loft(rows, cap0=True, cap1=True), 1)
    for r in (.0500, .0675):
        g.add(torus(V(0, 0, .1535), r, .0016, Z_AX, seg=64, tseg=6), 1)
    g.add(lathe([(.0001, .1640), (.0180, .1632), (.0285, .1600), (.0325, .1540), (.0320, .1440), (.0290, .1440)], V(0, 0, 0), Z_AX, 48), 0)
    for k in range(3):
        a = k / 3 * 2 * PI + .5
        x, y = .1035 * math.cos(a), .1035 * math.sin(a)
        g.add(zcyl(.0095, .022, 20), 0, T(x, y, .148))
        g.add(zcyl(.0055, .006, 16), 2, T(x, y, .1605))
        g.add(zhex(.0040, .0065), 1, T(x, y, .1608))
    mkobj(nm('shroud', 'fan'), g, ['plastic', 'plasticSolid', 'steel'], h, sharp=42)
    g = Geo()   # 0 plasticSolid, 1 steel
    g.add(rbox(V(0.125, 0, 0.01), (0.155, 0.155, 0.165), 0.03, segs=4), 0, ENG)
    g.add(rbox(V(0.125, 0, 0.01), (0.159, 0.006, 0.169), 0.003), 0, ENG)              # 上下兩片的接縫凸緣
    for x in (0.075, 0.105, 0.135, 0.165):
        g.add(rbox(V(x, 0.076, 0.01), (0.005, 0.008, 0.110), 0.002), 0, ENG)
    g.add(rbox(V(-0.185, 0.28, 0.115), (0.13, 0.16, 0.09), 0.03, segs=4), 0)
    for (x, y, z) in ((0.08, 0.075, 0.07), (0.17, 0.075, 0.07), (0.08, -0.075, 0.07), (0.17, -0.075, 0.07)):
        g.add(ycyl(0.0075, 0.0075, 0.003, 16), 1, ENG @ T(x, y + math.copysign(0.003, y), z))
        g.add(yhex(0.0095, 0.006), 1, ENG @ T(x, y + math.copysign(0.006, y), z))
    mkobj(nm('shroud'), g, ['plasticSolid', 'steel'], P, sharp=45)


def plug_frame():
    base = eng(0.172, 0.012, 0.05)
    d = Rz(CYL).to_3x3() @ V(0, 0.3, 1).normalized()
    return base, d


def build_spark_plug():
    P = part('spark_plug')
    base, d = plug_frame()
    M = T(base) @ rot_to(Y_AX, d)
    g = Geo()   # 0 steel, 1 zinc, 2 ceramic
    g.add(ycyl(0.005, 0.005, 0.019, 14), 0, M @ T(0, 0.0095, 0))
    g.add(yhex(0.016, 0.009), 1, M @ T(0, 0.0235, 0))
    g.add(lathe([(0.0001, 0.028), (0.0065, 0.028), (0.0062, 0.036), (0.0055, 0.046), (0.0058, 0.049), (0.0042, 0.052), (0.0001, 0.052)], V(0, 0, 0), Y_AX, 20, closed_profile=True), 2, M)
    g.add(ycyl(0.0022, 0.0022, 0.008, 10), 0, M @ T(0, 0.056, 0))
    mkobj(nm('spark_plug'), g, ['steel', 'zinc', 'ceramic'], P)


def build_dipstick():
    P = part('dipstick')
    g = Geo()
    g.add(ycyl(0.012, 0.012, 0.014, 20), 0, T(-0.19, 0.404, 0.065))
    g.add(rbox(V(-0.19, 0.416, 0.065), (0.03, 0.012, 0.007), 0.003), 0)
    mkobj(nm('dipstick'), g, ['yellowCap'], P)


def build_oil_drain():
    P = part('oil_drain')
    g = Geo()
    g.add(yhex(0.017, 0.008), 0, T(-0.265, 0.163, 0.03))
    g.add(ycyl(0.011, 0.011, 0.002, 18), 1, T(-0.265, 0.168, 0.03))
    mkobj(nm('oil_drain'), g, ['steel', 'copper'], P)


def build_starter_motor():
    P = part('starter_motor')
    g = Geo()   # 0 gloss, 1 alu, 2 redCap
    g.add(zcyl(0.028, 0.09, 28), 0, T(-0.215, 0.426, -0.025))
    g.add(zcyl(0.024, 0.01, 28), 1, T(-0.215, 0.426, -0.074))
    g.add(rbox(V(-0.215, 0.41, 0.024), (0.07, 0.02, 0.012), 0.004), 1)
    g.add(ycyl(0.006, 0.006, 0.014, 12), 2, T(-0.215, 0.458, -0.04))
    mkobj(nm('starter_motor'), g, ['gloss', 'alu', 'redCap'], P)


BUILDERS = [build_crankcase_l, build_crankcase_r, build_crankshaft, build_piston, build_cylinder, build_cyl_head, build_valves,
            build_head_cover, build_camshaft, build_cam_sprocket, build_tensioner, build_flywheel, build_stator, build_cooling_fan,
            build_shroud, build_spark_plug, build_dipstick, build_oil_drain, build_starter_motor]
