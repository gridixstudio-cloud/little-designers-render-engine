"""Create a lightweight procedural Piko blockout animation.

This is a geometry prototype, NOT the final Piko character or a production rig.
Uses Blender Workbench to keep headless CPU rendering lightweight.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector


def args_after_separator():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="renders/piko-prototype.mp4")
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--fps", type=int, default=12)
    return parser.parse_args(raw)


def material(name, color, roughness=0.72):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    return mat


def uv_sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cube(name, location, scale, mat, bevel=0.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("SoftEdges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def main():
    args = args_after_separator()
    seconds = max(5.0, min(args.seconds, 10.0))
    fps = max(12, min(args.fps, 12))
    end_frame = int(seconds * fps)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    blue = material("PastelBlueShirt", (0.24, 0.55, 0.82))
    cream = material("CreamApron", (0.88, 0.80, 0.63))
    brown = material("BrownHair", (0.16, 0.075, 0.035))
    skin = material("WarmSkin", (0.72, 0.43, 0.29))
    dark = material("DarkClothes", (0.07, 0.08, 0.12))
    white = material("EyeWhite", (0.96, 0.94, 0.86))
    iris = material("BrownEyes", (0.12, 0.055, 0.025))
    backdrop = material("Backdrop", (0.075, 0.11, 0.17))

    root = bpy.data.objects.new("PikoRoot", None)
    bpy.context.collection.objects.link(root)

    torso = cube("Piko_Torso", (0, 0, 1.55), (0.92, 0.55, 1.0), blue)
    cube("Piko_Apron", (0, -0.29, 1.42), (0.63, 0.08, 0.67), cream).parent = root
    cube("Apron_Pocket", (0, -0.345, 1.38), (0.25, 0.035, 0.18), cream, 0.02).parent = root
    head = uv_sphere("Piko_Head", (0, 0, 2.45), (0.68, 0.58, 0.67), skin)
    hair = uv_sphere("Piko_Hair", (0, 0.02, 2.82), (0.70, 0.60, 0.38), brown)
    uv_sphere("Piko_Forelock", (-0.18, -0.48, 2.98), (0.22, 0.20, 0.34), brown).parent = root
    uv_sphere("Eye_L", (-0.24, -0.52, 2.52), (0.13, 0.07, 0.16), white).parent = root
    uv_sphere("Eye_R", (0.24, -0.52, 2.52), (0.13, 0.07, 0.16), white).parent = root
    uv_sphere("Iris_L", (-0.24, -0.588, 2.51), (0.065, 0.035, 0.09), iris).parent = root
    uv_sphere("Iris_R", (0.24, -0.588, 2.51), (0.065, 0.035, 0.09), iris).parent = root
    cube("Shorts", (0, 0.02, 0.92), (0.78, 0.48, 0.35), dark).parent = root

    parts = [torso, head, hair]
    for obj in parts:
        obj.parent = root

    arms = []
    for side, x in (("L", -0.60), ("R", 0.60)):
        arm = uv_sphere(f"Arm_{side}", (x, 0, 1.78), (0.18, 0.20, 0.48), blue)
        arm.parent = root
        arms.append(arm)

    feet = []
    for side, x in (("L", -0.23), ("R", 0.23)):
        foot = uv_sphere(f"Shoe_{side}", (x, -0.08, 0.55), (0.22, 0.34, 0.13), dark)
        foot.parent = root
        feet.append(foot)

    cube("Ground", (0, 0, 0.25), (200, 200, 0.2), backdrop, 0)

    for frame, angle in ((1, -7), (end_frame, 7)):
        root.location = (0, 0, 0)
        root.rotation_euler.z = math.radians(angle)
        root.keyframe_insert(data_path="location", frame=frame)
        root.keyframe_insert(data_path="rotation_euler", frame=frame)

    for index, arm in enumerate(arms):
        sign = -1 if index == 0 else 1
        for frame, angle in ((1, -0.20), (end_frame // 2, 0.55 * sign), (end_frame, -0.20)):
            arm.rotation_euler.x = angle
            arm.keyframe_insert(data_path="rotation_euler", frame=frame)

    for foot in feet:
        for frame, zoff in ((1, 0), (end_frame // 4, 0.10), (end_frame // 2, 0), (3 * end_frame // 4, 0.10), (end_frame, 0)):
            foot.location.z = 0.55 + zoff
            foot.keyframe_insert(data_path="location", frame=frame)

    bpy.ops.object.camera_add(location=(4.7, -8.8, 3.1))
    camera = bpy.context.object
    camera.name = "PortraitCamera"
    direction = Vector((0, 0, 1.65)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4.5
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = end_frame
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.fps = fps

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)
    output_stem = os.path.splitext(os.path.basename(output_path))[0]
    frames_dir = os.path.join(output_dir, output_stem + "_frames")
    os.makedirs(frames_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    scene.render.use_file_extension = True

    scene.frame_set(1)
    bpy.ops.render.render(animation=True)
    print(f"RENDER_DONE: {frames_dir}")


if __name__ == "__main__":
    main()
