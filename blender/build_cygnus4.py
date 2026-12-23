# -*- coding: utf-8 -*-
"""
勁戰四代拆裝學徒 — 用 Blender 建立整台車的 3D 模型

在專案根目錄執行：
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --factory-startup --python blender/build_cygnus4.py -- [選項]

選項：
  --preview DIR   另外算幾張預覽圖到 DIR
  --views a,b     只算指定角度（left,right,front3q,front3ql,rear3q,rear3ql,front,top,nose,hero,tail,lamp,wheel,cockpit）
  --paint NAME    預覽用車色（blue / yellow / white / red / grey / black）
  --samples N     預覽取樣數（預設 24）
  --no-export     不匯出 glTF
  --no-draco      不用 Draco 壓縮（檔案約大 5 倍，但遊戲不必另外下載解碼器）
  --size WxH      預覽圖尺寸（預設 1280x860）
  --hq            預覽圖改用 Cycles 算（較慢、品質最好）
  --cpu           --hq 時不要用顯示卡
  --from-blend    不重建，直接用上次存好的 cygnus4.blend 算預覽圖
  --no-ao         不烘焙 AO（快速試形狀時用）
  --ao-samples N  AO 取樣數（預設 48）

輸出：
  models/cygnus4.glb      遊戲讀取的模型（線上版用 fetch 讀）
  models/cygnus4.glb.js   同一份模型的 base64 版本（直接雙擊 index.html 時用）
  blender/cygnus4.blend   可以用 Blender 打開來修改

模型結構（遊戲依名稱對應）：
  scooter               根節點
    <零件 ID>           每個零件一個空物件，維持在原點、不旋轉；網格用車體座標
      a_<零件>_<動畫>   會動的節點，自訂屬性 anim 標明用途（crank、frontWheel…）
  材質名稱與 js/geo.js 的 CY.M 相同，遊戲載入後換成自己的材質。
"""
import os
import re
import sys
import math
import time
import base64
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import cylib  # noqa: E402
from cylib import toB, V, argval, ARGV, ROOTDIR  # noqa: E402
import parts_body  # noqa: E402
import parts_chassis  # noqa: E402
import parts_engine  # noqa: E402
import parts_drive  # noqa: E402
import parts_misc  # noqa: E402

# 由遊戲程式即時產生、不放進模型的零件（會隨變速比變形）
PROCEDURAL = {'v_belt', 'cam_chain'}


def part_ids():
    src = open(os.path.join(ROOTDIR, 'js', 'parts-data.js'), encoding='utf-8').read()
    start = src.index('const P = [')
    return re.findall(r"\{\s*id:\s*'([a-z0-9_]+)'", src[start:])


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    col = bpy.data.collections.new('Cygnus4')
    sc.collection.children.link(col)
    cylib.COL = col
    root = bpy.data.objects.new('scooter', None)
    root.empty_display_size = 0.2
    col.objects.link(root)
    cylib.ROOT = root
    return root


def build_all():
    ok, failed = [], []
    for mod in (parts_body, parts_chassis, parts_engine, parts_drive, parts_misc):
        for fn in mod.BUILDERS:
            t0 = time.time()
            try:
                fn()
                ok.append(fn.__name__)
            except Exception:
                failed.append(fn.__name__)
                print('!! 建模失敗', fn.__name__)
                traceback.print_exc()
            dt = time.time() - t0
            if dt > 2:
                print('   %s 花了 %.1f 秒' % (fn.__name__, dt))
    return ok, failed


def stats():
    dg = bpy.context.evaluated_depsgraph_get()
    tv = tt = 0
    per = {}
    for o in cylib.COL.all_objects:
        if o.type != 'MESH':
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        tv += len(me.vertices)
        tt += nt
        p = o
        while p.parent and p.parent.name != 'scooter':
            p = p.parent
        per[p.name] = per.get(p.name, 0) + nt
        oe.to_mesh_clear()
    return tv, tt, per


# ---------------- 預覽 ----------------
VIEWS = {
    'left': ((-0.05, 0.62, -3.5), (-0.05, 0.60, 0.0), 40),
    'right': ((-0.05, 0.62, 3.5), (-0.05, 0.60, 0.0), 40),
    'front3q': ((2.35, 1.05, 1.75), (0.05, 0.55, 0.0), 40),
    'front3ql': ((2.35, 1.0, -1.85), (0.05, 0.55, 0.0), 40),
    'rear3q': ((-2.45, 1.15, 2.05), (-0.08, 0.60, 0.0), 40),
    'front': ((3.2, 0.78, 0.0), (0.0, 0.6, 0.0), 60),
    'top': ((0.0, 3.6, 0.01), (0.0, 0.5, 0.0), 36),
    'nose': ((1.75, 1.05, 0.95), (0.45, 0.80, 0.0), 50),
    'hero': ((2.95, 0.95, 2.75), (-0.04, 0.60, 0.0), 46),      # 同原廠型錄照的右前方低角度
    'rear3ql': ((-2.45, 1.10, -2.15), (-0.08, 0.60, 0.0), 40),
    'lamp': ((-1.42, 0.98, 0.78), (-0.76, 0.755, 0.04), 60),
    'tail': ((-1.95, 1.05, 1.15), (-0.62, 0.68, 0.0), 50),
    'wheel': ((1.45, 0.42, 1.15), (0.66, 0.30, 0.0), 50),
    'cockpit': ((-0.75, 1.62, 0.42), (0.24, 0.98, 0.0), 44),
}


def setup_preview(paint):
    sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in argval('--size', '1280x860').split('x')]
    sc.render.film_transparent = False
    try:
        sc.eevee.taa_render_samples = int(argval('--samples', '24'))
    except Exception:
        pass
    for attr, val in (('use_shadows', True), ('use_raytracing', True)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception:
            pass
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    w = bpy.data.worlds.new('studio')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.70, 0.76, 0.85, 1)
    bg.inputs[1].default_value = 0.10
    pcol = bpy.data.collections.new('Studio')
    sc.collection.children.link(pcol)
    # 地板與背景連成一片的弧形棚（圍一圈，從哪個角度拍都沒有接縫）
    prof = [(0.0, 0.0), (3.2, 0.0), (4.6, 0.0)]
    prof += [(4.6 + 2.2 * math.sin(a), 2.2 - 2.2 * math.cos(a)) for a in (math.pi / 2 * k / 14 for k in range(1, 15))] + [(6.8, 7.5)]
    seg = 96
    verts = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for r, z in prof for k in range(seg)]
    faces = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(prof) - 1) for k in range(seg)]
    me = bpy.data.meshes.new('floor')
    me.from_pydata(verts, [], faces)
    for poly in me.polygons:
        poly.use_smooth = True
    fl = bpy.data.objects.new('floor', me)
    fm = bpy.data.materials.new('floorMat')
    fm.use_nodes = True
    b = fm.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.105, 0.110, 0.120, 1)
    b.inputs['Roughness'].default_value = 0.42
    me.materials.append(fm)
    pcol.objects.link(fl)

    def light(name, loc, tgt, energy, sx, sy, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy, ld.color = energy, color
        ld.shape, ld.size, ld.size_y = 'RECTANGLE', sx, sy
        o = bpy.data.objects.new(name, ld)
        o.location = toB(V(*loc))
        o.rotation_euler = (toB(V(*tgt)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False
        pcol.objects.link(o)
    # 頂部長條柔光箱拉出車殼的高光線，兩側主燈，前後各一道輪廓光
    light('top', (0.1, 3.4, 0.0), (0.0, 0.5, 0.0), 210, 3.4, 1.1)
    light('keyR', (2.6, 2.3, 3.2), (0.1, 0.6, 0.0), 190, 1.6, 1.9)
    light('keyL', (1.2, 2.0, -3.8), (0.0, 0.6, 0.0), 120, 2.6, 1.5, (0.93, 0.96, 1.0))
    light('rear', (-3.7, 2.0, 1.3), (-0.4, 0.6, 0.0), 120, 1.2, 2.0)
    light('front', (4.0, 1.1, -0.6), (0.6, 0.6, 0.0), 45, 0.7, 2.2)
    cam_d = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cam_d)
    pcol.objects.link(cam)
    sc.camera = cam
    aim(cam, 'front3q')
    return cam


def aim(cam, name):
    pos, tgt, lens = VIEWS[name]
    cam.location = toB(V(*pos))
    d = toB(V(*tgt)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens


def dress_materials():
    """只給算圖用（不匯出）：塑膠咬花、皮紋、金屬漆片、霧面橡膠"""
    def bump(name, scale, strength, dist=0.0004, kind='ShaderNodeTexNoise'):
        m = cylib.MAT.get(name)
        if m is None:
            return
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        co, tx, bp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new(kind), nt.nodes.new('ShaderNodeBump')
        tx.inputs['Scale'].default_value = scale
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = strength, dist
        nt.links.new(co.outputs['Object'], tx.inputs['Vector'])
        nt.links.new(tx.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    for n in ('plastic', 'plasticSolid', 'grey'):
        bump(n, 900, 0.35)
    bump('seat', 420, 0.55, 0.0008, 'ShaderNodeTexVoronoi')
    bump('rubber', 700, 0.3)
    bump('tireTread', 500, 0.25)
    for n in ('cast', 'castDark', 'case'):
        bump(n, 650, 0.35)


def use_gpu():
    """有支援的顯示卡就用它算圖（快很多），沒有就回到 CPU"""
    if '--cpu' in ARGV:
        return False
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
    except KeyError:
        return False
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            pr.compute_device_type = kind
            pr.get_devices()
        except Exception:
            continue
        found = [d for d in pr.devices if d.type == kind]
        if found:
            for d in pr.devices:
                d.use = d.type == kind
            print('算圖裝置：%s（%s）' % (found[0].name, kind))
            return True
    return False


def render_saved():
    """--from-blend：不重建，直接打開存好的 cygnus4.blend 算預覽圖"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'cygnus4.blend'))
    cylib.MAT.update({m.name: m for m in bpy.data.materials})
    if argval('--paint'):
        hexc, metal, rough, coat = cylib.PAINTS[argval('--paint')]
        b = cylib.MAT['paint'].node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*[cylib.srgb_to_lin(((hexc >> k) & 255) / 255.0) for k in (16, 8, 0)], 1.0)
        b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = metal, rough
        b.inputs['Coat Weight'].default_value = coat
    views = (argval('--views') or 'left,front3q,rear3q,front').split(',')
    render_views(os.path.abspath(argval('--preview') or 'preview'), views)


def render_views(outdir, views):
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    cam = sc.camera
    dress_materials()
    if '--hq' in ARGV:
        # 高品質預覽：Cycles 路徑追蹤 + 降噪（存檔的 .blend 仍是 Eevee，打開就能快速預覽）
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'GPU' if use_gpu() else 'CPU'
        sc.cycles.samples = int(argval('--samples', '128'))
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 8
    for name in views:
        if name not in VIEWS:
            continue
        aim(cam, name)
        sc.render.filepath = os.path.join(outdir, 'view_%s.png' % name)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print('預覽 %s：%.1f 秒' % (name, time.time() - t0))


# ---------------- 烘焙 AO ----------------
def is_under(o, top):
    p = o.parent
    while p is not None:
        if p == top:
            return True
        p = p.parent
    return False


def bake_ao(samples=48, dist=0.10, floor_val=0.18):
    """每個零件單獨烘一次環境光遮蔽（拆下來的零件不會留下鄰件的陰影），存成頂點色 'AO'。
    遊戲用它壓暗縫隙裡的環境光與反射。烘焙前先套用修改器（厚度、導角），讓頂點對得上。"""
    t0 = time.time()
    sc = bpy.context.scene
    old_engine = sc.render.engine
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.light_settings.distance = dist
    meshes = [o for o in cylib.COL.all_objects if o.type == 'MESH']
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        if len(o.modifiers):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            old = o.data
            o.modifiers.clear()
            o.data = me
            if old.users == 0:
                bpy.data.meshes.remove(old)
    for o in meshes:
        ca = o.data.color_attributes
        a = ca.get('AO') or ca.new('AO', 'BYTE_COLOR', 'POINT')
        ca.active_color = a
        ca.render_color_index = ca.active_color_index
    groups = {pid: [o for o in meshes if is_under(o, pe)] for pid, pe in cylib.PARTS.items()}
    vl = bpy.context.view_layer
    n = 0
    for pid, objs in groups.items():
        if not objs:
            continue
        keep = set(objs)
        for o in meshes:
            o.hide_render = o not in keep
            o.select_set(o in keep)
        vl.objects.active = objs[0]
        try:
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            n += 1
        except Exception as e:
            print('AO 烘焙失敗', pid, e)
    for o in meshes:
        o.hide_render = False
        o.select_set(False)
        # 0 不要全黑：留一點底光，數值寫回 RGB（遊戲只讀 R）
        a = o.data.color_attributes['AO']
        for d in a.data:
            v = floor_val + (1 - floor_val) * d.color[0]
            d.color = (v, v, v, 1.0)
    sc.render.engine = old_engine
    print('AO：%d 個零件，%.1f 秒' % (n, time.time() - t0))


# ---------------- 匯出 ----------------
def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in cylib.COL.all_objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = cylib.ROOT
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_extras=True,
              export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
              export_cameras=False, export_lights=False, export_animations=False,
              export_vertex_color='ACTIVE')
    if '--no-draco' not in ARGV:
        kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                  export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=10)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print('匯出參數不相容，改用基本參數：', e)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_extras=True, export_yup=True)
    return os.path.getsize(path)


def main():
    t0 = time.time()
    if '--from-blend' in ARGV:
        render_saved()
        print('完成，共 %.1f 秒' % (time.time() - t0))
        return
    paint = argval('--paint', 'blue')
    reset_scene()
    cylib.build_materials(paint)
    ok, failed = build_all()
    ids = part_ids()
    built = set(cylib.PARTS.keys())
    missing = [i for i in ids if i not in built and i not in PROCEDURAL]
    extra = [i for i in built if i not in ids]
    tv, tt, per = stats()
    print('=' * 60)
    print('零件：%d / %d（另有 %d 個由程式產生）' % (len(built), len(ids), len(PROCEDURAL)))
    if missing:
        print('缺少：', ', '.join(missing))
    if extra:
        print('多出（名稱對不上）：', ', '.join(extra))
    if failed:
        print('失敗：', ', '.join(failed))
    print('頂點 %d、三角面 %d' % (tv, tt))
    top = sorted(per.items(), key=lambda kv: -kv[1])[:12]
    print('面數最多：', ', '.join('%s %d' % kv for kv in top))
    if '--no-ao' not in ARGV:
        bake_ao(int(argval('--ao-samples', '48')))
    os.makedirs(os.path.join(ROOTDIR, 'models'), exist_ok=True)
    blend = os.path.join(HERE, 'cygnus4.blend')
    if '--no-export' not in ARGV:
        glb = os.path.join(ROOTDIR, 'models', 'cygnus4.glb')
        size = export_glb(glb)
        with open(glb, 'rb') as f:
            b64 = base64.b64encode(f.read()).decode('ascii')
        with open(os.path.join(ROOTDIR, 'models', 'cygnus4.glb.js'), 'w', encoding='utf-8') as f:
            f.write('// 由 blender/build_cygnus4.py 產生，請勿手動修改。直接雙擊 index.html（file://）時用這份。\n')
            f.write('window.CY_MODEL_B64="%s";\n' % b64)
        print('GLB：%.2f MB' % (size / 1048576))
    # 打開 .blend 就有燈光、地板和相機，按 F12 即可算圖
    setup_preview(paint)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    prev = argval('--preview')
    if prev:
        views = (argval('--views') or 'left,front3q,rear3q,front').split(',')
        render_views(os.path.abspath(prev), views)
    print('完成，共 %.1f 秒' % (time.time() - t0))


main()
