"""Preview only. Project CC0 meshes, shared across all copies of a species."""
from math import pi, sin, cos
from pathlib import Path
import random
from jlh_parts import Part, centers
from portico import material as m
from campus.palette import rgb


def surfaces(kit, folder, group, paving):
    m.images = {}
    for key, name, col, rough, size, file, weight in [
            ("grass", "草地", "60812d", .88, 1.94, "grass_ground_diff_1k.jpg", .44),
            ("asphalt", "沥青", "58575c", .71, 4.3, "asphalt_02_diff_1k.jpg", .62),
            ("walk", "步道", "c3b99f", .71, 2.49, "concrete_floor_02_diff_1k.jpg", .35),
            ("kerb", "路缘石", "bab5ad", .64, 1.57, "concrete_wall_006_diff_1k.jpg", .46),
            ("brick", "陶土砖", "a4725a", .69, 2.73, "dirty_concrete_diff_1k.jpg", .21)]:
        from jlh_stage import image
        base = rgb(col)
        sh = m.shade("验收 · "+name, key, base, rough)
        m.images[key] = image(kit.b, folder, file)
        pos = m.node("TexCoord").outputs["Object"]
        grain = m.image(key, m.vec("SCALE", pos, 1/size))
        tint = m.mix((*base, 1.), grain, weight)
        amplitude = m.remap(m.noise(pos, .247, 5), .2, .8, .56, 1.24)
        if key in {"brick", "walk"}:
            pattern = m.node("TexBrick", offset=.5 if key == "brick" else 0)
            m.feed(pattern.inputs[0], pos)
            for k, v in [("Scale", 1.), ("Mortar Size", .003), ("Mortar Smooth", .66),
                         ("Brick Width", .21 if key == "brick" else .61),
                         ("Row Height", .105 if key == "brick" else .41)]:
                m.feed(pattern.inputs[k], v)
            m.feed(pattern.inputs["Color1"], (.62, .62, .62, 1.))
            m.feed(pattern.inputs["Color2"], (.97, .97, .97, 1.))
            m.feed(pattern.inputs["Mortar"], (.339, .338, .324, 1.))
            amplitude = m.val("MULTIPLY", amplitude, pattern.outputs["Color"])
            grain = m.val("MULTIPLY_ADD", pattern.outputs["Fac"], -.8, grain)
        m.feed(sh.inputs[0], m.vec("SCALE", tint, amplitude))
        m.bump(grain, .027 if key == "grass" else .007, .62)
        m.layout()
    for k, c in [("line", "dfd9c8"), ("ochre", "d2a454"), ("post", "e1e0db"), ("iron", "494744")]:
        m.shade("验收 · "+k, k, rgb(c), .55, .43 if k in ("post", "iron") else 0)
    p = Part()
    p.box("grass", -990., 990., -990., 990., -.59, -.088)
    for mat, vertices, faces in paving:
        p.add(mat, vertices, faces)
    for y in (7.51, 22.98):
        p.box("kerb", -2., 14.95, y-.073, y+.073, -.17, .071, .012)
    # Inspection covers and cast-iron rain inlets on the two sides of the road.
    for x, y in ((19.6, 22.35), (22.32, -3.86), (19.18, -40.09)):
        p.column("iron", (x, y, -.04), (x, y, -.019), .398, 32)
        for r in (.341, .37):
            p.ring("iron", (x, y, -.018), (0, 0, 1), r, .005, 32)
        for dx in centers(-.24, .24, 12):
            p.box("iron", x+dx-.006, x+dx+.006, y-.23, y+.23, -.019, -.015)
    for y in (-17.38, 3.14, 26.82, 49.31, 65.23):
        x = 15.47+.0051*y
        p.box("iron", x-.139, x+.139, y-.312, y+.312, -.054, -.019)
        for u in centers(-.29, .29, 11):
            p.box("kerb", x-.118, x+.118, y+u-.009, y+u+.009, -.019, -.014)
    for x, y, sign in [(18.22, 33.6, -1), (23.77, -2.28, 1), (18.35, -9.02, -1)]:
        p.box("line", x-.127, x+.127, y-1.39, y+1.39, -.023, -.017)
        for side in (-1, 1):
            p.box("line", x+.241*side-.087, x+.241*side+.087,
                  y+sign*.854-.619, y+sign*.854+.619, -.023, -.016,
                  rot=(0., 0., side*sign*.42))
    kit.place(group, "验收 · 中央大道与三江西路", p)


def fixture():
    p = Part()
    p.box("kerb", -.24, .24, -.24, .24, -.27, .19, .027)
    p.column("iron", (0, 0, .18), (0, 0, .47), .125, 12)
    p.column("post", (0, 0, .43), (0, 0, 8.76), .091, 14, .057)
    for a in (-1, 1):
        x = a*1.72
        p.column("post", (0, 0, 8.79), (x, 0, 8.66), .04, 8)
        p.column("post", (0, 0, 8.37), (x, 0, 8.66), .033, 8)
        p.column("post", (x, 0, 8.642), (x, 0, 8.689), .35, 24)
        for j in range(12):
            u, v = -pi/2+j*pi/12, -pi/2+(j+1)*pi/12
            p.column("post" if j > 5 else "line", (x, 0, 8.67+.221*sin(u)),
                     (x, 0, 8.67+.221*sin(v)), max(.001, .259*cos(u)), 20,
                     max(.001, .259*cos(v)))
    return p


def plantings(kit, group, folder):
    b = kit.b
    rng = random.Random(16623)
    uniform = rng.uniform

    def load(stem, suffixes):
        path = folder/(stem+"_1k.blend")
        with b.data.libraries.load(str(path), link=False, relative=True) as (src, dst):
            names = [stem+"_"+s for s in suffixes]
            if not set(names).issubset(src.objects):
                raise ValueError("CC0 plant variants missing: "+stem)
            dst.objects = names
        result = list(dst.objects)
        for obj in result:
            group.objects.link(obj)
            obj.hide_render = obj.hide_viewport = False
        return result

    trees = load("tree_small_02", ["LOD1"])
    bushes = load("shrub_02", [s+"_LOD2" for s in "abcd"])
    hedge = load("shrub_04", [s+"_LOD2" for s in "abcd"])
    tufts = load("grass_medium_01", [s+"_LOD2" for s in ("small_a", "mid_a", "tall_c")])
    for im in b.data.images:
        if im.users and im.source == "FILE" and not im.packed_file:
            name = Path(im.filepath.replace(chr(92), "/")).name
            im.filepath = str(folder/"textures"/name)
            im.reload()
            im.pack()
            im.filepath = "//textures/"+name
    used = set()

    def put(pool, x, y, z, scale, tilt, height=1.):
        obj = next((o for o in pool if o not in used), None)
        if obj is None:
            obj = rng.choice(pool).copy()
            group.objects.link(obj)
        else:
            used.add(obj)
        obj.location = kit.world((x, y, z))
        obj.rotation_euler = (uniform(-tilt, tilt), uniform(-tilt, tilt), uniform(0, 2*pi))
        obj.scale = (scale*uniform(.84, 1.14), scale*uniform(.84, 1.13), scale*height)

    def tree(x, y, h):
        put(trees, x, y, -.112, h/4.5, .065, uniform(.95, 1.13))

    # Retain the photographed scan for isolated, airy specimens.
    for x, y, h in [(-58., -13.8, 6.78), (-25., -13.74, 6.22),
                    (-39., 31.5, 7.4), (-69.37, 29.64, 6.16),
                    (3.31, 43., 8.87), (-69.35, 63.9, 7.33),
                    (-81.19, 4.15, 8.21), (8.2, -15.41, 6.37)]:
        tree(x, y, h)
    for x in (-74., -62., -43., -25., -6., 4., 11.):
        for j in range(6):
            put(bushes, x+uniform(-3., 2.), uniform(-16.8, -13.8), -.124,
                uniform(.74, 1.55), .173)
    for y in [-11., -3., 26., 33., 40., 47., 54.]:
        for j in range(8):
            put(bushes, uniform(6.25, 10.76), y+uniform(-2., 2.), -.127, uniform(.76, 1.46), .165)
    for x in centers(1.52, 12.21, 39):
        for y in (6.63, 7.04, 23.42, 23.86):
            put(hedge, x+uniform(-.14, .14), y+uniform(-.12, .12), -.104, uniform(2.73, 3.87), .36)
    for i in range(275):
        put(tufts, uniform(2.9, 12.), uniform(5.26, 7.38), -.099, uniform(.51, 1.06), .317)
    for pt in [(14.35, -8.56), (15.1, 31.), (-56., -20.2), (15.1, 61.), (-39., 67.)]:
        kit.place(group, "验收 · 双臂球灯", fixture, (*pt, 0.), 0 if pt[0] > 0 else pi/2)
