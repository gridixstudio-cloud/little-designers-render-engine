"""Create a simple procedural Piko blockout animation.

This is a geometry prototype, NOT the final Piko character or a production rig.
Requires Blender 4.x. Output is an MP4 via Blender's FFmpeg video encoder.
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
    parser.add_argument("--seconds", type=float, default=8.0)
    parser.add_argument("--fps", type=int, default=24)
    return parser.parse_args(raw)


def material(name, color, roughness=0.72):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def uv_sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cube(name, location, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("SoftEdges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("WeightedNormals", "WEIGHTED_NORMAL")
    return obj


def key_location(obj, frame, location):
    obj.location = location
    obj.keyframe_insert(data_path="location", frame=frame)


def main():
    args = args_after_separator()
    seconds = max(5.0, min(args.seconds, 10.0))
    fps = max(12, min(args.fps, 30))
    end_frame = int(seconds * fps)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    # Palette loosely follows the existing written Piko design brief.
    blue = material("PastelBlueShirt", (0.24, 0.55, 0.82))
    cream = material("CreamApron", (0.88, 0.80, 0.63))
    brown = material("BrownHair", (0.16, 0.075, 0.035))
    skin = material("WarmSkin", (0.72, 0.43, 0.29))
    dark = material("DarkClothes", (0.07, 0.08, 0.12))
    white = material("EyeWhite", (0.96, 0.94, 0.86))
    iris = material("BrownEyes", (0.12, 0.055, 0.025))
    ground_mat = material("Backdrop", (0.075, 0.11, 0.17))

    root = bpy.data.objects.new("PikoRoot", None)
    bpy.context.collection.objects.link(root)

    torso = cube("Piko_Torso", (0, 0, 1.55), (0.92, 0.55, 1.0), blue, 0.18)
    apron = cube("Piko_Apron", (0, -0.29, 1.42), (0.63, 0.08, 0.67), cream, 0.07)
    pocket = cube("Apron_Pocket", (0, -0.345, 1.38), (0.25, 0.035, 0.18), cream, 0.025)
    head = uv_sphere("Piko_Head", (0, 0, 2.45), (0.68, 0.58, 0.67), skin)
    hair = uv_sphere("Piko_Hair", (0, 0.02, 2.82), (0.70, 0.60, 0.38), brown)
    forelock = uv_sphere("Piko_Forelock", (-0.18, -0.48, 2.98), (0.22, 0.20, 0.34), brown)
    left_eye = uv_sphere("Eye_L", (-0.24, -0.52, 2.52), (0.13, 0.07, 0.16), white)
    right_eye = uv_sphere("Eye_R", (0.24, -0.52, 2.52), (0.13, 0.07, 0.16), white)
    uv_sphere("Iris_L", (-0.24, -0.588, 2.51), (0.065, 0.035, 0.09), iris)
    uv_sphere("Iris_R", (0.24, -0.588, 2.51), (0.065, 0.035, 0.09), iris)
    cube("Shorts", (0, 0.02, 0.92), (0.78, 0.48, 0.35), dark, 0.08)

    parts = [torso, apron, pocket, head, hair, forelock, left_eye, right_eye]
    for obj in parts:
        obj.parent = root

    # Arms pivot at shoulder; simple hinge motion proves actual geometry movement.
    arms = []
    for side, x in (("L", -0.60), ("R", 0.60)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=(x, 0, 1.78))
        arm = bpy.context.object
        arm.name = f"Arm_{side}"
        arm.scale = (0.18, 0.20, 0.48)
        arm.data.materials.append(blue)
        bpy.ops.object.shade_smooth()
        arm.parent = root
        arms.append(arm)

    # Feet animate slightly to avoid a static turntable-only test.
    feet = []
    for side, x in (("L", -0.23), ("R", 0.23)):
        foot = uv_sphere(f"Shoe_{side}", (x, -0.08, 0.55), (0.22, 0.34, 0.13), dark)
        foot.parent = root
        feet.append(foot)

    # Ground and studio backdrop.
    cube("Ground", (0, 0, 0.25), (200, 200, 0.2), ground_mat, 0.0)

    for frame in (1, end_frame):
        root.location = (0, 0, 0)
        root.keyframe_insert(data_path="location", frame=frame)
        root.rotation_euler.z = math.radians(-7 if frame == 1 else 7)
        root.keyframe_insert(data_path="rotation_euler", frame=frame)

    for index, arm in enumerate(arms):
        sign = -1 if index == 0 else 1
        for frame, angle in ((1, -0.20), (end_frame // 2, 0.55 * sign), (end_frame, -0.20)):
            arm.rotation_euler.x = angle
            arm.keyframe_insert(data_path="rotation_euler", frame=frame)

    for index, foot in enumerate(feet):
        base_z = 0.55
        for frame, zoff in ((1, 0), (end_frame // 4, 0.10), (end_frame // 2, 0), (3 * end_frame // 4, 0.10), (end_frame, 0)):
            foot.location.z = base_z + zoff
            foot.keyframe_insert(data_path="location", frame=frame)

    # Camera: portrait framing, gentle dolly-in.
    bpy.ops.object.camera_add(location=(4.7, -8.8, 3.1))
    camera = bpy.context.object
    camera.name = "PortraitCamera"
    target = Vector((0, 0, 1.65))
    direction = target - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 52
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4.5
    bpy.context.scene.camera = camera
    camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
    camera.data.ortho_scale = 4.1
    camera.data.keyframe_insert(data_path="ortho_scale", frame=end_frame)

    bpy.ops.object.light_add(type="AREA", location=(0, -5, 6))
    key = bpy.context.object
    key.data.energy = 650
    key.data.shape = "DISK"
    key.data.size = 5
    key.rotation_euler = (math.radians(25), 0, 0)

    bpy.ops.object.light_add(type="AREA", location=(4, 2, 4))
    fill = bpy.context.object
    fill.data.energy = 350
    fill.data.size = 4

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = end_frame
    # EEVEE Next is available in Blender 4.2+; fall back for older distro packages.
    available_engines = {
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    }
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        raise RuntimeError(f"No supported EEVEE render engine found: {sorted(available_engines)}")
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.world.color = (0.12, 0.12, 0.12)
    # Render lossless PNG frames; FFmpeg performs MP4 encoding in the workflow.
    # Blender 5.x no longer exposes FFMPEG as an image file format.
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
