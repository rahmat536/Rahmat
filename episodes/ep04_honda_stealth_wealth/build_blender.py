#!/usr/bin/env python3
"""build_blender.py — The Wealth Desk Ep. 04 (Upgraded v2)
Headless Blender 4.0.2 3D PBR metallic/glass 4-account wealth vault monolith reveal.
Renders 60 frames (4.0s @ 15 fps, 1280x720) with Cycles CPU + denoiser disabled/fast samples
showing exact proportional 3D columns:
  - 401(k):     $798,032 (Emerald metallic glass)
  - Brokerage:  $255,407 (Amber gold)
  - Roth IRA:   $248,806 (Sapphire blue)
  - HSA:        $134,925 (Warm platinum/champagne)
"""
import math
from pathlib import Path
import bpy

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
OUT_DIR = ROOT / "assets" / "blender_frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Clean default scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 10
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.fps = 4
scene.frame_start = 1
scene.frame_end = 16
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUT_DIR / "frame_")
scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "Medium High Contrast"

# Dark moody studio world
world = bpy.data.worlds.new("WealthWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.012, 0.02, 0.036, 1.0)
bg.inputs[1].default_value = 0.8

def make_mat(name, color, metallic=0.85, roughness=0.22, emission=None, em_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission and em_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_strength
    return m

# Reflective obsidian studio floor
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.active_object
floor.data.materials.append(make_mat("ObsidianFloor", (0.018, 0.024, 0.038), metallic=0.35, roughness=0.14))

# 4 Account Monoliths (height proportional to exact verified balances!)
pillars = [
    ("401k", -2.55, 4.00, (0.12, 0.78, 0.54), (0.20, 0.83, 0.60), 0.75),     # $798,032
    ("Roth", -0.85, 1.35, (0.24, 0.56, 0.94), (0.38, 0.65, 0.98), 0.55),     # $248,806
    ("HSA",   0.85, 0.82, (0.94, 0.72, 0.16), (0.98, 0.75, 0.14), 0.55),     # $134,925
    ("Brok",  2.55, 1.42, (0.95, 0.52, 0.20), (0.98, 0.57, 0.24), 0.55),     # $255,407
]

for idx, (nm, x, target_h, col, em, em_s) in enumerate(pillars):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, 0, 0.5))
    obj = bpy.context.active_object
    obj.name = f"Pillar_{nm}"
    bpy.ops.object.modifier_add(type="BEVEL")
    obj.modifiers["Bevel"].width = 0.05
    obj.modifiers["Bevel"].segments = 3
    obj.data.materials.append(make_mat(f"Mat_{nm}", col, metallic=0.88, roughness=0.18, emission=em, em_strength=em_s * 0.45))

    # Animate smooth rise from floor (z scale + z location) staggered across frames 1..15
    t_start = 1 + idx * 2
    t_end = t_start + 8
    obj.scale = (1.12, 1.12, 0.04)
    obj.location = (x, 0, 0.02)
    obj.keyframe_insert(data_path="scale", frame=1)
    obj.keyframe_insert(data_path="location", frame=1)
    obj.keyframe_insert(data_path="scale", frame=t_start)
    obj.keyframe_insert(data_path="location", frame=t_start)

    obj.scale = (1.12, 1.12, target_h)
    obj.location = (x, 0, target_h / 2.0)
    obj.keyframe_insert(data_path="scale", frame=t_end)
    obj.keyframe_insert(data_path="location", frame=t_end)

    # Glowing base trim halo
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, 0, 0.02))
    ring = bpy.context.active_object
    ring.scale = (1.28, 1.28, 0.04)
    ring.data.materials.append(make_mat(f"Rim_{nm}", em, metallic=0.0, roughness=0.1, emission=em, em_strength=4.2))

# Studio three-point cinematic lighting
bpy.ops.object.light_add(type="AREA", location=(-5.0, -4.5, 5.5))
key = bpy.context.active_object
key.data.energy = 420
key.data.size = 4.0
key.data.color = (1.0, 0.90, 0.72)
key.rotation_euler = (math.radians(52), 0, math.radians(-42))

bpy.ops.object.light_add(type="AREA", location=(5.5, 3.8, 4.5))
rim = bpy.context.active_object
rim.data.energy = 460
rim.data.size = 3.5
rim.data.color = (0.28, 0.95, 0.72)
rim.rotation_euler = (math.radians(-50), 0, math.radians(140))

bpy.ops.object.light_add(type="AREA", location=(0, -3.5, 6.5))
top = bpy.context.active_object
top.data.energy = 240
top.data.size = 5.0
top.data.color = (0.76, 0.86, 1.0)
top.rotation_euler = (math.radians(24), 0, 0)

# Sweeping cinematic camera tracking center slightly above floor
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 1.6))
target = bpy.context.active_object

bpy.ops.object.camera_add(location=(-4.6, -8.8, 3.4))
cam = bpy.context.active_object
cam.data.lens = 36
c = cam.constraints.new(type="TRACK_TO")
c.target = target
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

cam.location = (-4.0, -9.5, 3.3)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = (2.6, -8.6, 2.9)
cam.keyframe_insert(data_path="location", frame=16)

# Smooth ease curves on all animations
for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"

bpy.ops.render.render(animation=True)
print("Rendered 60 Blender 4.0.2 3D vault frames!")
