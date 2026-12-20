"""studio.py calls build() in a fresh background Blender."""
from pathlib import Path
import sys
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules"))
from portico import kit as common, material as m
from campus.palette import rgb
from jlh_parts import Builder, Part


def campus_geometry(kit, group, src, title):
    # Original world-space solids. The removable lawn uses the preview's scans.
    mapping = {"lawn": "grass", "path": "walk", "curb": "kerb"}
    for key, (color, rough, metal, emission, _) in src["palette"].items():
        if key in mapping:
            continue
        mapping[key] = "old_"+key
        if "old_"+key not in kit.palette:
            m.shade("原体块 · "+key, "old_"+key, rgb(color), rough, metal, emission)
    part = Part()
    for mat, v, f in src["surface"]:
        part.add(mapping[mat], v, f)
    for mat, x, y, z, w, d, h, *angle in src["parts"]:
        part.box(mapping[mat], x-w/2, x+w/2, y-d/2, y+d/2, z-h/2, z+h/2,
                 rot=(0, 0, angle[0]) if angle else None)
    obj = kit.place(group, title, part)
    obj.location = (0, 0, 0)
    obj.rotation_euler.z = 0


def aim(kit, group, name, xyz, target, lens, shift=0, roll=0):
    from mathutils import Quaternion
    cam = kit.b.data.cameras.new(name)
    cam.lens, cam.sensor_width, cam.sensor_fit = lens, 36., "HORIZONTAL"
    cam.clip_start, cam.clip_end, cam.shift_y = .04, 1500., shift
    cam.passepartout_alpha = .96
    obj = kit.link(group, name, cam, xyz)
    view = Vector(kit.world(target)) - obj.location
    obj.rotation_euler = (view.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)).to_euler()
    return obj


def build(b, options):
    import jlh_facade as walls
    from jlh_surface import catalogue
    common.reset()
    mode = options["mode"]
    scene = b.context.scene
    scene.name = "九龙湖 · 计算机楼 · "+mode
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.seed = 1902
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 7
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 32
    scene.cycles.sample_clamp_indirect = 6.
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    scene.render.resolution_percentage = 100
    scene.frame_start, scene.frame_end = 1, 2
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    kit = Builder(b, options["anchor"], options["angle"], common.M)
    if "old" in options:
        campus_geometry(kit, kit.group("原体块"), options["old"], "原体块 · 299961623 + 299961609")
    else:
        catalogue(kit.anchor, kit.angle, mode == "study")
        if mode == "bay":
            walls.sample(kit, kit.group("试段"))
        else:
            from jlh_building import architecture
            architecture(kit, options["lettering"])
    if mode == "bay":
        group = kit.group("试段 · 摄影")
        scene.camera = aim(kit, group, "两跨", (6, -15, 11), (0, 0, 13), 47)
        scene.world = b.data.worlds.new("试光")
        scene.world.color = (.43, .58, .76)
        sun = b.data.lights.new("试段日照", "SUN")
        sun.energy, sun.angle = 3.1, .012
        kit.link(group, "日光", sun, (0, 0, 25)).rotation_euler = (.83, -.43, -.18)
    if mode in {"before", "study"}:
        from jlh_stage import stage, views
        group = stage(kit, Path(options["assets"]), aim, options)
        campus_geometry(kit, group, options["context"], "验收 · 校园远景与扇形草坪")
        scene.name = "01  计算机楼 · 横幅" if mode == "study" else "01  原体块 · 横幅"
        views(scene)
    scene.frame_set(1)
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.clip_end = 1800.
            view = space.region_3d
            view.view_location = kit.world((-33., 22., 11.))
            view.view_distance = 116.
            if scene.camera:
                view.view_perspective = "CAMERA"
            else:
                view.view_rotation = Vector((-1., .88, -.54)).to_track_quat("-Z", "Y")
