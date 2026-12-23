# -*- coding: utf-8 -*-
"""外觀車殼：前面板、大燈、內箱、側殼、尾燈、坐墊、置物箱、腳踏板、側裙、土除、龍頭蓋、儀表、後照鏡。

座標怎麼來的：拿實車的正側面、右前方、正面三張照片一起解出相機位置，再把每條特徵線換算成
車體座標（公尺，原點在兩輪軸中間的地面）。各部位的控制點就是量到的位置，左右對稱只寫 +z 側。"""
from cylib import *

PANEL = 0.0028   # 車殼塑膠厚度
SIDES = (-1, 1)


def clamp01(t):
    return clamp(t, 0.0, 1.0)


def smooth01(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


# ---------------- 前面板：「<」字形車頭 ----------------
#  每列一個截面，由上到下；欄位：後緣、側面兩點、前稜線、轉進大燈／輪拱的內緣
APRON = Srf([
    [(.327, .903, .173), (.340, .908, .168), (.350, .912, .158), (.357, .914, .142), (.354, .922, .116)],
    [(.346, .861, .183), (.372, .868, .179), (.398, .876, .168), (.420, .881, .150), (.412, .888, .124)],
    [(.379, .806, .193), (.427, .816, .187), (.470, .826, .173), (.502, .829, .153), (.487, .823, .133)],
    [(.424, .757, .200), (.475, .768, .195), (.520, .779, .180), (.556, .784, .156), (.546, .771, .127)],
    [(.469, .712, .204), (.522, .722, .199), (.568, .732, .184), (.603, .738, .157), (.597, .722, .113)],
    [(.515, .675, .207), (.566, .684, .201), (.610, .692, .185), (.645, .690, .154), (.645, .678, .098)],
    [(.543, .648, .208), (.595, .650, .201), (.640, .653, .182), (.673, .646, .148), (.685, .637, .083)],
    [(.546, .628, .208), (.598, .624, .200), (.645, .617, .180), (.680, .606, .146), (.678, .598, .126)],
    [(.527, .591, .207), (.565, .583, .200), (.600, .575, .184), (.626, .566, .158), (.622, .556, .138)],
    [(.471, .525, .203), (.510, .517, .198), (.545, .511, .184), (.574, .506, .158), (.569, .497, .138)],
    [(.398, .430, .205), (.437, .425, .200), (.473, .421, .183), (.502, .420, .154), (.496, .412, .134)],
    [(.342, .363, .212), (.380, .354, .205), (.415, .345, .183), (.440, .340, .150), (.434, .333, .130)],
    [(.322, .312, .218), (.358, .300, .205), (.388, .290, .175), (.409, .286, .140), (.403, .281, .120)],
    [(.334, .258, .208), (.359, .250, .188), (.382, .242, .158), (.397, .236, .128), (.391, .232, .108)],
    [(.352, .207, .185), (.368, .204, .160), (.384, .200, .132), (.394, .197, .108), (.388, .195, .090)],
], inside=lambda p: V(p.x - 0.16, p.y, 0.0))


# 側面那道斜縫（內嵌位置燈）：從鼻尖兩側往後上方收尖
def slot0(a):
    return lerp(5.66, 6.08, clamp01((a - 1.3) / 1.6))


def slot1(a):
    return slot0(a) + 0.46 * math.sin(PI * clamp01((a - 1.3) / 2.95)) ** 0.8


# 大燈上方的中央飾板：上緣平、往下收成 V 字
PANEL_C = [(.361, .934, 0), (.408, .912, 0), (.452, .887, 0), (.502, .855, 0), (.552, .818, 0), (.584, .791, 0), (.613, .760, 0)]
PANEL_E = [(.355, .923, .113), (.384, .905, .117), (.412, .887, .121), (.440, .866, .126), (.466, .845, .130), (.487, .826, .132), (.503, .808, .1345)]


def panel_rows():
    rows = []
    for j in range(7):
        t = j / 6
        c, e = V(*PANEL_C[j]), V(*PANEL_E[j])
        row = []
        for i in range(-6, 7):
            x = i / 6
            k = abs(x) ** lerp(2.0, 1.12, t ** 2)          # 上緣是圓弧，下緣是直邊的 V
            row.append((lerp(c.x, e.x, k), lerp(c.y, e.y, k), e.z * x))
        rows.append(row)
    return rows


HPANEL = Srf(panel_rows(), inside=lambda p: V(p.x - 0.1, p.y - 0.12, 0.0))


def vent0(a):
    """V 形進氣口的上緣（a：0..12，中心 6）"""
    x = abs(a - 6) / 6
    return lerp(3.02, 0.95, clamp01(x / 0.52))


def vent1(a):
    x = abs(a - 6) / 6
    return vent0(a) + 0.80 * (1 - clamp01(x / 0.52) ** 5)


# 鼻尖下唇：上緣（接大燈下方透明片）、鼻稜、下緣、往後收
def beak_rows():
    half = [
        [(.722, .587, 0), (.725, .575, 0), (.715, .562, 0), (.690, .560, 0)],
        [(.7145, .592, .040), (.717, .580, .040), (.708, .5685, .040), (.684, .566, .040)],
        [(.698, .611, .083), (.7025, .600, .084), (.695, .586, .084), (.672, .581, .084)],
        [(.6865, .619, .117), (.692, .613, .119), (.686, .599, .118), (.662, .591, .116)],
        [(.6675, .6165, .1425), (.6715, .6110, .1445), (.6695, .6030, .1435), (.648, .594, .136)],
    ]
    cols = [[(x, y, -z) for x, y, z in h] for h in reversed(half[1:])] + half
    return [[c[k] for c in cols] for k in range(4)]


BEAK = Srf(beak_rows(), inside=lambda p: V(p.x - 0.1, p.y - 0.01, p.z * 0.6))


def build_front_apron():
    P = part('front_apron')
    shell = Geo()
    for s in SIDES:
        shell.add(APRON.skin(26, 48, b1=slot0, s=s))
        shell.add(APRON.skin(26, 60, b0=slot1, s=s))
        edge = APRON.grid(1, 80, a1=0.001, s=s)
        shell.add(strip([r[0] for r in edge], [r[0] + V(0.006, 0, -s * 0.022) for r in edge], 2))     # 後緣內折
    mkobj(nm('front_apron', 'shell'), shell, ['paint'], P, mods=[('solid', PANEL, 0.0)], sharp=48)
    # 中央飾板（獨立一片，和側板之間留一條縫）
    pan = Geo()
    pan.add(HPANEL.skin(48, 14, a0=.12, a1=11.88, b0=0.0, b1=vent0), 0)
    pan.add(HPANEL.skin(48, 22, a0=.12, a1=11.88, b0=vent1, b1=5.97), 0)
    mkobj(nm('front_apron', 'panel'), pan, ['paint'], P, mods=[('solid', PANEL, 0.0)], sharp=48)
    beak = Geo()
    beak.add(BEAK.skin(48, 14))
    mkobj(nm('front_apron', 'beak'), beak, ['paint'], P, mods=[('solid', PANEL, 0.0)], sharp=48)
    trim = Geo()   # 0 plasticSolid, 1 gloss, 2 chrome, 3 lightGrey
    for s in SIDES:
        trim.add(APRON.slot(30, 1.3, 4.0, slot0, slot1, 0.013, s=s), 0)
        # 縫裡的位置燈條
        trim.add(APRON.skin(18, 3, a0=2.2, a1=3.75, b0=lambda a: lerp(slot0(a), slot1(a), .36), b1=lambda a: lerp(slot0(a), slot1(a), .70), off=-0.0095, s=s), 3)
    trim.add(HPANEL.slot(48, 2.9, 9.1, vent0, vent1, 0.011), 0)
    bp, bn = HPANEL.pt(6, 3.98), HPANEL.n(6, 3.98)
    trim.add(disc_at(bp, bn, 0.0185, 0.0024, 32), 1)
    trim.add(torus(bp + bn * 0.0026, 0.0168, 0.0016, bn, seg=40, tseg=8), 2)
    trim.add(disc_at(bp, bn, 0.0125, 0.0032, 32, 0.001), 2)
    mkobj(nm('front_apron', 'trim'), trim, ['plasticSolid', 'gloss', 'chrome', 'lightGrey'], P, sharp=40)
    # 鼻子底下的黑色內襯，擋住輪拱上方
    under = Srf([
        [(.655, .594, -.139), (.672, .581, -.084), (.690, .560, 0), (.672, .581, .084), (.655, .594, .139)],
        [(.612, .560, -.134), (.622, .556, -.084), (.632, .548, 0), (.622, .556, .084), (.612, .560, .134)],
        [(.560, .500, -.134), (.560, .515, -.084), (.560, .520, 0), (.560, .515, .084), (.560, .500, .134)],
        [(.490, .415, -.130), (.485, .432, -.084), (.480, .440, 0), (.485, .432, .084), (.490, .415, .130)],
        [(.428, .333, -.126), (.418, .345, -.084), (.410, .350, 0), (.418, .345, .084), (.428, .333, .126)],
        [(.395, .245, -.108), (.385, .250, -.07), (.378, .252, 0), (.385, .250, .07), (.395, .245, .108)],
    ])
    mkobj(nm('front_apron', 'chin'), under.skin(20, 30), ['plastic'], P, mods=[('solid', 0.0024, 0.0)])


# ---------------- 大燈 ----------------
#  鏡片外框：下緣 U 形、上緣 V 形，中央往前鼓
def lensPt(x, v):
    ax = abs(x)
    k = ax ** 2.2
    bot = V(.7155 - .0305 * k, .622 + .0145 * k, .0815 * x)
    m = max(0.0, math.sqrt(ax * ax + 0.0025) - 0.05)            # V 尖端略圓
    top = V(.6115 - .1085 * m, .7585 + .0485 * m, .1335 * x)
    w = 4 * v * (1 - v)
    h = (0.006 + 0.022 * (1 - ax ** 2.6)) * w
    p = bot.lerp(top, v)
    return p + V(.80, .60, 0) * h


def lensN(x, v):
    e = 0.01
    da = lensPt(min(1, x + e), v) - lensPt(max(-1, x - e), v)
    db = lensPt(x, min(1, v + e)) - lensPt(x, max(0, v - e))
    n = da.cross(db).normalized()
    return n if n.x > 0 else -n


def lensGrid(x0, x1, v0, v1, nu, nv, off=0.0):
    call = lambda f, t: f(t) if callable(f) else f
    rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            x = lerp(x0, x1, i / nu)
            v = lerp(call(v0, x), call(v1, x), j / nv)
            o = off(x, v) if callable(off) else off
            row.append(lensPt(x, v) + lensN(x, v) * o)
        rows.append(row)
    return rows


BOWL_V = 0.41


def refDepth(x, v):
    """反射面深度：中央燈泡處最深，往外圍變淺"""
    r2 = (x / 0.62) ** 2 + ((v - BOWL_V) / 0.42) ** 2
    return 0.010 + 0.040 * math.exp(-r2 * 1.1)


def build_headlight():
    P = part('headlight')
    BX, V0, V1 = 0.865, 0.050, 0.950       # 黑框內緣
    g = Geo()   # 0 gloss, 1 reflector, 2 chrome, 3 grey
    # 黑框：四邊寬度不同，內側往下做一圈側壁
    for (x0, x1, v0, v1, nu, nv) in ((-1, 1, 0, V0, 48, 2), (-1, 1, V1, 1, 48, 2), (-1, -BX, V0, V1, 3, 24), (BX, 1, V0, V1, 3, 24)):
        g.add(loft(lensGrid(x0, x1, v0, v1, nu, nv, -0.0022), closed=False), 0)
    loop = [(lerp(-BX, BX, i / 40), V0) for i in range(40)] + [(BX, lerp(V0, V1, i / 20)) for i in range(20)] \
        + [(lerp(BX, -BX, i / 40), V1) for i in range(40)] + [(-BX, lerp(V1, V0, i / 20)) for i in range(20)]
    g.add(loft([[lensPt(x, v) + lensN(x, v) * o for x, v in loop] for o in (-0.0022, -0.012, -0.022)]), 2)
    # 後殼
    g.add(loft([[lensPt(x, v) + lensN(x, v) * -0.022 for x, v in loop], [lensPt(x * .8, lerp(BOWL_V, v, .8)) + V(-.055, -.012, 0) for x, v in loop],
                [lensPt(x * .45, lerp(BOWL_V, v, .5)) + V(-.075, -.016, 0) for x, v in loop]], cap1=True), 0)
    # 多切面反射板：一格一格的階梯鏡面，彼此有高低差（實車打光時一塊一塊亮）
    NX, NV = 11, 6
    for i in range(NX):
        for j in range(NV):
            x0, x1 = lerp(-BX, BX, i / NX), lerp(-BX, BX, (i + 1) / NX)
            v0, v1 = lerp(V0, V1, j / NV), lerp(V0, V1, (j + 1) / NV)
            xc, vc = (x0 + x1) / 2, (v0 + v1) / 2
            if (xc / 0.34) ** 2 + ((vc - BOWL_V) / 0.27) ** 2 < 0.62:
                continue                                          # 中央留給主反射碗
            dc = refDepth(xc, vc)
            tilt = 0.0035 * (1 if (i + j) % 2 else -1)

            def cell(x, v, x0=x0, x1=x1, v0=v0, v1=v1, dc=dc, tilt=tilt, xc=xc, vc=vc):
                a, b = (x - x0) / (x1 - x0) * 2 - 1, (v - v0) / (v1 - v0) * 2 - 1
                return -(dc + 0.6 * (refDepth(x, v) - dc) + tilt * a + 0.0022 * (1 - a * a) + 0.0012 * (1 - b * b))
            rows = lensGrid(x0 + .004, x1 - .004, v0 + .004, v1 - .004, 6, 6, cell)
            g.add(loft(rows, closed=False), 1)
            rim = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][-2::-1] + [r[0] for r in rows[-2:0:-1]]
            g.add(loft([rim, [p + V(-.011, -.004, 0) for p in rim]]), 1)
    # 主反射碗：帶直肋的拋物面
    pc, n = lensPt(0, BOWL_V), lensN(0, BOWL_V)
    ax = (n * 0.55 + V(0.9, 0.0, 0)).normalized()
    base = pc + n * -0.050
    prof = [(r, 0.034 * (r / 0.046) ** 2) for r in (0.0065, 0.013, 0.020, 0.027, 0.034, 0.040, 0.046)]
    bowl = lathe(prof, base, ax, 72)
    bv = [p + ax * (0.0007 * (1 if (k % 72) % 6 < 3 else -1) * (k // 72) / 6) if len(prof) * 72 <= len(bowl[0]) else p for k, p in enumerate(bowl[0])]
    g.add((bv, bowl[1], bowl[2]), 1)
    g.add(torus(base + ax * 0.0345, 0.0468, 0.0018, ax, seg=60, tseg=8), 2)
    # 燈泡座與遮光罩
    g.add(cylc(base + ax * 0.004, ax, 0.010, 0.0085, 0.0075, seg=24), 2)
    g.add(lathe([(0.0001, 0.0405), (0.0062, 0.0402), (0.0086, 0.0385), (0.0090, 0.0345), (0.0082, 0.0345)], base, ax, 28), 2)
    for a in (0.5, PI + 0.5):
        u, w = axis_frame(ax)
        d = u * math.cos(a) + w * math.sin(a)
        g.add(cyl(base + ax * 0.036 + d * 0.0085, base + ax * 0.012 + d * 0.0095, 0.0009, seg=8), 2)
    mkobj(nm('headlight', 'body'), g, ['gloss', 'reflector', 'chrome', 'grey'], P, sharp=32)
    # 導光條：沿 V 形上緣一道、底部一個 V
    guides = Geo()
    for s in SIDES:
        up = [lensPt(s * lerp(0.05, 0.86, i / 16), 0.885) + lensN(s * lerp(0.05, 0.86, i / 16), 0.885) * -0.007 for i in range(17)]
        lo = [lensPt(s * lerp(0.0, 0.80, i / 12), 0.10 + 0.17 * i / 12) + lensN(s * lerp(0, .8, i / 12), 0.10 + 0.17 * i / 12) * -0.008 for i in range(13)]
        guides.add(tube(up, 0.0030, samples=40, radial=8))
        guides.add(tube(lo, 0.0026, samples=32, radial=8))
    mkobj(nm('headlight', 'guide'), guides, ['lightGuide'], P)
    mkobj(nm('headlight', 'bulb'), Geo().add(cyl(base + ax * 0.012, base + ax * 0.031, 0.0052, 0.0048, seg=20)).add(sphere(base + ax * 0.031, 0.0048, 16, 10)), ['bulb'], P)
    # 鏡片，以及鼻尖上那片燻黑透明飾板
    mkobj(nm('headlight', 'lens'), loft(lensGrid(-1, 1, 0, 1, 44, 24), closed=False), ['lensClear'], P)
    low = BEAK.grid(40, 1, a0=1.05, a1=6.95)[0]
    lensLow = [lensPt(clamp(p.z / .0815, -1, 1), 0.0) for p in low]
    mid = [p.lerp(q, 0.5) + V(.006, .001, 0) for p, q in zip(low, lensLow)]
    bar = Geo()
    bar.add(loft([low, mid, lensLow], closed=False), 0)
    mkobj(nm('headlight', 'smoke'), bar, ['gloss'], P, sharp=60)
    anim_empty('headlight', 'headCenter', P, loc=pc + n * 0.012, dir='%.5f,%.5f,%.5f' % tuple(n))


# ---------------- 內箱（護腿板） ----------------
#  由下到上：y、背面中央 x、轉角 (x, z)、和前面板後緣相接的 (x, z)
IN = [
    [.345, .266, .288, .128, .345, .186], [.407, .279, .300, .134, .388, .180], [.506, .300, .322, .140, .462, .178],
    [.596, .312, .336, .146, .535, .182], [.640, .290, .330, .150, .549, .183], [.660, .278, .322, .151, .541, .182],
    [.704, .290, .322, .152, .482, .180], [.748, .268, .306, .150, .437, .176], [.812, .276, .300, .140, .381, .169],
    [.866, .258, .278, .126, .349, .160], [.905, .250, .266, .112, .332, .150],
]


def inner_rows():
    rows = []
    for y, xc, xk, zk, xe, ze in IN:
        half = [(xc, y, 0), (xc + .002, y, zk * .45), (lerp(xc, xk, .35), y, zk * .82), (xk, y, zk), (lerp(xk, xe, .45), y, lerp(zk, ze, .55)), (xe, y, ze)]
        rows.append([(x, yy, -z) for x, yy, z in reversed(half[1:])] + half)
    return rows


INNER = Srf(inner_rows(), inside=lambda p: V(0.6, p.y, 0.0))
IC = 5                                      # 中央那一欄的編號


def pocket(a, b):
    """左右置物格：往車頭方向凹進去"""
    t = abs(a - IC)
    h = smooth01((b - 5.05) / 0.22) * smooth01((7.75 - b) / 0.9)
    w = smooth01((t - 0.55) / 0.3) * smooth01((2.62 - t) / 0.3)
    return -0.040 * h * w


def build_inner_panel():
    P = part('inner_panel')
    mkobj(nm('inner_panel'), INNER.skin(64, 84, off=pocket), ['plastic'], P, mods=[('solid', 0.003, 0.0)], sharp=50)
    # 置物格上緣的收邊
    g = Geo()
    for s in SIDES:
        lip = [INNER.pt(IC + s * lerp(0.62, 2.60, i / 20), 5.08) + INNER.n(IC + s * lerp(0.62, 2.60, i / 20), 5.08) * 0.001 for i in range(21)]
        g.add(tube(lip, 0.0034, samples=50, radial=8))
    mkobj(nm('inner_panel', 'cubby'), g, ['gloss'], P)
    hp, hn = INNER.pt(IC, 6.2), INNER.n(IC, 6.2)
    mkobj(nm('inner_panel', 'hook'), Geo().add(rbox(hp + hn * 0.004, (0.010, 0.030, 0.022), 0.003)).add(torus(hp + hn * 0.014 + V(0, -.004, 0), 0.0115, 0.0032, V(1, 0, 0), seg=16, tseg=8, arc=PI, phase=PI)), ['gloss'], P)
    kp, kn = INNER.pt(IC + 2.45, 8.05), INNER.n(IC + 2.45, 8.05)
    kn = (kn + V(-0.6, 0.25, 0)).normalized()
    sw = empty('inner_panel_switch', P, loc=kp, R=rot_to(V(0, 0, 1), kn))
    g = Geo()
    g.add(cylc(V(0, 0, 0.004), V(0, 0, 1), 0.012, 0.024, 0.0205, seg=32), 0)
    g.add(cylc(V(0, 0, 0.008), V(0, 0, 1), 0.012, 0.013, seg=24), 1)
    mkobj(nm('inner_panel', 'switch'), g, ['chrome', 'gloss'], sw)
    key = anim_empty('inner_panel', 'key', sw, loc=(0, 0, 0.014))
    g = Geo()
    g.add(box(V(0, 0, 0.008), (0.003, 0.009, 0.02)), 0)
    g.add(rbox(V(0, 0, 0.03), (0.007, 0.03, 0.026), 0.003), 1)
    mkobj(nm('inner_panel', 'key'), g, ['chrome', 'gloss'], key)


# ---------------- 車身側殼 ----------------
#  上片（車色）：由前尖端往後；每列 下緣、最鼓處、上緣
UPPER_ROWS = [
    [(-.068, .428, .158), (-.070, .433, .159), (-.073, .438, .157)],
    [(-.100, .444, .176), (-.098, .457, .175), (-.094, .468, .163)],
    [(-.139, .459, .192), (-.132, .482, .188), (-.121, .505, .166)],
    [(-.200, .484, .206), (-.191, .519, .200), (-.176, .561, .166)],
    [(-.265, .508, .213), (-.254, .553, .206), (-.236, .611, .163)],
    [(-.329, .529, .217), (-.313, .583, .209), (-.285, .651, .159)],
    [(-.372, .551, .219), (-.352, .611, .211), (-.322, .693, .157)],
    [(-.424, .572, .219), (-.406, .630, .211), (-.383, .711, .158)],
    [(-.480, .588, .218), (-.460, .650, .210), (-.432, .737, .160)],
    [(-.530, .599, .215), (-.518, .672, .208), (-.498, .779, .160)],
    [(-.578, .608, .209), (-.576, .692, .203), (-.571, .814, .156)],
    [(-.642, .652, .199), (-.645, .731, .192), (-.646, .846, .146)],
    [(-.710, .694, .184), (-.711, .760, .176), (-.712, .846, .130)],
    [(-.744, .738, .166), (-.752, .776, .156), (-.765, .826, .113)],
    [(-.771, .786, .1495), (-.774, .803, .136), (-.776, .822, .1115)],
    [(-.799, .8055, .1105), (-.7992, .809, .108), (-.799, .8125, .1055)],
]


def upper_rows():
    out = []
    n = len(UPPER_ROWS)
    for i, (b, _, t0) in enumerate(UPPER_ROWS):
        # 中段用前後列平均過的上緣，坐墊轉角才不會在板面上留下折痕
        near = [UPPER_ROWS[clamp(i + d, 0, n - 1)][2] for d in (-2, -1, 0, 1, 2)]
        t = tuple(sum(w * p[k] for w, p in zip((.15, .22, .26, .22, .15), near)) for k in range(3)) if 1 < i < n - 3 else t0
        k = min(1.0, i / 3.0)
        out.append([b, (lerp(b[0], t[0], .28), lerp(b[1], t[1], .30), lerp(b[2], t[2], .12) + .0015 * k),
                    (lerp(b[0], t[0], .64), lerp(b[1], t[1], .66), lerp(b[2], t[2], .48) + .004 * k), t0])
    return out


UPPER = Srf(upper_rows(), inside=lambda p: V(p.x, p.y, 0.0))

#  下片（斜向的刀形飾板，往前一路收尖到側裙）：每列 上緣、中間、下緣
BLADE = Srf([
    [(-.522, .617, .2215), (-.517, .603, .2225), (-.510, .588, .2205)],
    [(-.432, .589, .2255), (-.455, .553, .2360), (-.477, .520, .2310)],
    [(-.356, .564, .2330), (-.402, .513, .2450), (-.446, .464, .2360)],
    [(-.322, .515, .241), (-.355, .463, .247), (-.386, .413, .234)],
    [(-.275, .450, .239), (-.293, .404, .244), (-.311, .359, .231)],
    [(-.205, .398, .236), (-.210, .354, .240), (-.215, .311, .227)],
    [(-.122, .360, .233), (-.127, .325, .236), (-.131, .290, .224)],
    [(-.048, .3335, .232), (-.044, .304, .234), (-.040, .275, .221)],
    [(.060, .297, .226), (.060, .279, .228), (.060, .260, .216)],
    [(.150, .2655, .216), (.148, .255, .217), (.146, .244, .208)],
    [(.224, .236, .204), (.224, .234, .204), (.224, .232, .203)],
], inside=lambda p: V(p.x, p.y, 0.0))

#  上片與刀形飾板之間的黑色凹區（後踏桿就在這裡）
MIDB = Srf([
    [(-.362, .543, .196), (-.352, .530, .194), (-.334, .508, .226)],
    [(-.329, .526, .203), (-.316, .490, .190), (-.292, .462, .226)],
    [(-.265, .505, .200), (-.258, .460, .186), (-.245, .420, .224)],
    [(-.200, .481, .193), (-.190, .435, .184), (-.180, .382, .222)],
    [(-.139, .456, .180), (-.128, .415, .182), (-.115, .354, .221)],
    [(-.070, .426, .152), (-.062, .388, .180), (-.050, .332, .222)],
    [(-.020, .372, .160), (-.012, .360, .185), (.000, .325, .220)],
], inside=lambda p: V(p.x, p.y, 0.0))

#  坐墊下方的黑色中柱：由下到上；中央、正面轉角、側面、和上片前緣相接
CENTER = [
    [(.034, .350, 0), (.028, .350, .085), (.006, .350, .150), (-.022, .350, .188)],
    [(.010, .400, 0), (.004, .402, .086), (-.024, .410, .146), (-.066, .428, .160)],
    [(-.018, .462, 0), (-.024, .464, .087), (-.064, .476, .140), (-.108, .488, .160)],
    [(-.036, .508, 0), (-.042, .510, .089), (-.092, .530, .142), (-.158, .544, .161)],
    [(-.028, .556, 0), (-.037, .559, .091), (-.112, .586, .145), (-.219, .596, .160)],
    [(-.026, .584, 0), (-.036, .588, .092), (-.142, .621, .146), (-.283, .649, .155)],
    [(-.040, .604, 0), (-.052, .608, .093), (-.172, .652, .144), (-.317, .689, .152)],
]


#  尾蓋：坐墊後方到尾燈的車色上蓋
DECK = Srf([
    [(-.690, .846, -.134), (-.692, .851, -.07), (-.692, .852, 0), (-.692, .851, .07), (-.690, .846, .134)],
    [(-.735, .838, -.122), (-.738, .846, -.064), (-.738, .848, 0), (-.738, .846, .064), (-.735, .838, .122)],
    [(-.780, .820, -.110), (-.790, .832, -.056), (-.792, .835, 0), (-.790, .832, .056), (-.780, .820, .110)],
    [(-.812, .807, -.097), (-.840, .814, -.050), (-.852, .816, 0), (-.840, .814, .050), (-.812, .807, .097)],
], inside=(-.75, .6, 0))


def build_side_covers():
    P = part('side_covers')
    for s in SIDES:
        S_ = sub_side('side_covers', P, s)
        tag = 'L' if s < 0 else 'R'
        mkobj(nm('side_covers', tag), UPPER.skin(16, 84, s=s), ['paint'], S_, mods=[('solid', PANEL, 0.0)], sharp=48)
        mkobj(nm('side_covers', 'blade' + tag), BLADE.skin(14, 72, s=s), ['paint'], S_, mods=[('solid', PANEL, 0.0)], sharp=48)
        g = Geo()   # 0 plastic, 1 grey
        g.add(MIDB.skin(14, 36, s=s), 0)
        side = Srf([[r[1], r[2], r[3]] for r in CENTER], inside=lambda p: V(p.x - 0.1, p.y, 0.0))
        g.add(side.skin(18, 36, s=s), 0)
        mkobj(nm('side_covers', 'black' + tag), g, ['plastic', 'grey'], S_, mods=[('solid', PANEL, 0.0)], sharp=48)
    cen = Srf([[(x, y, -z) for x, y, z in (r[1],)] + [r[0]] + [r[1]] for r in CENTER], inside=lambda p: V(p.x - 0.1, p.y, 0.0))
    mkobj(nm('side_covers', 'center'), cen.skin(20, 36), ['plastic'], P, mods=[('solid', PANEL, 0.0)], sharp=48)
    # 尾蓋：坐墊後方到尾燈的車色上蓋
    mkobj(nm('side_covers', 'deck'), DECK.skin(24, 16), ['paint'], P, mods=[('solid', PANEL, 0.0)], sharp=48)
    # 中柱上的檢修蓋與鎖
    c = Srf([[(x, y, -z) for x, y, z in (r[1],)] + [r[0]] + [r[1]] for r in CENTER], inside=lambda p: V(p.x - 0.1, p.y, 0.0))
    g = Geo()
    g.add(c.skin(12, 14, a0=.42, a1=1.58, b0=2.35, b1=4.7, off=0.0035), 0)
    g.add(disc_at(c.pt(1, 4.35), c.n(1, 4.35), 0.0085, 0.0065, 24), 1)
    mkobj(nm('side_covers', 'lid'), g, ['gloss', 'chrome'], P)


# ---------------- 尾燈 ----------------
def tail_rows():
    half = [
        [(-.882, .806, 0), (-.866, .808, .056), (-.832, .809, .100), (-.775, .800, .132)],
        [(-.884, .784, 0), (-.868, .784, .058), (-.832, .783, .104), (-.759, .778, .141)],
        [(-.876, .757, 0), (-.860, .756, .060), (-.823, .753, .107), (-.746, .749, .153)],
        [(-.858, .729, 0), (-.842, .727, .060), (-.806, .722, .108), (-.727, .722, .170)],
        [(-.826, .703, 0), (-.812, .701, .058), (-.782, .697, .106), (-.707, .697, .177)],
    ]
    return [[(x, y, -z) for x, y, z in reversed(h[1:])] + h for h in half]


TAIL = Srf(tail_rows(), inside=(-.70, .75, 0))


def build_tail_light():
    P = part('tail_light')
    g = Geo()   # 0 gloss, 1 reflector, 2 chrome
    g.add(TAIL.skin(48, 20, off=-0.024), 1)
    g.add(TAIL.skin(48, 1, b0=0.0, b1=0.0001, off=0.0), 0)
    top = TAIL.grid(48, 1)[0]
    bot = TAIL.grid(48, 1, b0=4 - 1e-4)[0]
    inTop, inBot = TAIL.grid(48, 1, off=-0.024)[0], TAIL.grid(48, 1, b0=4 - 1e-4, off=-0.024)[0]
    g.add(strip(top, inTop), 0)
    g.add(strip(bot, inBot), 0)
    sep, sepIn = TAIL.grid(48, 1, b0=1.62, off=-0.001)[0], TAIL.grid(48, 1, b0=1.62, off=-0.022)[0]
    g.add(strip(sep, sepIn), 0)
    ea, eb = [], []
    for i in range(41):
        a = lerp(0.95, 5.05, i / 40)
        ea.append(TAIL.pt(a, 0) + TAIL.n(a, 0) * -0.021)
        eb.append(DECK.pt(i / 10, 3 - 1e-4) + V(.014, -.0045, 0))
    g.add(strip(ea, eb), 0)
    # 方向燈反射碗與燈泡座
    for s in SIDES:
        c, n = TAIL.pt(3 + s * 1.75, 0.8), TAIL.n(3 + s * 1.75, 0.8)
        g.add(lathe([(0.004, -0.021), (0.010, -0.019), (0.016, -0.013), (0.0185, -0.006)], c, n, 32), 2)
    mkobj(nm('tail_light', 'body'), g, ['gloss', 'reflector', 'chrome'], P, sharp=40)
    mkobj(nm('tail_light'), TAIL.skin(48, 12, b0=1.66, b1=4), ['lensRed'], P, sharp=60)
    mkobj(nm('tail_light', 'clear'), TAIL.skin(48, 8, b0=0, b1=1.60), ['lensClear'], P, sharp=60)
    gd = Geo()
    for b in (2.1, 2.75):
        line = [TAIL.pt(lerp(0.7, 5.3, i / 40), b) + TAIL.n(lerp(0.7, 5.3, i / 40), b) * -0.010 for i in range(41)]
        gd.add(tube(line, 0.0035, samples=80, radial=8))
    mkobj(nm('tail_light', 'guide'), gd, ['tailGuide'], P)
    am = Geo()
    for s in SIDES:
        c, n = TAIL.pt(3 + s * 1.75, 0.8), TAIL.n(3 + s * 1.75, 0.8)
        am.add(sphere(c + n * -0.012, 0.0075, 18, 12))
    mkobj(nm('tail_light', 'amber'), am, ['lensAmber'], P)


# ---------------- 坐墊 ----------------
#  沿著坐墊由前往後：底緣 (x, y)、頂面中線 (x, y)、半寬、上緣圓角方程度
ST = [
    [.030, .600, .041, .618, .062, 2.4], [.018, .603, .038, .655, .092, 2.6], [-.008, .610, .021, .705, .112, 2.8],
    [-.040, .618, -.014, .757, .128, 3.0], [-.088, .632, -.066, .786, .141, 3.2], [-.150, .651, -.130, .7865, .151, 3.4],
    [-.218, .671, -.196, .785, .158, 3.5], [-.284, .687, -.258, .791, .162, 3.5], [-.345, .701, -.312, .806, .164, 3.5],
    [-.392, .717, -.360, .828, .164, 3.4], [-.436, .740, -.418, .845, .162, 3.3], [-.484, .771, -.484, .854, .159, 3.2],
    [-.540, .797, -.548, .861, .154, 3.1], [-.600, .823, -.610, .869, .144, 3.0], [-.648, .842, -.655, .873, .128, 2.8],
    [-.690, .850, -.696, .873, .098, 2.6], [-.712, .853, -.717, .868, .056, 2.4],
]
STN = len(ST) - 1
STC = [[r[k] for r in ST] for k in range(6)]


def seatRing(f, n=56, grow=0.0):
    xb, yb, xt, yt, hw, e = [cr(c, f) for c in STC]
    c = V((xb + xt) / 2, 0, 0)
    ring = []
    for j in range(n):
        t = 2 * PI * j / n
        u, w = sp(math.cos(t), 2 / e), sp(math.sin(t), 2 / (e if math.sin(t) > 0 else 7))
        k = clamp01(w * 0.5 + 0.5)                      # 0 在底、1 在頂
        z = (hw + grow) * u * lerp(1.0, 0.90, k ** 2)   # 兩側往上略收
        crown = 0.0
        ring.append(V(lerp(xb, xt, k), lerp(yb - grow, yt + grow, k) + crown, z))
    return ring


def build_seat():
    P = part('seat')
    N = 84
    rings = [seatRing(STN * i / N) for i in range(N + 1)]
    mkobj(nm('seat', 'cushion'), loft(rings, cap0=True, cap1=True), ['seat'], P, sharp=60)
    g = Geo()   # 0 gloss（車縫壓線）, 1 grey（雙車縫線）
    cen = lambda f: sum(seatRing(f, 16), Vector()) / 16

    def on(f, j, off):
        r = seatRing(f)
        p = r[j % 56]
        return p + (p - V(p.x, cen(f).y, 0)).normalized() * off if off else p
    def onf(f, j, off):
        k = int(math.floor(j))
        return on(f, k, off).lerp(on(f, k + 1, off), j - k)

    def seam(path, r_, m, n=46):
        fs, js = [p[0] for p in path], [p[1] for p in path]
        pts = [onf(cr(fs, i / n * (len(path) - 1)), cr(js, i / n * (len(path) - 1)), 0.0003) for i in range(n + 1)]
        g.add(tube(pts, r_, samples=n * 2, radial=6), m)
    # 前鼻一圈：壓線加兩側車縫
    for d, r_, m in ((0.0, .0016, 0), (.13, .0008, 1), (-.13, .0008, 1)):
        seam([(3.35 + d + .10 * (1 - math.sin(PI * clamp01(j / 28))), j) for j in range(-4, 33, 2)], r_, m, 64)
    # 後座兩側：外側一道從尾端沿上緣往前、彎到駕駛座側邊；內側一道較短
    for mir in (False, True):
        q = lambda path: [(f, 28 - j if mir else j) for f, j in path]
        for d, r_, m in ((0.0, .0016, 0), (.45, .0008, 1)):
            seam(q([(15.4, 11 + d), (13.8, 10.2 + d), (12.4, 9.2 + d), (11.2, 7.6 + d), (10.2, 5.0 + d), (9.5, 2.0 + d), (9.05, -1.5), (8.8, -4.5)]), r_, m)
        seam(q([(15.2, 5.2), (13.8, 4.4), (12.5, 2.8), (11.5, .4), (10.9, -3.0)]), .0008, 1)
    mkobj(nm('seat', 'piping'), g, ['gloss', 'grey'], P)
    # 底板
    base = []
    for i in range(41):
        f = lerp(0.6, STN - 0.2, i / 40)
        xb, yb, xt, yt, hw, e = [cr(c, f) for c in STC]
        base.append(sring(xb, yb - 0.003, 0, hw - 0.003, 0.007, 40, 6))
    mkobj(nm('seat', 'base'), loft(base, cap0=True, cap1=True), ['plasticSolid'], P)
    mkobj(nm('seat', 'hinge'), rbox(V(-0.03, 0.602, 0), (0.05, 0.018, 0.09), 0.004), ['darkSteel'], P)


def seatBottomY(x):
    xs, ys = STC[0], STC[1]
    if x >= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if xs[i] >= x >= xs[i + 1]:
            return lerp(ys[i], ys[i + 1], (xs[i] - x) / (xs[i] - xs[i + 1]))
    return ys[-1]


def build_storage_box():
    P = part('storage_box')

    def ring(k, grow=0.0, n=52):
        """k：0 底、1 頂；頂緣跟著坐墊底的斜度"""
        cx, hx, hz = lerp(-.270, -.322, k ** .6), lerp(.120, .238, k ** .6), lerp(.088, .124, k ** .6)
        out = []
        for j in range(n):
            t = 2 * PI * j / n
            x = cx + (hx + grow) * sp(math.cos(t), 2 / 4.6)
            z = (hz + grow) * sp(math.sin(t), 2 / 4.6)
            top = seatBottomY(x) - 0.013
            floor_ = 0.478 + 0.115 * smooth01((-.33 - x) / 0.2)
            out.append(V(x, lerp(floor_, top, k), z))
        return out
    mkobj(nm('storage_box'), loft([ring(k) for k in (0, .04, .15, .35, .55, .75, .9, 1)], cap0=True), ['plastic'], P, mods=[('solid', 0.003, 0.0)], sharp=60)
    mkobj(nm('storage_box', 'rim'), loft([ring(1), ring(1, 0.013)], closed=True), ['plastic'], P, mods=[('solid', 0.003, 0.0)])


def build_battery_cover():
    P = part('battery_cover')
    M = T(-0.655, 0.818, 0) @ Rz(deg(-20))
    g = Geo().add(rbox(V(0, 0, 0), (0.105, 0.010, 0.150), 0.004, M=M), 0)
    for k in range(-2, 3):
        g.add(rbox(V(k * 0.016, 0.0055, 0), (0.005, 0.003, 0.110), 0.001, M=M), 0)
    mkobj(nm('battery_cover'), g, ['plasticSolid'], P)
    g = Geo()
    for s in SIDES:
        g.add(cylc(M @ V(0.038, 0.006, s * 0.062), M.to_3x3() @ V(0, 1, 0), 0.004, 0.005, seg=16))
    mkobj(nm('battery_cover', 'screw'), g, ['steel'], P)


# ---------------- 扶手 ----------------
RAIL = [(-.425, .716, .167), (-.470, .752, .173), (-.525, .789, .174), (-.590, .822, .169), (-.655, .849, .157), (-.715, .868, .141), (-.762, .879, .126), (-.792, .886, .115)]


def build_grab_rail():
    P = part('grab_rail')
    g = Geo()   # 0 paint, 1 gloss
    for s in SIDES:
        pts = cr_curve([V(x, y, z * s) for x, y, z in RAIL], 64)
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, 64)] - pts[max(i - 1, 0)]).normalized()
            side = V(0, 0, s)
            up = side.cross(t).normalized()
            if up.y < 0:
                up = -up
            side = t.cross(up).normalized() * (1 if t.cross(up).z * s > 0 else -1)
            u = i / 64
            w = 0.0165 * min(1.0, 0.30 + u * 6) * (1.0 if u < 0.9 else math.sqrt(max(0.05, 1 - ((u - 0.9) / 0.104) ** 2)))
            h = 0.0135 * min(1.0, 0.30 + u * 5) * (1.0 if u < 0.92 else math.sqrt(max(0.06, 1 - ((u - 0.92) / 0.083) ** 2)))
            rings.append([p + side * (w * sp(math.cos(a), .62)) + up * (h * sp(math.sin(a), .62)) for a in (2 * PI * j / 24 for j in range(24))])
        g.add(loft(rings, cap0=True, cap1=True), 0)
        # 兩支腳：藏在側殼上緣裡
        for xa, ya, za, yb in ((-.560, .803, .168, .772), (-.700, .858, .142, .812)):
            g.add(cyl(V(xa, ya, za * s), V(xa + .012, yb, (za - .018) * s), 0.0095, 0.0125, seg=16), 1)
    g.add(tube([V(-.722, .866, -.128), V(-.732, .862, -.06), V(-.734, .861, 0), V(-.732, .862, .06), V(-.722, .866, .128)], 0.0085, samples=40, radial=14), 1)
    mkobj(nm('grab_rail'), g, ['paint', 'gloss'], P, sharp=50)


def build_footpegs():
    P = part('footpegs')
    for s in SIDES:
        S_ = sub_side('footpegs', P, s)
        g = Geo()   # 0 alu, 1 blackMetal, 2 rubber
        a, b = V(-.262, .452, .216 * s), V(-.150, .386, .226 * s)
        M, L = M_place(a, b)
        g.add(rbox(V(0, 0, 0), (0.020, L, 0.017), 0.005, M=M, segs=3), 0)
        for k in range(-3, 4):
            g.add(rbox(V(0, k * 0.013, s * 0.0085), (0.013, 0.006, 0.004), 0.0012, M=M), 2)
        g.add(rbox(V(0, L / 2 + 0.006, -s * 0.004), (0.026, 0.026, 0.024), 0.006, M=M, segs=3), 0)
        g.add(cylc(M @ V(0, L / 2 + 0.006, 0), V(0, 0, 1), 0.036, 0.0045, seg=14), 1)
        g.add(rbox(V(-.140, .384, .196 * s), (0.034, 0.03, 0.04), 0.006), 1)
        mkobj(nm('footpegs'), g, ['alu', 'blackMetal', 'rubber'], S_)


# ---------------- 腳踏板與側裙 ----------------
def floor_rows():
    rows = []
    for x, yc, ye, ze in ((-.035, .392, .338, .222), (.000, .388, .334, .222), (.050, .378, .330, .222), (.110, .365, .323, .221), (.200, .354, .313, .218), (.270, .350, .3065, .214), (.330, .351, .304, .207)):
        half = [(x, yc, 0), (x, yc - .001, .075), (x, yc - .006, .140), (x, lerp(yc, ye, .55), ze - .025), (x, ye, ze)]
        rows.append([(a, b, -c) for a, b, c in reversed(half[1:])] + half)
    return rows


FLOOR = Srf(floor_rows(), inside=lambda p: V(p.x, 0.2, 0))


def build_floor_board():
    P = part('floor_board')
    mkobj(nm('floor_board'), FLOOR.skin(44, 24), ['plasticSolid'], P, mods=[('solid', 0.004, 0.0)], sharp=50)
    g = Geo()   # 0 rubber, 1 grey
    for a in (1.62, 2.4, 3.2, 4.0, 4.8, 5.6, 6.38):
        w = 0.17
        top = FLOOR.grid(2, 26, a0=a - w, a1=a + w, b0=1.3, b1=5.85, off=0.0045)
        side = FLOOR.grid(2, 26, a0=a - w * 1.25, a1=a + w * 1.25, b0=1.25, b1=5.9, off=0.0005)
        rim = lambda R: [r[0] for r in R] + R[-1][1:] + [r[-1] for r in reversed(R[:-1])] + [R[0][1]]
        g.add(loft(top, closed=False), 0)
        g.add(loft([rim(side), rim(top)]), 0)
    for a0, a1 in ((0.14, 0.92), (7.08, 7.86)):
        g.add(FLOOR.skin(6, 40, a0=a0, a1=a1, b0=0.5, b1=5.9, off=0.0032), 1)
    mkobj(nm('floor_board', 'grip'), g, ['rubber', 'grey'], P, sharp=40)


#  側裙：上條（車色，接前面板往後收尖）
SKIRT = Srf([
    [(.3215, .3105, .2175), (.337, .258, .2075), (.3525, .206, .1845)],
    [(.285, .3095, .221), (.289, .265, .214), (.292, .221, .191)],
    [(.192, .3165, .226), (.192, .284, .222), (.192, .251, .200)],
    [(.098, .3305, .229), (.098, .306, .227), (.098, .282, .212)],
    [(.020, .3425, .231), (.020, .326, .230), (.020, .310, .222)],
    [(-.047, .3370, .230), (-.047, .335, .230), (-.047, .333, .229)],
], inside=lambda p: V(p.x, p.y + .02, 0.0))

#  下方黑色底盤蓋：側邊、轉角、底部、中央
def tray_rows():
    rows = []
    for a, b, c, d in (((.391, .200, .106), (.388, .190, .085), (.385, .186, .045), (.384, .185, 0)),
                       ((.3525, .208, .182), (.351, .173, .150), (.350, .160, .080), (.350, .158, 0)),
                       ((.250, .234, .194), (.250, .176, .166), (.250, .152, .100), (.250, .149, 0)),
                       ((.120, .276, .206), (.120, .190, .176), (.120, .150, .112), (.120, .147, 0)),
                       ((.000, .305, .214), (.000, .198, .178), (.000, .153, .116), (.000, .150, 0)),
                       ((-.105, .305, .214), (-.105, .214, .176), (-.108, .170, .120), (-.110, .166, 0))):
        h = [d, c, b, a]
        rows.append([(x, y, -z) for x, y, z in reversed(h[1:])] + h)
    return rows


TRAY = Srf(tray_rows(), inside=lambda p: V(p.x, 0.3, 0))


def build_side_skirts():
    P = part('side_skirts')
    for s in SIDES:
        S_ = sub_side('side_skirts', P, s)
        mkobj(nm('side_skirts'), SKIRT.skin(14, 44, s=s), ['paint'], S_, mods=[('solid', PANEL, 0.0)], sharp=48)
    mkobj(nm('side_skirts', 'under'), TRAY.skin(48, 36), ['plastic'], P, mods=[('solid', PANEL, 0.0)], sharp=50)


# ---------------- 前土除 ----------------
#  每列：頂面中線 (x, y)、側緣 (x, y, 半寬)
FF = [
    [.588, .521, .584, .492, .104], [.620, .512, .615, .442, .117], [.656, .503, .650, .420, .121], [.706, .488, .706, .405, .119],
    [.745, .470, .744, .394, .113], [.790, .444, .795, .381, .101], [.828, .412, .834, .369, .079], [.857, .377, .858, .361, .046], [.871, .358, .869, .3555, .016],
]


def fender_rows():
    rows = []
    for cx, cy, ex, ey, ez in FF:
        half = []
        for u in (0, .22, .44, .64, .82, 1.0):
            a = u * PI / 2
            z, d = math.sin(a) ** .92, (1 - math.cos(a)) ** 1.05
            half.append((lerp(cx, ex, d), lerp(cy, ey, d) + .004 * math.sin(PI * u) * (ez / .12), ez * z))
        rows.append([(x, y, -z) for x, y, z in reversed(half[1:])] + half)
    return rows


FEND = Srf(fender_rows(), inside=lambda p: V(p.x - .02, p.y - .15, 0))
#  往下包住前叉的側板：每列 後緣、中間、前緣
PLATE = Srf([
    [(.612, .447, .1165), (.652, .421, .1225), (.695, .408, .1215), (.742, .3945, .1135)],
    [(.619, .408, .1205), (.650, .400, .1245), (.688, .394, .1235), (.722, .391, .1175)],
    [(.626, .384, .1225), (.653, .378, .1255), (.685, .374, .1250), (.712, .371, .1200)],
    [(.642, .338, .1235), (.664, .336, .1260), (.690, .334, .1255), (.713, .332, .1205)],
    [(.660, .300, .1235), (.677, .299, .1258), (.696, .298, .1252), (.712, .297, .1210)],
    [(.680, .268, .1230), (.686, .267, .1240), (.693, .267, .1238), (.700, .268, .1215)],
], inside=lambda p: V(p.x, p.y, 0.0))


def build_front_fender():
    P = part('front_fender')
    g = Geo().add(FEND.skin(44, 48))
    for s in SIDES:
        g.add(PLATE.skin(18, 24, s=s))
    mkobj(nm('front_fender'), g, ['paint'], P, mods=[('solid', 0.003, 0.0)], sharp=50)
    g = Geo()   # 0 plasticSolid, 1 darkSteel, 2 gloss
    # 輪子後方的內擋泥板
    rows = []
    for i in range(15):
        a = deg(lerp(101, 158, i / 14))
        r = 0.247
        rows.append([V(FA.x + (r - .010 * abs(k / 6) ** 2) * math.cos(a), FA.y + (r - .010 * abs(k / 6) ** 2) * math.sin(a), k / 6 * lerp(.098, .066, i / 14)) for k in range(-6, 7)])
    g.add(loft(rows, closed=False), 0)
    mkobj(nm('front_fender', 'inner'), g, ['plasticSolid'], P, mods=[('solid', 0.0024, 0.0)], sharp=60)
    g = Geo()
    for s in SIDES:
        for (a, b) in ((1.12, 1.95), (1.25, 3.62)):
            p, n = PLATE.pt(a, b, s), PLATE.n(a, b, s)
            g.add(lathe([(.0115, .0022), (.0105, .0026), (.0088, .0018), (.0080, -.003)], p, n, 28), 2)
            g.add(disc_at(p + n * -0.0015, n, .0072, .0036, 24, .0012), 0)
            g.add(cylc(p + n * 0.0032, n, .0022, .0032, seg=6), 1)
    mkobj(nm('front_fender', 'trim'), g, ['steel', 'darkSteel', 'gloss'], P, sharp=40)


# ---------------- 後土除：尾燈下的黑色內殼、擋泥板、牌照架、側反光片 ----------------
def build_rear_fender():
    P = part('rear_fender')
    half = [
        [(-.560, .640, 0), (-.560, .636, .080), (-.562, .618, .150), (-.566, .598, .196)],
        [(-.625, .650, 0), (-.625, .646, .080), (-.624, .642, .140), (-.622, .641, .188)],
        [(-.690, .655, 0), (-.692, .652, .078), (-.700, .664, .134), (-.708, .688, .176)],
        [(-.745, .650, 0), (-.748, .648, .076), (-.750, .664, .122), (-.746, .698, .152)],
        [(-.792, .636, 0), (-.795, .636, .074), (-.792, .660, .106), (-.780, .700, .116)],
    ]
    under = Srf([[(x, y, -z) for x, y, z in reversed(h[1:])] + h for h in half], inside=lambda p: V(p.x, .8, 0))
    mkobj(nm('rear_fender'), under.skin(36, 26), ['plastic'], P, mods=[('solid', PANEL, 0.0)], sharp=50)
    # 擋泥板：平的寬板往後下方斜伸，兩側有折邊
    path = [V(-.768, .668, 0), V(-.796, .622, 0), V(-.826, .572, 0), V(-.856, .520, 0), V(-.884, .466, 0), V(-.899, .434, 0)]
    pts = cr_curve(path, 30)
    rows = []
    for i, p in enumerate(pts):
        t = i / 30
        w = lerp(.074, .088, smooth01(t * 1.4)) * (1 if t < .9 else math.sqrt(max(.2, 1 - ((t - .9) / .115) ** 2)))
        d = V(.80, .60, 0)                                                # 折邊往輪子方向
        rows.append([V(p.x, p.y, -w) + d * .016, V(p.x, p.y, -w), V(p.x, p.y, -w * .5) - d * .002, V(p.x, p.y, 0) - d * .003, V(p.x, p.y, w * .5) - d * .002, V(p.x, p.y, w), V(p.x, p.y, w) + d * .016])
    mkobj(nm('rear_fender', 'guard'), loft(rows, closed=False), ['plastic'], P, mods=[('solid', PANEL, 0.0)], sharp=40)
    M = T(-.872, .560, 0) @ Rz(deg(-24))
    g = Geo()   # 0 plasticSolid, 1 plate, 2 lensRed, 3 steel, 4 lensAmber, 5 gloss
    g.add(rbox(V(0.004, 0, 0), (0.008, 0.122, 0.196), 0.003, M=M), 0)
    g.add(rbox(V(-0.003, 0, 0), (0.0024, 0.130, 0.222), 0.0008, M=M), 1)
    for s in SIDES:
        g.add(cylc(M @ V(-0.0052, 0.052, s * 0.070), M.to_3x3() @ V(-1, 0, 0), 0.003, 0.0052, seg=6), 3)
        # 側反光片
        c = V(-.752, .612, s * .126)
        n = V(-.45, 0, s).normalized()
        g.add(cyl(V(-.742, .640, s * .098), c - n * .006, .008, seg=12), 0)
        g.add(lathe([(.0001, -.008), (.022, -.008), (.0255, -.004), (.0255, .001), (.0225, .003)], c, n, 36), 5)
        g.add(disc_at(c, n, .0222, .0032, 36, .003), 2)
    # 牌照燈
    g.add(rbox(V(-0.006, 0.076, 0), (0.030, 0.018, 0.062), 0.005, M=M), 0)
    g.add(rbox(V(-0.010, 0.0655, 0), (0.016, 0.003, 0.044), 0.001, M=M), 5)
    mkobj(nm('rear_fender', 'plate'), g, ['plasticSolid', 'plate', 'lensRed', 'steel', 'lensAmber', 'gloss'], P)


# ---------------- 龍頭蓋 ----------------
HZ = [0.0, .05, .095, .14, .18, .213, .229]
#  上蓋：後緣、後坡、頂、前坡、前坡下、前緣（帽簷）
HTOP = [
    [(.250, 1.074), (.284, 1.101), (.319, 1.111), (.354, 1.100), (.396, 1.066), (.437, 1.021)],
    [(.250, 1.074), (.284, 1.100), (.318, 1.109), (.352, 1.097), (.393, 1.062), (.432, 1.019)],
    [(.249, 1.073), (.280, 1.098), (.311, 1.106), (.343, 1.093), (.383, 1.060), (.422, 1.017)],
    [(.247, 1.071), (.273, 1.093), (.299, 1.099), (.325, 1.089), (.356, 1.063), (.387, 1.029)],
    [(.243, 1.067), (.262, 1.084), (.281, 1.089), (.302, 1.082), (.326, 1.065), (.349, 1.042)],
    [(.239, 1.060), (.250, 1.070), (.263, 1.074), (.279, 1.071), (.297, 1.063), (.312, 1.052)],
    [(.243, 1.050), (.248, 1.055), (.256, 1.058), (.267, 1.057), (.280, 1.053), (.293, 1.046)],
]
#  下蓋：帽簷下（燈的下緣）、前下、底、往後收到龍頭管
HLOW = [
    [(.436, .990), (.436, .963), (.392, .950), (.345, .940), (.296, .946)],
    [(.427, .986), (.425, .963), (.386, .950), (.344, .941), (.292, .947)],
    [(.392, .974), (.384, .966), (.362, .955), (.334, .950), (.284, .956)],
    [(.374, .983), (.366, .976), (.346, .963), (.322, .959), (.276, .964)],
    [(.354, .994), (.346, .988), (.330, .975), (.309, .971), (.270, .974)],
    [(.334, 1.007), (.328, 1.001), (.316, .991), (.300, .987), (.268, .987)],
    [(.305, 1.018), (.301, 1.013), (.293, 1.005), (.284, 1.002), (.264, 1.002)],
]
#  後蓋：由上緣往下包住儀表後方
HREAR = [
    [(.250, 1.074), (.226, 1.050), (.206, 1.022), (.222, .985), (.262, .958), (.296, .946)],
    [(.250, 1.074), (.226, 1.050), (.206, 1.022), (.222, .985), (.260, .959), (.292, .947)],
    [(.249, 1.073), (.226, 1.049), (.210, 1.020), (.224, .986), (.256, .964), (.284, .956)],
    [(.247, 1.071), (.228, 1.047), (.218, 1.018), (.228, .990), (.252, .971), (.276, .964)],
    [(.243, 1.067), (.230, 1.046), (.224, 1.018), (.231, .996), (.250, .980), (.270, .974)],
    [(.239, 1.060), (.232, 1.044), (.229, 1.020), (.234, 1.002), (.250, .990), (.268, .987)],
    [(.243, 1.050), (.240, 1.040), (.238, 1.024), (.242, 1.012), (.252, 1.004), (.264, 1.002)],
]


def cover_srf(tab):
    rows = []
    for i in range(len(HZ) - 1, 0, -1):
        rows.append([(x, y, -HZ[i]) for x, y in tab[i]])
    for i in range(len(HZ)):
        rows.append([(x, y, HZ[i]) for x, y in tab[i]])
    return Srf(rows, inside=lambda p: V(.305, 1.022, p.z * .9))


COVT, COVL, COVR = cover_srf(HTOP), cover_srf(HLOW), cover_srf(HREAR)
CZ = 6                                       # 中央那一列的編號


def _zidx(z):
    for i in range(len(HZ) - 1):
        if z <= HZ[i + 1]:
            return i + (z - HZ[i]) / (HZ[i + 1] - HZ[i])
    return len(HZ) - 1


def visorZ(a):
    """中央黑面罩的半寬：頂部寬、往帽簷略收"""
    return lerp(.093, .082, clamp01((a - 1.6) / 3.4))


def build_handle_cover():
    P = part('handle_cover')
    g = Geo()   # 0 paint, 1 plasticSolid
    for s in SIDES:
        # 上蓋車色部分：中央黑面罩以外。面罩邊界 = visorZ(a)，格線直接沿著邊界走
        def zb(a, s=s):
            return CZ + s * _zidx(visorZ(a)) if a > 1.6 else CZ
        end = CZ + s * 6
        g.add(COVT.skin(30, 30, a0=1.6, b0=zb, b1=end), 0)
        g.add(COVT.skin(10, 30, a1=1.6, b0=lambda a: CZ + s * _zidx(.093), b1=end), 0)
        # 下蓋（燈的下方，車色）與端面
        g.add(COVL.skin(24, 26, a0=0.0, b0=CZ + s * 1.72, b1=end), 0)
        top, low, rear = COVT.grid(20, 1, b0=end, b1=end)[0], COVL.grid(20, 1, b0=end, b1=end)[0], COVR.grid(20, 1, b0=end, b1=end)[0]
        lampTop, lampLow = top[-1], low[0]
        rim = rear[::-1] + top[1:] + [lampTop.lerp(lampLow, .5)] + low[:-1]
        # 端面：外圈一道車色收邊，裡面往內凹成黑色缺口（拉桿和總泵從這裡穿出來）
        c = sum(rim, Vector()) / len(rim)
        lip = [p.lerp(c, .13) + V(0, 0, s * .003) for p in rim]
        g.add(loft([rim, lip]), 0)
        g.add(loft([lip, [p.lerp(c, .18) - V(0, 0, s * .022) for p in rim], [c - V(0, 0, s * .026) for _ in rim]]), 1)
    g.add(COVT.skin(10, 14, a1=1.6, b0=CZ - _zidx(.093), b1=CZ + _zidx(.093)), 1)
    g.add(COVL.skin(16, 14, a0=2.0, b0=CZ - 1.72, b1=CZ + 1.72), 0)
    # 龍頭管外蓋：往下伸進前面板
    neck = []
    for y, x0, x1, hw in ((.962, .258, .372, .118), (.940, .266, .358, .094), (.915, .276, .347, .083), (.890, .284, .340, .078), (.872, .290, .336, .075)):
        ring = []
        for j in range(36):
            t = 2 * PI * j / 36
            x = (x0 + x1) / 2 + (x1 - x0) / 2 * sp(math.cos(t), .62)
            ring.append(V(x, y + (x - .31) * .42, hw * sp(math.sin(t), .72)))
        neck.append(ring)
    g.add(loft(neck), 0)
    mkobj(nm('handle_cover'), g, ['paint', 'plasticSolid'], P, mods=[('solid', 0.0024, 0.0)], sharp=42)
    mkobj(nm('handle_cover', 'rear'), COVR.skin(28, 48), ['plasticSolid'], P, mods=[('solid', 0.0024, 0.0)], sharp=48)
    # 中央亮黑面罩：上片一直包到帽簷，下片是往下收尖的下巴
    v = Geo()   # 0 gloss, 1 grey
    zl, zr = (lambda a: CZ - _zidx(visorZ(a) - .0012)), (lambda a: CZ + _zidx(visorZ(a) - .0012))
    v.add(COVT.skin(34, 26, a0=1.6, b0=zl, b1=zr, off=lambda a, b: .0004 + .0032 * smooth01((1.05 - abs(b - CZ)) / .16)), 0)
    eT = COVT.grid(1, 26, a0=4.999, a1=5, b0=zl(5), b1=zr(5))
    eL = COVL.grid(8, 26, a0=0, a1=2, b0=CZ - 1.70, b1=CZ + 1.70)
    v.add(strip([r[1] for r in eT], [r[0] for r in eL], 3), 0)
    v.add(loft(eL, closed=False), 0)
    mkobj(nm('handle_cover', 'visor'), v, ['gloss', 'grey'], P, mods=[('solid', 0.002, 0.0)], sharp=30)
    # 方向燈：帽簷下的長三角透明燈殼
    L = Geo()   # 0 gloss, 1 reflector, 2 lensClear, 3 lensAmber, 4 chrome
    for s in SIDES:
        up, lo = [], []
        for i in range(25):
            b = CZ + s * lerp(1.72, 5.45, i / 24)
            up.append(COVT.pt(5, b))
            lo.append(COVL.pt(0, b))
        mid = lambda k, o: [p.lerp(q, k) + V(.55, -.05, s * .55) * (o * math.sin(PI * clamp01((i + .5) / 25)) ** .5) for i, (p, q) in enumerate(zip(up, lo))]
        L.add(loft([up, mid(.3, .0045), mid(.7, .0055), lo], closed=False), 2)
        back = lambda k, d: [p.lerp(q, k) + V(-.8, 0, -s * .5) * d for p, q in zip(up, lo)]
        L.add(loft([up, back(.06, .010), back(.35, .021), back(.65, .021), back(.94, .010), lo], closed=False), 1)
        for i in range(3, 23, 2):                                   # 反射面的直肋
            a, b_ = back(.2, .017)[i], back(.8, .017)[i]
            L.add(cyl(a, b_, .0011, seg=6), 1)
        for ptsE in (up, lo):
            L.add(tube([p + V(.0008, 0, s * .0004) for p in ptsE], .0015, samples=48, radial=6), 0)
        i = 14
        c = up[i].lerp(lo[i], .5) + V(-.8, 0, -s * .5) * .012
        L.add(sphere(c, .0082, 18, 12), 3)
        L.add(cylc(c + V(-.8, 0, -s * .5) * .008, V(.8, 0, s * .5), .006, .0068, seg=18), 4)
    mkobj(nm('handle_cover', 'lamp'), L, ['gloss', 'reflector', 'lensClear', 'lensAmber', 'chrome'], P, sharp=40)


METER_AT, METER_RZ = (.2335, 1.0605, 0), deg(-46)


def build_meter():
    P = part('meter')
    M = T(*METER_AT) @ Rz(METER_RZ)
    g = Geo()   # 0 gloss, 1 plasticSolid
    g.add(rbox(V(-0.003, 0, 0), (0.014, 0.066, 0.166), 0.006, M=M, segs=3), 0)
    g.add(rbox(V(-0.0095, 0, 0), (0.002, 0.054, 0.146), 0.002, M=M), 1)
    mkobj(nm('meter'), g, ['gloss', 'plasticSolid'], P)
    anim_empty('meter', 'lcdMount', P, loc=METER_AT, rotz=METER_RZ)


# ---------------- 後照鏡 ----------------
#  鏡殼外形（z 往外、y 往上），由正面照描出：外側大、往內下角收，伸縮套接在內下角
MIRROR = [(.386, 1.252), (.398, 1.228), (.390, 1.200), (.360, 1.176), (.324, 1.163), (.290, 1.168), (.268, 1.188), (.264, 1.214), (.276, 1.242), (.306, 1.259), (.348, 1.264)]


def build_mirrors():
    P = part('mirrors')
    n = len(MIRROR)
    ring2 = []
    for i in range(n):                                               # 封閉 Catmull-Rom
        p0, p1, p2, p3 = [V(MIRROR[(i + k) % n][0], MIRROR[(i + k) % n][1], 0) for k in (-1, 0, 1, 2)]
        for q in range(6):
            t = q / 6
            ring2.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    cz, cy = .330, 1.213
    for s in SIDES:
        S_ = sub_side('mirrors', P, s)
        Mh = T(.166, cy, s * cz) @ Ry(s * .16) @ Rz(.10)

        def ring(k, x, dz=0.0, dy=0.0):
            return [Mh @ V(x, (p.y - cy) * k + dy, s * ((p.x - cz) * k + dz)) for p in ring2]
        g = Geo()   # 0 plasticSolid, 1 blackMetal, 2 rubber, 3 steel, 4 mirror
        g.add(loft([ring(.955, -.0015), ring(.985, -.004), ring(1.0, -.002), ring(1.0, .004), ring(.985, .012), ring(.93, .022), ring(.82, .031), ring(.62, .039), ring(.36, .044), ring(.10, .0455)], cap1=True), 0)
        g.add(loft([ring(.955, -.0015), ring(.94, .001)]), 0)
        face = ring(.945, -.0002)
        c = sum(face, Vector()) / len(face)
        g.add(loft([face, [p.lerp(c, .5) for p in face], [c.copy() for _ in face]]), 4)
        # 伸縮套：一節一節往鏡殼變粗
        a, b = V(.205, 1.150, s * .232), Mh @ V(.018, -.034, -s * .040)
        d = b - a
        prof = []
        for k in range(17):
            t = k / 16
            prof.append((lerp(.0095, .0195, t ** 1.3) + (.0016 if k % 4 < 2 else -.0006), d.length * t))
        g.add(lathe(prof, a, d.normalized(), 28), 2)
        # 彎桿、底座橡皮套、鎖緊螺帽
        g.add(tube([V(.243, 1.075, s * .186), V(.243, 1.105, s * .186), V(.240, 1.124, s * .190), V(.228, 1.137, s * .206), V(.212, 1.147, s * .224), a + d * .1], .0056, samples=50, radial=14), 1)
        g.add(lathe([(.0001, 0), (.0145, 0), (.0148, .003), (.0125, .010), (.0105, .026), (.0088, .034), (.0060, .036)], V(.243, 1.076, s * .186), V(0, 1, 0), 28), 2)
        mkobj(nm('mirrors'), g, ['plasticSolid', 'blackMetal', 'rubber', 'steel', 'mirror'], S_, sharp=45)


BUILDERS = [build_front_apron, build_headlight, build_inner_panel, build_side_covers, build_tail_light, build_seat,
            build_storage_box, build_battery_cover, build_grab_rail, build_footpegs, build_floor_board, build_side_skirts,
            build_front_fender, build_rear_fender, build_handle_cover, build_meter, build_mirrors]
