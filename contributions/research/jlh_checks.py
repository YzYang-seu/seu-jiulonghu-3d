"""Construction checks executed in Blender, before any preview scenery is added."""
from math import dist
import bmesh
from mathutils import Vector
from jlh_survey import CAMERAS, POINTS, project

# Local origin, direction, expected object prefix, expected first hit distance.
# The window sample is inside a three-light bay, away from a mullion. Door and
# curtain are aimed through the same span to detect accidental walls behind them.
PROBES = (
    ((-4.5, 4.5, 40), (0, 0, -1), "角塔攒尖", 8.187),
    ((-40, -.355, 40), (0, 0, -1), "南翼坡屋面", 15.541),
    ((-48, 46.49, 40), (0, 0, -1), "北翼折转屋面", 15.541),
    ((-40, 21, 40), (0, 0, -1), None, None),
    ((-7, 14, 40), (0, 0, -1), "门厅 · 架空门廊", 19.725),
    ((4, 15.03, 1.56), (-1, 0, 0), "门厅 · 三樘双开门", 11.097),
    ((4, 15.03, 10.2), (-1, 0, 0), "门厅 · 九格玻璃幕墙", 7.097),
    ((-49.35, -20, 10.1), (0, 1, 0), "退台窗", 9.773),
    ((-49.35, -20, 8.96), (0, 1, 0), "退台窗", 9.238),  # tilted louvre
    ((-49.35, -20, 9.40), (0, 1, 0), "退台窗", 9.135),  # drip edge
    ((-49.35, -20, 12.2), (0, 1, 0), "退台窗", 9.16),
    ((4, 5.27, 0.), (-1, 0, 0), "角塔 · 承重墙", 4.0),
    ((-27, 25, 1.53), (1, 0, 0), "院门及退台窗", 7.272),
    ((-61, 65, 1), (0, -1, 0), "端窗", 7.36),
    ((.12, 16., 8.20), (0, 1, 0), "北翼 · 门前返墙", 5.46),
    ((-27., 15.7, .32), (1, 0, 0), "门厅 · 架空门廊", 7.03),
    ((-68., -20., 14.88), (0, 1, 0), "南翼 · 西楼梯间", 9.147),
    ((-69.42, -20., 17.89), (0, 1, 0), "南翼 · 西端窗", 9.16),
)


def structure(kit, collection):
    kit.b.context.view_layer.update()
    objects = list(collection.all_objects)
    meshes = {o.data for o in objects}
    for mesh in meshes:
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            if (any(not v.link_faces for v in bm.verts)
                    or any(not e.is_manifold or not e.is_contiguous for e in bm.edges)
                    or any(f.calc_area() < 1e-10 for f in bm.faces)
                    or bm.calc_volume(signed=True) <= 0):
                raise ValueError("网格未封闭、面退化或法线不连续，检查 "+mesh.name)
        finally:
            bm.free()
    for group in collection.children:
        low = min((o.matrix_world @ Vector(v)).z for o in group.objects for v in o.bound_box)
        if abs(low-kit.anchor[2]+.27) > .001:
            raise ValueError("基座与地坪未相交，检查 "+group.name)
    # A slab at the exterior face of the north return creates conspicuous
    # horizontal strips even if the first-hit ray happens to find the wall.
    floors = kit.scene.objects["北翼 · 进深与楼板"].data
    for v in floors.vertices:
        x, y, _ = v.co
        if ((x > -3.109 and y < 21.56) or (y < 35.27 and x < -19.93)):
            raise ValueError("楼板与门前返墙或内院西墙重叠")
    deps = kit.b.context.evaluated_depsgraph_get()
    for p, direction, name, expected in PROBES:
        src = Vector(kit.world(p))
        tgt = Vector(kit.world(tuple(x+y for x, y in zip(p, direction))))
        hit, point, _, _, obj, _ = kit.scene.ray_cast(deps, src, (tgt-src).normalized())
        if name is None and not hit:
            continue
        distance = (point-src).length
        if not hit or name is None or not obj.name.startswith(name) or abs(distance-expected) > .01:
            raise ValueError(f"构件遮挡或偏移 {p} {name} / {obj and obj.name} {distance:.4f} m")
    print(f"结构复核通过  {len(meshes)} 份网格  {len(PROBES)} 条射线  {len(collection.children)} 处分区基座")


def lenses(kit):
    """Confirm the Blender lenses, roll convention and image aspect against the pinhole fit."""
    from bpy_extras.object_utils import world_to_camera_view
    kit.b.context.view_layer.update()
    r = kit.scene.render
    size = r.resolution_x, r.resolution_y
    try:
        for name, camera in CAMERAS.items():
            w, h = camera[0]
            r.resolution_x, r.resolution_y = w, h
            for label, point, *_ in POINTS:
                uv = world_to_camera_view(kit.scene, kit.scene.objects[name], Vector(kit.world(point)))
                if uv.z <= 0 or dist((w*uv.x, h*(1-uv.y)), project(point, camera)) > .25:
                    raise ValueError(f"机位标定不符 {name} / {label}")
    finally:
        r.resolution_x, r.resolution_y = size
    print(f"机位复核通过  {len(CAMERAS)} 个机位  {len(POINTS)} 个特征点")
