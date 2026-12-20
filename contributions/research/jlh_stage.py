"""Removable lighting, lenses and immediate context. Never link this collection into campus."""
from math import sin, cos, radians
from mathutils import Vector
from jlh_survey import CAMERAS


def image(b, folder, name):
    im = b.data.images.load(str(folder/name), check_existing=True)
    im.pack()
    im.filepath = "//assets/"+name
    return im


def sky(kit, folder, group):
    scene = kit.scene
    world = scene.world = kit.b.data.worlds.new("验收 · 晴空与落日")
    world.use_nodes = True
    nt = world.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    coord.location = (-1050, 100)
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.location = (-95, 50)
    for i, (name, angle, value) in enumerate([("derelict_airfield_01_2k.hdr", 39., .71),
                                            ("kloppenheim_06_2k.hdr", 94., .48)]):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = image(kit.b, folder, name)
        rotate = nt.nodes.new("ShaderNodeVectorRotate")
        rotate.rotation_type = "Z_AXIS"
        rotate.inputs["Angle"].default_value = radians(angle)
        nt.links.new(coord.outputs["Generated"], rotate.inputs[0])
        if i == 0:
            # Keep the actual ground out of the camera background. The unshifted
            # panorama is used for material reflections and diffuse illumination.
            ray = nt.nodes.new("ShaderNodeLightPath")
            ray.location = (-1375, 740)
            scale_z = nt.nodes.new("ShaderNodeVectorMath")
            scale_z.location = (-1120, 740)
            scale_z.operation = "SCALE"
            scale_z.inputs[0].default_value = (0., 0., .31)
            nt.links.new(ray.outputs["Is Camera Ray"], scale_z.inputs["Scale"])
            lifted = nt.nodes.new("ShaderNodeVectorMath")
            lifted.location = (-880, 675)
            lifted.operation = "ADD"
            nt.links.new(rotate.outputs[0], lifted.inputs[0])
            nt.links.new(scale_z.outputs[0], lifted.inputs[1])
            nt.links.new(lifted.outputs[0], env.inputs[0])
        else:
            nt.links.new(rotate.outputs[0], env.inputs[0])
        # Keep the calibrated sky reflections but use a separate solar disk
        # for hard shadows, avoiding a second sun in the airfield panorama.
        clamp = nt.nodes.new("ShaderNodeVectorMath")
        clamp.operation = "MINIMUM"
        clamp.inputs[1].default_value = (10., 10., 10.)
        nt.links.new(env.outputs[0], clamp.inputs[0])
        scale = nt.nodes.new("ShaderNodeVectorMath")
        scale.operation = "SCALE"
        scale.inputs["Scale"].default_value = value
        nt.links.new(clamp.outputs[0], scale.inputs[0])
        for x, node in enumerate([rotate, env, clamp, scale]):
            node.location = (-860+x*191, 260-i*384)
            node.width = 173
        nt.links.new(scale.outputs[0], mix.inputs[1+i])
    bg = nt.nodes.get("Background")
    bg.location = (112, 90)
    nt.nodes.get("World Output").location = (342, 90)
    nt.links.new(mix.outputs[0], bg.inputs[0])
    light = kit.b.data.lights.new("日照 · 真实角直径", "SUN")
    light.angle = radians(.56)
    obj = kit.link(group, "验收 · 太阳", light, (40., -35., 75.))
    for frame, az, elev, energy, tint in [
            (1, -75., 43., 4.87, (1., .904, .779)),
            (2, -133., 8.7, 3.38, (1., .487, .184))]:
        u, v = radians(az), radians(elev)
        direction = Vector((cos(u)*cos(v), sin(u)*cos(v), sin(v)))
        obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
        obj.keyframe_insert("rotation_euler", frame=frame)
        light.energy, light.color = energy, tint
        for key in ("energy", "color"):
            light.keyframe_insert(key, frame=frame)
        mix.inputs[0].default_value = frame-1
        mix.inputs[0].keyframe_insert("default_value", frame=frame)
    scene.view_settings.exposure = .12


def cameras(kit, group, aim):
    def fitted(name, pos, heading, pitch, roll, lens):
        delta = (-sin(heading)*cos(pitch), cos(heading)*cos(pitch), sin(pitch))
        return aim(kit, group, name, pos, tuple(a+b for a, b in zip(pos, delta)), lens, roll=roll)
    for name, (_, *pose) in CAMERAS.items():
        fitted(name, *pose)
    kit.scene.camera = aim(kit, group, "东南", (58., -68., 9.3), (-28., 19., 11.5), 38.5, .021)
    aim(kit, group, "东入口", (22., 3.4, 1.68), (-2., 11.32, 2.27), 23.5, .187)
    aim(kit, group, "院牌", (16.7, 3.16, 1.7), (9.55, 4.08, 2.74), 42., .034)
    aim(kit, group, "塔楼", (16.54, -8.91, 1.76), (-1., 3.3, 13.6), 21., .048)
    aim(kit, group, "门廊", (12.2, 12.62, 1.61), (-5., 15.92, 2.06), 30., .123)
    aim(kit, group, "攒尖", (17., -19., 37.), (-7., 6., 23.5), 41.5)
    aim(kit, group, "庭院", (-62., 25., 2.3), (-19., 17., 4.3), 24., .132)
    aim(kit, group, "西北", (-130., 95., 29.), (-35., 23., 10.2), 36.)
    aim(kit, group, "东北", (54., 88., 28.), (-35., 25., 10.3), 33.6)
    aim(kit, group, "西南", (-138., -63., 37.), (-35., 21., 9.8), 36.1)
    aim(kit, group, "总平", (-35., 23., 155.), (-35., 23., 0.), 41.8)
    aim(kit, group, "窗列", (-2.2, -24., 11.5), (-20.7, -10.84, 11.8), 39.)


def stage(kit, folder, aim, options):
    from jlh_garden import surfaces, plantings
    from jlh_trees import avenues, belt
    from jlh_checks import lenses
    from jlh_bicycles import parking
    group = kit.group("仅验收 · 光线与场地")
    sky(kit, folder, group)
    cameras(kit, group, aim)
    lenses(kit)
    surfaces(kit, folder, group, options["paving"])
    parking(kit, kit.group("验收 · 入口停车带", group))
    plantings(kit, kit.group("验收 · 行道树与绿篱", group), folder)
    avenues(kit, kit.group("验收 · 林带和色叶", group), options["beds"],
            options["context"]["lawn_trees"])
    belt(kit, kit.group("验收 · 校园林缘", group), options["context"])
    return group
