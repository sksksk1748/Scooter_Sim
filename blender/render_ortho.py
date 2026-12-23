# -*- coding: utf-8 -*-
"""比對用：打開 cygnus4.blend，用正交相機從側面／正面算一張透明背景的圖。

  blender -b blender/cygnus4.blend --python blender/render_ortho.py -- OUT.png SIDE CX CY SCALE W H
  SIDE：right（從右側看）、left、front、rear
  或：-- OUT.png persp PX PY PZ TX TY TZ LENS W H（透視相機，遊戲座標）
  或：-- OUT.png cam CAM.json W H（照片解出來的相機：位置、yaw/pitch/roll、焦距 px、主點）
  最後加 lines 只畫輪廓線
  CX, CY：畫面中心的車體座標（公尺）；SCALE：畫面寬度涵蓋幾公尺
"""
import sys
import math
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
out, side = a[0], a[1]
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name == 'floor':
        o.hide_render = True
cam = sc.camera
cam.data.clip_end = 50
if side == 'persp':
    # persp PX PY PZ TX TY TZ LENS W H：相機位置、注視點（遊戲座標）、焦距 mm
    f = [float(v) for v in a[2:9]]
    w, h = int(a[9]), int(a[10])
    cam.data.type = 'PERSP'
    cam.data.lens = f[6]
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36
    pos = Vector((f[0], -f[2], f[1]))
    d = Vector((f[3], -f[5], f[4])) - pos
elif side == 'cam':
    import json
    from mathutils import Matrix
    c = json.load(open(a[2]))
    c = c['cam'] if isinstance(c, dict) else c
    w, h = int(a[3]), int(a[4])
    yaw, pit, rol = c[3:6]
    fw = Vector((math.cos(pit) * math.cos(yaw), math.sin(pit), math.cos(pit) * math.sin(yaw)))
    r0 = fw.cross(Vector((0, 1, 0))).normalized()
    u0 = r0.cross(fw)
    r1, u1 = r0 * math.cos(rol) + u0 * math.sin(rol), u0 * math.cos(rol) - r0 * math.sin(rol)
    B = lambda v: Vector((v.x, -v.z, v.y))
    camM = Matrix((B(r1), B(u1), B(-fw))).transposed()
    pos, d = B(Vector(c[0:3])), None
    cam.data.type, cam.data.sensor_fit, cam.data.sensor_width = 'PERSP', 'HORIZONTAL', 36
    cam.data.lens = c[6] / w * 36
    cam.data.shift_x, cam.data.shift_y = (w / 2 - c[7]) / w, (h / 2 - c[8]) / w
else:
    cx, cy, scale = float(a[2]), float(a[3]), float(a[4])
    w, h = int(a[5]), int(a[6])
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = scale
# 遊戲座標 (x, y, z) → Blender (x, -z, y)
if side in ('persp', 'cam'):
    pass
elif side == 'right':
    pos, d = Vector((cx, -5.0, cy)), Vector((0, 1, 0))      # 從遊戲 +z 往 -z 看
elif side == 'left':
    pos, d = Vector((cx, 5.0, cy)), Vector((0, -1, 0))
elif side == 'front':
    pos, d = Vector((5.0, -cx, cy)), Vector((-1, 0, 0))     # cx 當作遊戲 z
else:
    pos, d = Vector((-5.0, cx, cy)), Vector((1, 0, 0))
cam.location = pos
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if d is not None else camM.to_euler()
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
if 'lines' in a:
    # 只畫輪廓線（表面挖空），疊在照片上比對
    hold = bpy.data.materials.new('holdout')
    hold.use_nodes = True
    nt = hold.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    ho = nt.nodes.new('ShaderNodeHoldout')
    mo = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(ho.outputs[0], mo.inputs[0])
    vl = sc.view_layers[0]
    vl.material_override = hold
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    sc.render.line_thickness = 1.6
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(150)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('lines')
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new('red')
    ls.linestyle.color = (1.0, 0.05, 0.05)
    ls.linestyle.thickness = 1.6
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
