# -*- coding: utf-8 -*-
"""燃油、進排氣與電系：排氣管、空濾、節流閥、進氣歧管、噴油嘴、油箱、汽油泵、電瓶、ECU、整流器、考耳、喇叭、主線組。"""
from cylib import *
from parts_engine import plug_frame


def build_muffler():
    P = part('muffler')
    port = eng(0.183, -0.07, 0)
    g = Geo()   # 0 darkSteel, 1 steel, 2 wire, 3 plastic, 4 chrome
    g.add(tube([port, V(-0.052, 0.178, 0.012), V(-0.060, 0.142, 0.055), V(-0.095, 0.136, 0.115), V(-0.160, 0.158, 0.168), V(-0.250, 0.186, 0.198), V(-0.340, 0.214, 0.205), V(-0.430, 0.258, 0.206), V(-0.530, 0.312, 0.206)], 0.0170, samples=130, radial=20), 0)
    g.add(rbox(V(port.x, port.y - 0.004, 0), (0.05, 0.008, 0.05), 0.004), 1)
    for s in (-1, 1):
        g.add(yhex(0.012, 0.007), 1, T(port.x, port.y - 0.01, s * 0.019))
    g.add(yhex(0.014, 0.01), 1, M_at(-0.047, 0.2, 0.025, 0.4, 0, 1.2))
    g.add(tube([V(-0.04, 0.205, 0.035), V(-0.03, 0.24, 0.07), V(-0.06, 0.3, 0.1)], 0.003, samples=20, radial=6), 2)
    # 筒身：量自型錄照，往後上揚約 17 度
    P0, P1 = V(-0.520, 0.310, 0.205), V(-0.938, 0.437, 0.205)
    d = (P1 - P0).normalized()
    up = V(0, 0, 1).cross(d).normalized()
    if up.y < 0:
        up = -up
    out = V(0, 0, 1)
    BODY = [(0.0, .020, .020, 2.0), (.03, .040, .036, 2.2), (.09, .060, .048, 2.6), (.20, .068, .051, 2.9), (.55, .070, .052, 3.0), (.90, .066, .051, 3.0), (.97, .058, .046, 2.9), (1.0, .046, .038, 2.8)]
    bc = [[r[k] for r in BODY] for k in range(4)]

    def at(u):
        for i in range(len(BODY) - 1):
            if u <= BODY[i + 1][0]:
                f = i + (u - BODY[i][0]) / (BODY[i + 1][0] - BODY[i][0])
                return [cr(bc[k], f) for k in (1, 2, 3)]
        return BODY[-1][1:]
    rings = []
    for i in range(41):
        u = i / 40
        h, w, e = at(u)
        c = P0.lerp(P1, u)
        rings.append([c + up * (h * sp(math.sin(2 * PI * j / 48), 2 / e)) + out * (w * sp(math.cos(2 * PI * j / 48), 2 / e)) for j in range(48)])
    g.add(loft(rings, cap0=True, cap1=True), 0)
    for u in (.10, .93):                                              # 捲邊
        h, w, e = at(u)
        c = P0.lerp(P1, u)
        g.add(loft([[c + d * dx + up * ((h + r) * sp(math.sin(2 * PI * j / 48), 2 / e)) + out * ((w + r) * sp(math.cos(2 * PI * j / 48), 2 / e)) for j in range(48)] for dx, r in ((-.004, 0), (-.003, .0022), (.003, .0022), (.004, 0))]), 0)
    mkobj(nm('muffler'), g, ['darkSteel', 'steel', 'wire', 'plastic', 'chrome'], P, sharp=42)

    # 方型護蓋：後段大片、前段一小片往排氣管收尖，中間有接縫
    def cover(u, a, grow=0.0):
        """a：-1（內下）到 1（內上），外側是一大片平面、上下有折角"""
        c = P0.lerp(P1, u)
        k = smooth_((u + .34) / .42)
        h = lerp(.026, .0835, k) + grow
        w = lerp(.030, .0600, k) + grow
        t = a * deg(104)
        ca, sa = math.cos(t), math.sin(t)
        lower = .86 if sa < 0 else 1.0                                 # 下緣往內收一點
        return c + up * (h * lower * sp(sa, .46)) + out * (w * sp(ca, .46))
    sh = Geo()
    for u0, u1, n in ((.352, .985, 26), (-.20, .340, 24)):
        sh.add(loft([[cover(lerp(u0, u1, i / n) + .045 * (0 if u0 > 0 and i == n else 0), -1 + 2 * j / 40) for j in range(41)] for i in range(n + 1)], closed=False))
    mkobj(nm('muffler', 'shield'), sh, ['plastic'], P, mods=[('solid', 0.0032, 0.0), ('bevel', 0.0010, 2, 40)], sharp=45)
    # 尾端端蓋
    g = Geo()   # 0 plasticSolid, 1 chrome, 2 darkSteel, 3 steel, 4 gloss
    rim = [cover(.985, -1 + 2 * j / 40) for j in range(41)]
    c = P0.lerp(P1, .985)
    g.add(loft([rim, [c + (p - c) * .86 + d * .012 for p in rim], [c + (p - c) * .55 + d * .015 for p in rim]], closed=True), 0)
    ex = P1 + up * -.012 + out * .004
    g.add(cyl(ex + d * -.03, ex + d * .018, .0175, seg=32), 2)
    g.add(lathe([(.0145, -.020), (.0145, .0195), (.0165, .0210), (.0185, .0195), (.0185, .006)], ex, d, 36), 1)
    g.add(lathe([(.0185, .008), (.0250, .009), (.0265, .005), (.0265, 0)], ex, d, 36), 4)
    for u, a in ((.86, -.10), (.50, -.06), (.12, -.05)):                # 三顆護蓋螺絲
        p = cover(u, a)
        n = out
        g.add(lathe([(.0125, .0018), (.0112, .0024), (.0092, .0012), (.0086, -.004)], p, n, 28), 4)
        g.add(cylc(p + n * .0008, n, .0050, .0064, seg=20), 3)
        g.add(cylc(p + n * .0034, n, .0012, .0034, seg=6), 2)
    g.add(rbox(V(-0.665, 0.300, 0.135), (0.060, 0.034, 0.060), 0.006), 2)
    mkobj(nm('muffler', 'tip'), g, ['plasticSolid', 'chrome', 'darkSteel', 'steel', 'gloss'], P, sharp=42)
    anim_empty('muffler', 'exhaustTip', P, loc=ex + d * 0.024, dir='%.6f,%.6f,%.6f' % tuple(d))


def smooth_(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def build_air_cleaner():
    P = part('air_cleaner')
    g = Geo()   # 0 plasticSolid, 1 gloss, 2 steel, 3 rubber
    g.add(rbox(V(-0.430, 0.467, -0.145), (0.23, 0.13, 0.094), 0.02), 0)
    g.add(rbox(V(-0.430, 0.467, -0.193), (0.212, 0.115, 0.010), 0.01), 1)
    for k in range(5):
        g.add(rbox(V(-0.512 + k * 0.041, 0.467, -0.1985), (0.008, 0.08, 0.003), 0.001), 1)
    for (x, y) in ((-0.522, 0.513), (-0.430, 0.516), (-0.338, 0.513), (-0.522, 0.420), (-0.430, 0.418), (-0.338, 0.420)):
        g.add(zcyl(0.005, 0.004, 12), 2, T(x, y, -0.199))
    g.add(tube([V(-0.330, 0.515, -0.140), V(-0.300, 0.555, -0.132), V(-0.255, 0.585, -0.118)], 0.018, samples=24, radial=14), 0)
    g.add(tube([V(-0.325, 0.460, -0.112), V(-0.235, 0.450, -0.068), V(-0.162, 0.437, -0.005)], 0.02, samples=24, radial=14), 3)
    mkobj(nm('air_cleaner'), g, ['plasticSolid', 'gloss', 'steel', 'rubber'], P, sharp=50)


def build_throttle_body():
    P = part('throttle_body')
    g = Geo()   # 0 cast, 1 alu, 2 gloss, 3 hose
    g.add(cyl(V(-0.105, 0.437, 0), V(-0.16, 0.437, 0), 0.021, seg=28), 0)
    g.add(ycyl(0.017, 0.017, 0.006, 22), 1, M_at(-0.13, 0.44, 0.026, rx=PI / 2))
    g.add(rbox(V(-0.13, 0.44, -0.027), (0.03, 0.03, 0.012), 0.004), 2)
    g.add(tube([V(-0.13, 0.456, 0.03), V(-0.08, 0.4, 0.08), V(0.0, 0.3, 0.1), V(0.2, 0.235, 0.1), V(0.41, 0.3, 0.07), V(0.45, 0.5, 0.05), V(0.41, 0.70, 0.05), V(0.335, 0.87, 0.045)], 0.004, samples=96, radial=6), 3)
    mkobj(nm('throttle_body'), g, ['cast', 'alu', 'gloss', 'hose'], P)


def build_intake_manifold():
    P = part('intake_manifold')
    port = eng(0.183, 0.07, 0)
    g = Geo()   # 0 cast, 1 steel
    g.add(tube([eng(0.183, 0.066, 0), V(port.x + 0.001, 0.405, 0), V(-0.09, 0.428, 0), V(-0.105, 0.437, 0)], 0.018, samples=40, radial=16), 0)
    g.add(rbox(V(0, 0, 0), (0.04, 0.008, 0.05), 0.004), 0, M_at(port.x, port.y + 0.002, 0, rz=CYL))
    for s in (-1, 1):
        g.add(ycyl(0.005, 0.005, 0.006, 6), 1, T(port.x, port.y + 0.008, s * 0.018))
    mkobj(nm('intake_manifold'), g, ['cast', 'steel'], P)


def build_injector():
    P = part('injector')
    g = Geo()   # 0 gloss, 1 grey, 2 steel, 3 hose
    g.add(cyl(V(-0.066, 0.448, 0.022), V(-0.077, 0.41, 0.008), 0.0075, seg=16), 0)
    g.add(rbox(V(-0.064, 0.455, 0.024), (0.016, 0.014, 0.022), 0.003), 1)
    g.add(yhex(0.01, 0.006), 2, T(-0.07, 0.43, 0.024))
    g.add(tube([V(-0.063, 0.458, 0.03), V(-0.052, 0.440, 0.055), V(-0.030, 0.385, 0.075), V(0.030, 0.336, 0.080), V(0.14, 0.328, 0.070), V(0.22, 0.330, 0.055), V(0.29, 0.325, 0.045)], 0.005, samples=72, radial=8), 3)
    mkobj(nm('injector'), g, ['gloss', 'grey', 'steel', 'hose'], P)


def build_fuel_tank():
    P = part('fuel_tank')
    g = Geo()   # 0 grey, 1 chrome
    g.add(rbox(V(0.215, 0.250, 0), (0.30, 0.13, 0.20), 0.03, segs=4), 0)
    g.add(rbox(V(0.215, 0.250, 0), (0.308, 0.008, 0.208), 0.004), 0)
    g.add(tube([V(0.085, 0.300, 0), V(0.020, 0.335, 0), V(-0.045, 0.400, 0), V(-0.075, 0.460, 0)], 0.018, samples=24, radial=16), 0)
    Mc, _ = M_place(V(-0.074, 0.456, 0), V(-0.084, 0.480, 0))
    g.add(ycyl(0.026, 0.026, 0.014, 28), 1, Mc)
    for (x, z) in ((0.1, 0.09), (0.1, -0.09), (0.335, 0.09), (0.335, -0.09)):
        g.add(rbox(V(x, 0.3, z), (0.03, 0.006, 0.03), 0.002), 0)
    mkobj(nm('fuel_tank'), g, ['grey', 'chrome'], P, sharp=50)


def build_fuel_pump():
    P = part('fuel_pump')
    g = Geo()   # 0 gloss, 1 grey, 2 steel
    g.add(ycyl(0.036, 0.036, 0.006, 32), 0, T(0.3, 0.308, 0.03))
    g.add(rbox(V(0.3, 0.318, 0.012), (0.022, 0.014, 0.02), 0.004), 1)
    g.add(ycyl(0.005, 0.005, 0.016, 12), 2, T(0.29, 0.318, 0.045))
    g.add(ycyl(0.02, 0.02, 0.09, 22), 1, T(0.3, 0.26, 0.03))
    for k in range(4):
        a = k / 4 * 2 * PI + 0.4
        g.add(yhex(0.007, 0.004), 2, T(0.3 + 0.03 * math.cos(a), 0.313, 0.03 + 0.03 * math.sin(a)))
    mkobj(nm('fuel_pump'), g, ['gloss', 'grey', 'steel'], P)


def build_battery():
    P = part('battery')
    g = Geo()   # 0 gloss, 1 yellowCap, 2 redCap, 3 wireRed
    g.add(rbox(V(-0.668, 0.717, 0), (0.07, 0.105, 0.113), 0.004), 0)
    for s in (-1, 1):
        g.add(box(V(-0.668, 0.722, s * 0.057), (0.05, 0.06, 0.001)), 1)
    g.add(rbox(V(-0.668, 0.775, 0.04), (0.014, 0.012, 0.016), 0.003), 2)
    g.add(tube([V(-0.668, 0.782, 0.04), V(-0.648, 0.797, 0.07), V(-0.608, 0.752, 0.09), V(-0.598, 0.737, 0.095)], 0.005, samples=30, radial=8), 3)
    g.add(rbox(V(-0.593, 0.732, 0.1), (0.03, 0.025, 0.02), 0.004), 0)
    mkobj(nm('battery'), g, ['gloss', 'yellowCap', 'redCap', 'wireRed'], P)


def build_battery_neg():
    P = part('battery_neg')
    g = Geo()   # 0 gloss, 1 steel, 2 wire, 3 copper
    g.add(rbox(V(-0.668, 0.774, -0.04), (0.014, 0.01, 0.016), 0.003), 0)
    g.add(ycyl(0.004, 0.004, 0.006, 10), 1, T(-0.668, 0.782, -0.04))
    g.add(tube([V(-0.668, 0.782, -0.04), V(-0.648, 0.798, -0.07), V(-0.613, 0.752, -0.095), V(-0.598, 0.732, -0.105)], 0.005, samples=30, radial=8), 2)
    g.add(zcyl(0.008, 0.003, 14), 3, T(-0.596, 0.728, -0.106))
    mkobj(nm('battery_neg'), g, ['gloss', 'steel', 'wire', 'copper'], P)


def build_ecu():
    P = part('ecu')
    g = Geo()
    g.add(rbox(V(-0.752, 0.752, -0.035), (0.03, 0.075, 0.075), 0.004), 0)
    g.add(rbox(V(-0.752, 0.795, -0.035), (0.02, 0.018, 0.05), 0.004), 1)
    mkobj(nm('ecu'), g, ['gloss', 'grey'], P)


def build_regulator():
    P = part('regulator')
    g = Geo()   # 0 alu, 1 gloss
    g.add(rbox(V(-0.3, 0.5, 0.162), (0.06, 0.05, 0.012), 0.002), 0)
    for k in range(-2, 3):
        g.add(box(V(-0.3, 0.5 + k * 0.01, 0.172), (0.06, 0.004, 0.01)), 0)
    g.add(rbox(V(-0.26, 0.515, 0.158), (0.02, 0.018, 0.012), 0.003), 1)
    mkobj(nm('regulator'), g, ['alu', 'gloss'], P)


def build_ignition_coil():
    P = part('ignition_coil')
    g = Geo()   # 0 gloss, 1 steel, 2 rubber, 3 wire
    g.add(rbox(V(-0.1, 0.476, 0.125), (0.05, 0.035, 0.03), 0.006), 0)
    g.add(box(V(-0.13, 0.476, 0.125), (0.02, 0.006, 0.03)), 1)
    base, d = plug_frame()
    a, b = base + d * 0.042, base + d * 0.08
    g.add(cyl(a, b, 0.011, 0.0095, seg=18), 2)
    g.add(tube([V(-0.078, 0.476, 0.125), V(-0.06, 0.45, 0.12), b + d * 0.012, b], 0.0045, samples=30, radial=8), 3)
    mkobj(nm('ignition_coil'), g, ['gloss', 'steel', 'rubber', 'wire'], P)


def build_horn():
    P = part('horn')
    g = Geo()   # 0 gloss, 1 steel
    M = M_at(0.585, 0.590, 0.055, rz=-PI / 2 + 0.3)
    g.add(lathe([(0.0001, -0.011), (0.034, -0.011), (0.036, 0.004), (0.033, 0.011), (0.0001, 0.011)], V(0, 0, 0), Y_AX, 32, closed_profile=True), 0, M)
    g.add(ycyl(0.012, 0.012, 0.024, 16), 1, M_at(0.587, 0.590, 0.055, rz=-PI / 2 + 0.3))
    g.add(box(V(0, 0, 0), (0.1, 0.012, 0.004)), 1, M_at(0.527, 0.595, 0.03, ry=0.3))
    mkobj(nm('horn'), g, ['gloss', 'steel'], P)


def build_wire_harness():
    P = part('wire_harness')
    g = Geo()   # 0 wire, 1 lightGrey
    g.add(tube([V(0.36, 0.84, -0.05), V(0.44, 0.7, -0.035), V(0.47, 0.55, -0.035), V(0.44, 0.36, -0.05), V(0.36, 0.23, -0.08), V(0.15, 0.2, -0.1),
                V(-0.03, 0.24, -0.11), V(-0.12, 0.37, -0.11), V(-0.3, 0.52, -0.115), V(-0.52, 0.640, -0.11), V(-0.66, 0.690, -0.085), V(-0.775, 0.728, -0.03), V(-0.810, 0.748, 0)], 0.008, samples=160, radial=8), 0)
    for pts in ([V(-0.12, 0.37, -0.11), V(-0.12, 0.46, -0.02), V(-0.1, 0.47, 0.09), V(-0.1, 0.472, 0.108)],
                [V(-0.3, 0.52, -0.115), V(-0.3, 0.535, 0.0), V(-0.28, 0.52, 0.14), V(-0.265, 0.515, 0.152)],
                [V(-0.2, 0.44, -0.11), V(-0.21, 0.46, -0.06), V(-0.215, 0.458, -0.045)],
                [V(0.47, 0.55, -0.035), V(0.54, 0.57, 0.0), V(0.59, 0.566, 0.05)],
                [V(0.44, 0.7, -0.035), V(0.39, 0.76, 0.05), V(0.345, 0.79, 0.085)],
                [V(0.15, 0.2, -0.1), V(0.22, 0.29, 0.0), V(0.3, 0.318, 0.012)]):
        g.add(tube(pts, 0.005 if len(pts) == 4 and pts[0].x < 0 else 0.004, samples=len(pts) * 10, radial=6), 0)
    for p in (V(0.44, 0.7, -0.035), V(-0.3, 0.52, -0.115), V(-0.66, 0.690, -0.085)):
        g.add(rbox(p, (0.03, 0.02, 0.02), 0.004), 1)
    mkobj(nm('wire_harness'), g, ['wire', 'lightGrey'], P)


BUILDERS = [build_muffler, build_air_cleaner, build_throttle_body, build_intake_manifold, build_injector, build_fuel_tank,
            build_fuel_pump, build_battery, build_battery_neg, build_ecu, build_regulator, build_ignition_coil, build_horn,
            build_wire_harness]
