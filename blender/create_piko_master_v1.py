"""Build Piko Character V1 from the approved master-design description.

This is a first proportion/material blockout for visual review, not a finished sculpt.
The private master reference image is intentionally NOT stored in this public repo.
"""
import argparse
import math
import os
import sys
import bpy
from mathutils import Vector


def cli():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", default="piko-character-output")
    return p.parse_args(raw)


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


def smooth(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj


def uv(name, loc, scale, material, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    return smooth(o)


def rounded_box(name, loc, dims, material, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("Soft tailored edges", "BEVEL")
        b.width = bevel
        b.segments = 4
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o


def curve_lock(name, points, radius, material):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.resolution_u = 16
    c.bevel_depth = radius
    c.bevel_resolution = 4
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for bp, p in zip(s.bezier_points, points):
        bp.co = p
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def main():
    args = cli()
    out = os.path.abspath(args.output_dir)
    os.makedirs(out, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    skin = mat("Piko | warm peach skin", (1.0, 0.78, 0.66))
    hair = mat("Piko | chestnut brown hair", (0.14, 0.052, 0.025))
    hair_hi = mat("Piko | warm hair highlights", (0.30, 0.13, 0.065))
    shirt = mat("Piko | pale aqua shirt", (0.64, 0.84, 0.81))
    apron = mat("Piko | warm ivory apron", (0.98, 0.93, 0.82))
    apron_edge = mat("Piko | apron seam", (0.88, 0.81, 0.68))
    shorts = mat("Piko | charcoal shorts", (0.20, 0.23, 0.24))
    shoes = mat("Piko | black shoes", (0.055, 0.06, 0.065))
    white = mat("Piko | eye whites", (1.0, 0.98, 0.92))
    iris = mat("Piko | deep brown irises", (0.20, 0.085, 0.035))
    pupil = mat("Piko | pupils", (0.035, 0.02, 0.012))
    blush = mat("Piko | rosy cheeks", (1.0, 0.43, 0.39))

    root = bpy.data.objects.new("PIKO_MASTER_V1_ROOT", None)
    bpy.context.collection.objects.link(root)

    # Childlike silhouette: large head, compact torso, short limbs.
    body = uv("Torso | aqua shirt", (0, 0, 1.62), (0.53, 0.36, 0.57), shirt)
    neck = uv("Neck", (0, -0.005, 2.08), (0.19, 0.18, 0.20), skin)
    head = uv("Head | master proportion", (0, 0, 2.70), (0.76, 0.62, 0.78), skin, 48, 32)
    for o in (body, neck, head):
        o.parent = root

    # Ears and facial features face toward -Y.
    for side, x in (("L", -0.76), ("R", 0.76)):
        uv("Ear_"+side, (x, -0.005, 2.66), (0.18, 0.15, 0.23), skin).parent = root
        uv("Ear inner_"+side, (x, -0.137, 2.66), (0.075, 0.025, 0.12), blush).parent = root
        ex = x * 0.39
        uv("Eye white_"+side, (ex, -0.555, 2.78), (0.205, 0.105, 0.255), white).parent = root
        uv("Iris_"+side, (ex, -0.647, 2.775), (0.132, 0.052, 0.17), iris).parent = root
        uv("Pupil_"+side, (ex, -0.691, 2.775), (0.078, 0.028, 0.115), pupil).parent = root
        uv("Eye sparkle_"+side, (ex-0.035, -0.718, 2.84), (0.032, 0.018, 0.043), white).parent = root
        uv("Cheek_"+side, (x*0.48, -0.535, 2.48), (0.16, 0.035, 0.09), blush).parent = root
        curve_lock("Eyebrow_"+side, [(ex-0.16,-0.57,3.08),(ex,-0.60,3.13),(ex+0.16,-0.57,3.09)], 0.035, hair)

    uv("Nose", (0, -0.642, 2.59), (0.075, 0.065, 0.055), skin).parent = root
    curve_lock("Gentle smile", [(-0.13,-0.60,2.42),(0,-0.66,2.39),(0.13,-0.60,2.42)], 0.014, hair)

    # Hair cap and layered swept fringe. Curves form recognizable sculptural locks.
    uv("Hair cap", (0, 0.045, 3.22), (0.79, 0.66, 0.48), hair, 48, 28).parent = root
    locks = [
        [(-0.70,-0.35,3.23),(-0.42,-0.61,3.42),(0.02,-0.65,3.40),(0.30,-0.56,3.18)],
        [(-0.75,-0.28,3.12),(-0.45,-0.62,3.25),(-0.18,-0.67,3.16),(0.12,-0.61,3.03)],
        [(-0.40,-0.48,3.46),(-0.18,-0.65,3.58),(0.20,-0.62,3.46),(0.46,-0.48,3.18)],
        [(0.05,-0.49,3.50),(0.34,-0.61,3.53),(0.61,-0.48,3.31),(0.70,-0.32,3.10)],
        [(-0.73,-0.22,3.12),(-0.87,-0.25,3.28),(-0.91,-0.17,3.42)],
        [(0.58,-0.22,3.20),(0.82,-0.19,3.35),(0.91,-0.08,3.48)]
    ]
    for i, pts in enumerate(locks):
        curve_lock("Sculpted fringe lock %02d" % i, pts, 0.075 if i < 4 else 0.065, hair if i%2==0 else hair_hi).parent = root
    # Side/back layered locks to preserve silhouette beyond the front view.
    for side in (-1,1):
        for j in range(3):
            x = side*(0.58 + j*0.055)
            curve_lock("Side hair %s %s"%(side,j), [(x,0.0,3.20-j*0.08),(side*0.78,0.10,2.98-j*0.10),(side*0.70,0.12,2.78-j*0.10)], 0.105, hair if j!=1 else hair_hi).parent = root

    # Shirt collar, sleeves and compact arms.
    uv("Collar left", (-0.13,-0.32,2.04), (0.18,0.07,0.14), apron).parent = root
    uv("Collar right", (0.13,-0.32,2.04), (0.18,0.07,0.14), apron).parent = root
    for side, x in (("L",-0.57),("R",0.57)):
        sleeve = uv("Sleeve_"+side, (x,0,1.87), (0.23,0.31,0.25), shirt)
        arm = uv("Arm_"+side, (x*1.17,-0.015,1.47), (0.145,0.16,0.42), skin)
        hand = uv("Hand_"+side, (x*1.18,-0.035,1.17), (0.16,0.15,0.17), skin)
        for o in (sleeve,arm,hand): o.parent = root

    # Apron body, straps, top bib, pockets, stitching and buttons.
    rounded_box("Apron | main skirt", (0,-0.385,1.48), (0.91,0.13,0.78), apron, 0.13).parent = root
    rounded_box("Apron | bib", (0,-0.405,1.91), (0.58,0.12,0.42), apron, 0.09).parent = root
    for side,x in (("L",-0.22),("R",0.22)):
        strap = rounded_box("Apron strap_"+side,(x,-0.37,2.06),(0.12,0.10,0.40),apron,0.045)
        strap.rotation_euler.y = -0.18 if side=="L" else 0.18
        strap.parent = root
        uv("Apron button_"+side,(x,-0.475,1.91),(0.055,0.025,0.055),apron_edge).parent = root
        rounded_box("Apron pocket_"+side,(x*1.42,-0.466,1.34),(0.27,0.035,0.22),apron_edge,0.035).parent = root
        rounded_box("Pocket inset_"+side,(x*1.42,-0.49,1.35),(0.235,0.018,0.18),apron,0.025).parent = root

    # Shorts, legs and rounded black shoes.
    rounded_box("Shorts", (0,0.0,0.98), (0.77,0.42,0.38), shorts, 0.12).parent = root
    for side,x in (("L",-0.23),("R",0.23)):
        leg = uv("Leg_"+side,(x,0,0.68),(0.16,0.18,0.34),skin)
        shoe = uv("Shoe_"+side,(x,-0.12,0.35),(0.24,0.38,0.17),shoes)
        sole = uv("Sole_"+side,(x,-0.13,0.235),(0.245,0.38,0.055),shorts)
        for o in (leg,shoe,sole): o.parent = root

    # Simple studio stage, camera and lights.
    floor_mat = mat("Warm studio background", (0.84,0.82,0.77))
    rounded_box("Stage floor",(0,0,-0.02),(200,200,0.10),floor_mat,0)
    bpy.ops.object.camera_add(location=(0,-9.5,2.15))
    camera=bpy.context.object
    camera.name="Piko | front portrait camera"
    camera.rotation_euler=(Vector((0,-0.02,1.78))-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type="ORTHO"
    camera.data.ortho_scale=4.05
    bpy.context.scene.camera=camera

    scene=bpy.context.scene
    scene.render.engine="BLENDER_WORKBENCH"
    scene.display.shading.light="STUDIO"
    scene.display.shading.studio_light="paint.sl"
    scene.display.shading.show_specular_highlight=True
    scene.display.shading.color_type="MATERIAL"
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type="BOTH"
    scene.render.resolution_x=900
    scene.render.resolution_y=1200
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=os.path.join(out,"piko-character-v2.png")
    scene.camera.data.lens=50
    scene.render.film_transparent=False
    scene.world.color=(0.8,0.8,0.8)

    # Save editable Blender project and a front-view review render.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"piko-character-v2.blend"))
    scene.frame_set(1)
    bpy.ops.render.render(write_still=True)
    print("PIKO_V2_DONE: "+out)


if __name__=="__main__":
    main()
