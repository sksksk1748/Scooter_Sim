# -*- coding: utf-8 -*-
"""傳動系統：傳動蓋、腳踩桿、前普利、普利盤、普利珠、離合器、碗公、齒輪箱、齒輪油螺絲。
（V 皮帶與正時鏈條會隨變速比變形，仍由遊戲程式即時產生。）"""
from cylib import *

CAP = (CC.x, CC.y, 0.114, -0.6, 0.255, 0.104)


def cap(d=0.0, na=40, nb=36, nl=12):
    """傳動蓋外框往內縮 d"""
    return capsule_pts(CAP[0], CAP[1], CAP[2] - d, CAP[3], CAP[4], CAP[5] - d, na, nb, nl)


def build_cvt_cover():
    P = part('cvt_cover')
    # 外殼：圓弧肩部往外鼓，最外面是平面
    rings = []
    N = 10
    for k in range(N + 1):
        t = k / N * (PI / 2)
        z = -0.14 - 0.032 * math.sin(t)
        d = 0.014 * (1 - math.cos(t))
        rings.append([V(x, y, z) for (x, y) in cap(d)])
    g = Geo()   # 0 blackMetal, 1 steel, 2 alu, 3 plastic
    g.add(loft(rings, closed=True, cap1=True), 0)
    g.add(ring_extrude(cap(-0.0005), cap(0.004), -0.14, -0.136), 0)
    g.add(ring_extrude(cap(0.024), cap(0.032), -0.176, -0.1715), 0)
    for (x, y) in resample_closed(cap(0.008), 10):
        g.add(zhex(0.009, 0.005), 1, T(x, y, -0.171))
    g.add(zcyl(0.018, 0.012, 24), 0, T(-0.43, 0.27, -0.178))
    g.add(extrude(capsule_pts(-0.3, 0.3, 0.022, -0.2, 0.29, 0.02), -0.1745, -0.1715), 2)
    g.add(tube([V(-0.235, 0.372, -0.165), V(-0.215, 0.42, -0.17), V(-0.18, 0.455, -0.16), V(-0.14, 0.47, -0.15)], 0.017, samples=24, radial=14), 3)
    mkobj(nm('cvt_cover'), g, ['blackMetal', 'steel', 'alu', 'plastic'], P, sharp=40)


def build_kick_lever():
    P = part('kick_lever')
    g = Geo()   # 0 alu, 1 rubber
    g.add(zcyl(0.013, 0.02, 18), 0, T(-0.43, 0.27, -0.186))
    g.add(rbox(V(0, 0, 0), (0.11, 0.018, 0.012), 0.005), 0, M_at(-0.38, 0.29, -0.192, rz=0.38))
    g.add(rbox(V(-0.325, 0.312, -0.205), (0.04, 0.022, 0.03), 0.006), 1)
    mkobj(nm('kick_lever'), g, ['alu', 'rubber'], P)


def solid_lathe(prof, seg=56):
    return lathe([(r, z) for r, z in prof], V(0, 0, 0), Z_AX, seg, closed_profile=True)


def build_drive_face():
    P = part('drive_face')
    rot = anim_empty('drive_face', 'driveFace', P, loc=CC)
    g = Geo()   # 0 alu, 1 steel
    g.add(solid_lathe([(0.013, -0.1035), (0.058, -0.11), (0.058, -0.114), (0.013, -0.114)]), 0)
    for k in range(12):
        a = k / 12 * 2 * PI
        g.add(rbox(V(0, 0, 0), (0.036, 0.004, 0.008), 0.0015), 0, M_at(0.038 * math.cos(a), 0.038 * math.sin(a), -0.118, rz=a + 0.25))
    g.add(zhex(0.017, 0.008), 1, T(0, 0, -0.124))
    mkobj(nm('drive_face'), g, ['alu', 'steel'], rot, sharp=45)


def build_variator():
    P = part('variator')
    rot = anim_empty('variator', 'variator', P, loc=CC)
    g = Geo()
    g.add(solid_lathe([(0.013, -0.0965), (0.056, -0.0905), (0.056, -0.086), (0.05, -0.0785), (0.016, -0.078)]), 0)
    for k in range(6):
        a = k / 6 * 2 * PI + PI / 6
        g.add(box(V(0, 0, 0), (0.03, 0.004, 0.006)), 0, M_at(0.034 * math.cos(a), 0.034 * math.sin(a), -0.0795, rz=a))
    g.add(zcyl(0.014, 0.02, 18), 1, T(0, 0, -0.09))
    mkobj(nm('variator'), g, ['alu', 'steel'], rot, sharp=45)


def build_rollers():
    P = part('rollers')
    rot = anim_empty('rollers', 'rollers', P, loc=CC)
    g = Geo()
    prof = [(0.0001, -0.006), (0.0078, -0.006), (0.0085, -0.0052), (0.0085, 0.0052), (0.0078, 0.006), (0.0001, 0.006)]
    for k in range(6):
        a = k / 6 * 2 * PI
        g.add(lathe(prof, V(0, 0, 0), Y_AX, 18, closed_profile=True), 0, M_at(0.034 * math.cos(a), 0.034 * math.sin(a), -0.083, rz=a))
    mkobj(nm('rollers'), g, ['roller'], rot)


def build_clutch_assy():
    P = part('clutch_assy')
    rot = anim_empty('clutch_assy', 'clutch', P, loc=CL)
    g = Geo()   # 0 alu, 1 steel, 2 pad
    g.add(solid_lathe([(0.02, -0.0965), (0.063, -0.0905), (0.063, -0.087), (0.02, -0.085)]), 0)
    g.add(solid_lathe([(0.02, -0.1035), (0.063, -0.1095), (0.063, -0.113), (0.02, -0.114)]), 0)
    g.add(zcyl(0.016, 0.05, 18), 1, T(0, 0, -0.1))
    g.add(helix(0.027, 0.011, 2.6, 0.0028, per_turn=20), 1, T(0, 0, -0.113) @ Rx(-PI / 2))
    g.add(zcyl(0.05, 0.004, 40), 1, T(0, 0, -0.126))
    for k in range(3):
        a0 = k / 3 * 2 * PI + 0.12
        a1 = a0 + 2 * PI / 3 - 0.24
        shoe = arc_pts(0, 0, 0.061, a0, a1, 16) + list(reversed(arc_pts(0, 0, 0.046, a0, a1, 12)))
        g.add(shape_geo([shoe], 0.008, 0.0008, M=T(0, 0, -0.131)), 2)
        for t in (0.25, 0.75):
            a = lerp(a0, a1, t)
            g.add(zcyl(0.004, 0.012, 10), 1, T(0.04 * math.cos(a), 0.04 * math.sin(a), -0.127))
    mkobj(nm('clutch_assy'), g, ['alu', 'steel', 'pad'], rot, sharp=45)


def build_clutch_bell():
    P = part('clutch_bell')
    rot = anim_empty('clutch_bell', 'bell', P, loc=CL)
    g = Geo()   # 0 blackMetal, 1 darkSteel, 2 steel
    prof = [(0.0655, -0.118), (0.068, -0.118), (0.0688, -0.122), (0.0688, -0.134), (0.068, -0.14), (0.012, -0.14), (0.012, -0.137), (0.0655, -0.137)]
    g.add(solid_lathe(prof, 64), 0)
    for k in range(8):
        a = k / 8 * 2 * PI
        g.add(rbox(V(0, 0, 0), (0.04, 0.004, 0.004), 0.0015), 2, M_at(0.042 * math.cos(a), 0.042 * math.sin(a), -0.141, rz=a))
    g.add(zcyl(0.02, 0.006, 24), 1, T(0, 0, -0.141))
    g.add(zhex(0.014, 0.008), 2, T(0, 0, -0.144))
    mkobj(nm('clutch_bell'), g, ['blackMetal', 'darkSteel', 'steel'], rot, sharp=45)


def build_gear_case():
    P = part('gear_case')
    c_out = (CL.x, CL.y, 0.046, RA.x, RA.y, 0.06)
    c_in = (CL.x, CL.y, 0.04, RA.x, RA.y, 0.054)
    g = Geo()   # 0 case, 1 steel
    g.add(shape_geo([capsule_pts(*c_out)], 0.005, 0.002, M=T(0, 0, -0.049)), 0)
    g.add(ring_extrude(capsule_pts(*c_out), capsule_pts(*c_in), -0.072, -0.048), 0)
    def gear(x, y, r, t):
        g.add(shape_geo(gear_poly(r - 0.003, r, t, 0.006), 0.008, M=T(x, y, -0.064)), 1)
    gear(CL.x, CL.y, 0.022, 18)
    gear((CL.x + RA.x) / 2 + 0.01, (CL.y + RA.y) / 2 - 0.035, 0.03, 24)
    gear(RA.x, RA.y, 0.045, 36)
    g.add(zcyl(0.012, 0.075, 18), 1, T(RA.x, RA.y, -0.008))
    for (x, y) in resample_closed(capsule_pts(*c_in), 7):
        g.add(zhex(0.009, 0.004), 1, T(x, y, -0.042))
    mkobj(nm('gear_case'), g, ['case', 'steel'], P, sharp=45)


def build_gear_oil():
    P = part('gear_oil')
    g = Geo()
    g.add(yhex(0.012, 0.007), 0, T(-0.62, 0.183, -0.058))
    g.add(ycyl(0.008, 0.008, 0.002, 14), 1, T(-0.62, 0.188, -0.058))
    mkobj(nm('gear_oil'), g, ['steel', 'copper'], P)


BUILDERS = [build_cvt_cover, build_kick_lever, build_drive_face, build_variator, build_rollers, build_clutch_assy,
            build_clutch_bell, build_gear_case, build_gear_oil]
