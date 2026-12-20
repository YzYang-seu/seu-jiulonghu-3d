"""Leaf-bearing street trees and linked hedge units for the photo check only."""
from math import cos, sin, pi, sqrt
import random
from mathutils import Vector
from campus.palette import P, rgb
from jlh_parts import Part, centers
from portico import material as m

UP = Vector((0., 0., 1.))
PHYLLOTAXIS = pi * (3-sqrt(5))


def plant_palette():
    for key, name, colour in [("trunk", "皮层", "4c4234"), ("lime", "树干涂白", "bdb8a5")]:
        c = rgb(colour)
        bs = m.shade("验收 · "+name, key, c, .83)
        pos = m.node("TexCoord").outputs["Object"]
        bark = m.noise(m.vec("MULTIPLY", pos, (9., 9., 1.1)), 4.2, 4)
        m.feed(bs.inputs[0], m.vec("SCALE", c, m.remap(bark, .211, .744, .36, 1.65)))
        m.bump(bark, .008, .58)
        m.layout()
    shades = {k: P[k][0] for k in ("darkleaf", "leaf4", "leaf3", "leaf", "sage", "grassblade")}
    shades.update(zip(("deep", "jade", "spring", "bud", "citron", "russet"),
                      ("314619", "435f20", "63802a", "869d39", "b6ab37", "743b36")))
    for key, colour in shades.items():
        c = rgb(colour)
        bs = m.shade("验收 · 叶 · "+key, "foliage_"+key, c, .41)
        m.feed(bs.inputs["IOR"], 1.41)
        # Windward leaves have a glossy upper surface and transmit the key light.
        light = m.node("BsdfTranslucent")
        gain = m.remap(m.node("ObjectInfo").outputs["Random"], 0., 1., .72, 1.29)
        m.feed(bs.inputs[0], m.vec("SCALE", c, gain))
        m.feed(light.inputs[0], m.vec("SCALE", c, 1.65))
        mix = m.node("MixShader")
        m.feed(mix.inputs[0], .279)
        m.feed(mix.inputs[1], bs.outputs[0])
        m.feed(mix.inputs[2], light.outputs[0])
        m.feed(m.out.inputs[0], mix.outputs[0])
        m.layout()


def direction(theta):
    return Vector((cos(theta), sin(theta), 0.))


def tree_form(kind):
    """Metres. Each branch is joined to its parent, and every leaf to a shoot."""
    distant, spire = kind == 3, kind == 2
    rng = random.Random(6021+kind)
    rand = rng.uniform
    p = Part()

    def wood(a, b, width, tip, sides=6, mat="trunk"):
        axis = (b-a).normalized()
        p.column(mat, a-axis*width*.33, b+axis*tip*.44, width, sides, tip)

    def spray(a, b, theta):
        # Folds on either side of the midrib. Large sprays are only used in the
        # distant belt, where a finer silhouette would project to subpixels.
        wood(a, b, .009, .003, 4)
        pigment = ("spring", "bud", "citron") if spire else ("deep", "jade", "spring", "bud")
        base = rng.choice(pigment[0:-1])
        for j, t in enumerate(centers(.08, 1., 10 if not distant else 8)):
            u = theta + j*PHYLLOTAXIS + rand(-.23, .23)
            length = rand(.114, .217) if not distant else rand(.27, .42)
            wide = length*rand(.211, .31)
            tilt = rand(-.71, .73)
            cross = Vector((-sin(u), cos(u), rand(-.37, .37)))*wide
            drift = (direction(u)*cos(tilt) + UP*sin(tilt))*length
            at = a.lerp(b, t)
            mid = at + drift*.48
            top = mid + UP*(.084*length)
            end = at + drift - UP*(.156*length)
            col = base if rng.random() < .63 else rng.choice(pigment)
            p.add("foliage_"+col, [tuple(z) for z in (at, mid-cross, top, mid+cross, end)],
                  [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)])

    # Keep the bole straight up to the pollard, then vary the leader.
    pos = Vector((0., 0., -.035))
    leader = []
    radius0 = .208
    for i in range(14):
        z = (1.09, 2.13)[i] if i < 2 else 2.13 + .414*(i-1)
        radius = .146 if i == 0 else .141-(.132*(i-1)/12)
        target = Vector((.086*sin(1.65*z)+.024*z, .055*sin(1.82*z+1.), z))
        wood(pos, target, radius0, radius, 11,
             "lime" if i == 0 and not distant else "trunk")
        pos, radius0 = target, radius
        if i:
            leader.append(pos)
    for j in range(21 if not distant else 17):
        a = j*PHYLLOTAXIS + rand(-.18, .18)
        origin = leader[int(12*j/(21 if not distant else 17))]
        f = (origin.z-2.13)/5.
        reach = rand(.79, 1.11)*((1-f)*1.93+.16 if spire else 2.14*sqrt(1-f*f)+.14)
        outward = direction(a)
        elbow = origin + outward*(reach*.49) + UP*rand(.47, .89)
        tip = origin + outward*reach + UP*rand(.77, 1.45)
        wood(origin, elbow, .079-.053*f, .044-.025*f, 8)
        wood(elbow, tip, .046-.025*f, .016, 6)
        for k, t in enumerate(centers(.0, 1., 6 if not distant else 4)):
            start = elbow.lerp(tip, t)
            u = a+(-1 if k%2 else 1)*rand(.68, 1.66)
            end = start + direction(u)*rand(.33, .76) + UP*rand(-.254, .57)
            wood(start, end, .021, .008, 5)
            for twig, g in enumerate(centers(.0, 1., 5 if not distant else 3)):
                axis = u+(1 if twig%2 else -1)*rand(.87, 1.95)
                root = start.lerp(end, g)
                last = root + direction(axis)*rand(.268, .542) + UP*rand(-.136, .474)
                wood(root, last, .011, .005, 4)
                for index, q in enumerate(centers(.06, 1., 5 if not distant else 3)):
                    base = root.lerp(last, q)
                    angle = axis+index*PHYLLOTAXIS+rand(-.416, .416)
                    spray(base, base+direction(angle)*rand(.10, .38)+UP*rand(-.22, .37), angle)
    return p


def distant_spray(p, key, vertices, rng):
    """Fill the horizon module's crown envelopes with irregular folded sprays.
    At 335+ m each spray covers just a few pixels. No billboard or alpha map.
    """
    low = Vector(tuple(min(axis) for axis in zip(*vertices)))
    high = Vector(tuple(max(axis) for axis in zip(*vertices)))
    center, spread = (low+high)*.5, (high-low)*.5
    rand = rng.uniform
    for i in range(84):
        t = rand(-1., 1.)
        n = direction(i*PHYLLOTAXIS + rand(-.25, .25))*sqrt(1-t*t)+UP*t
        at = center + n*spread*rand(.63, 1.05)
        u = rand(0., 2*pi)
        across = Vector((-sin(u), cos(u), rand(-.42, .42)))*spread*rand(.23, .47)
        along = (direction(u)+UP*rand(-1.2, 1.2))*spread*rand(.23, .46)
        crown = at + UP*rand(.11, .28)*spread.z
        shade = key if rng.random() < .68 else "canopy"+str(rng.randrange(5))
        p.add("foliage_"+shade, [tuple(q) for q in
              (at-along, at-across, at+along, at+across, crown)],
              [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


def bed_unit(src, grove=False):
    """Adapt the campus garden's hedges and horizon's ellipsoidal crowns."""
    p = Part()
    rng = random.Random(4141)
    for key, v, f in src["surface"]:
        if grove:
            distant_spray(p, key, v, rng)
        else:
            p.add("foliage_"+key, v, f)
    for _, x, y, z, width, _, height, yaw, _, angle, sides, _ in src["parts"]:
        center = Vector((x, y, z))
        end = (direction(yaw)*sin(angle)+UP*cos(angle))*(height/2)
        p.column("trunk", center-end, center+end, width/2, sides)
    return p


def belt(kit, group, context):
    for i in range(5):
        key = "canopy"+str(i)
        bs = m.shade("验收 · 远林 "+str(i), "foliage_"+key, rgb(P[key][0]), .82)
        distance = m.node("CameraData").outputs["View Distance"]
        haze = m.remap(distance, 257., 950., .058, .284)
        m.feed(bs.inputs[0], m.mix((*rgb(P[key][0]), 1.), (.24, .296, .346, 1.), haze))
        m.layout()
    for name, x, y, z, yaw, sx, sy, sz in context["belt"]:
        obj = kit.place(group, "验收 · "+name, lambda: bed_unit(context["groves"][name], True))
        obj.location = (x, y, z)
        obj.rotation_euler.z = yaw
        obj.scale = (sx, sy, sz)


def avenues(kit, group, beds, lawn_trees):
    plant_palette()
    rng = random.Random(1120612)
    rand = rng.uniform

    def plant(x, y, size, kind, width=1.):
        obj = kit.place(group, "验收 · 乔木 "+str(kind), lambda: tree_form(kind),
                        (x, y, -.106), rand(0., 2*pi))
        s = size/8.52
        obj.scale = (s*width*rand(.85, 1.08), s*width*rand(.85, 1.08), s)
        obj.rotation_euler.x = rand(-.054, .054)
        obj.rotation_euler.y = rand(-.062, .062)

    def hedge(x, y, size, red=False, grass=False):
        key = ("叶丛" if grass else "绿篱")+str(rng.randrange(3))
        obj = kit.place(group, "验收 · "+key, lambda: bed_unit(beds[key]),
                        (x, y, -.104), rand(0, 2*pi))
        if red:
            # Same UVs, topology and shape. Override only the three sunny pigments.
            warm = {kit.palette["foliage_"+k] for k in ("leaf3", "leaf", "sage")}
            for slot in obj.material_slots:
                if slot.material in warm:
                    slot.link = "OBJECT"
                    slot.material = kit.palette["foliage_russet"]
        obj.scale = (size, size*rand(.81, 1.13), size*rand(.71, 1.06))

    # South and east street elevations. Clear the portal and leave the sign readable.
    for x, y, h, kind in [(3.4, -8.23, 6.92, 0), (5.73, -3.1, 9.63, 2),
                          (9.28, .66, 7.62, 1), (2.8, 4.7, 6.89, 2),
                          (8.64, 27.22, 9.57, 0), (6.81, 33.48, 11.93, 2),
                          (9.22, 38.71, 11.73, 1), (7.94, 47., 10.61, 0),
                          (8.74, 53.3, 12.01, 2), (-33.46, 17.83, 7.43, 1),
                          (-56.86, 30.49, 7.71, 0)]:
        plant(x, y, h, kind, .95)
    for j, x in enumerate((-70., -62., -53., -46., -37., -29., -19., -11., -4., 3.)):
        plant(x, rand(-16.14, -14.27), rand(6.44, 9.07), (0, 1, 0, 2)[j % 4])
    for j, x in enumerate(centers(-75., -3., 10)):
        plant(x, rand(64.1, 66.3), rand(8.3, 12.2), (1, 0, 2)[j % 3])
    for j, y in enumerate(centers(-16., 54., 9)):
        plant(rand(-83.5, -81.3), y, rand(7.36, 12.), (2, 1, 0)[j % 3])
    # Mixed perimeter groves are behind the paths. The central lawn stays open.
    for i in range(47):
        plant(rand(-127., -97.), -153.+i*6.03, rand(9.8, 18.1), 3, 1.16)
    for i in range(44):
        plant(-242.+i*3.42, rand(148., 184.), rand(10.4, 17.35), 3, 1.25)
    for x, y in lawn_trees:
        a, b = x-kit.anchor[0], y-kit.anchor[1]
        u = a*cos(kit.angle)+b*sin(kit.angle)
        v = b*cos(kit.angle)-a*sin(kit.angle)
        plant(u, v, rand(8.7, 12.46), 3)
    for i in range(36):
        angle = -2.84+.033*i
        x = -2.1 + 267*cos(angle) - kit.anchor[0]
        y = -84.52 + 267*sin(angle) - kit.anchor[1]
        plant(x, y+rand(-1., 1.), rand(9.4, 14.9), 3, 1.31)
    for i in range(23):
        plant(-161.+i*7.32, rand(-71., -43.), rand(8., 16.), 3, 1.19)
    for i in range(10):
        plant(rand(29., 32.), rand(1., 2.)+6.24*i, rand(7.21, 9.44), i % 3, .68)
    for y in (-30.28, -37.41):
        for x in centers(-73., 12., 13):
            if rng.random() < .23:
                continue
            plant(x+rand(-1.7, 1.7), y+rand(-1.46, 1.46), rand(5.86, 9.3), 3, rand(.89, 1.18))
    for i in range(42):
        plant(rand(113., 122.), -162.+i*7.45, rand(10., 16.56), 3)
    # Near patches use full geometry. Do not carry this planting into the library.
    for x in centers(-71., 9., 96):
        for y in (-16.8, -16.13):
            hedge(x+rand(-.23, .23), y+rand(-.18, .18), rand(.68, 1.27))
    for y in centers(-15.7, 57.63, 101):
        if 6.8 < y < 23.1:
            continue
        for x in (10.63, 11.43):
            hedge(x+rand(-.145, .145), y, rand(.83, 1.1))
    for x in centers(1.6, 11.78, 18):
        for y in (6.51, 7.02, 23.55, 24.11):
            if y == 6.51 and abs(x-9.55) < .66:
                continue
            hedge(x+rand(-.108, .108), y, rand(.94, 1.34))
    for x in centers(-69., -21., 60):
        for y in (21.92, 28.1):
            if (x+50)**2 < 4:
                continue
            hedge(x, y+rand(-.214, .214), rand(.89, 1.31), y > 25.)
    for i in range(453):
        hedge(rand(-66., -21.), rand(12.85, 22.8), rand(.72, 1.3), grass=True)
    for i in range(266):
        hedge(rand(1.63, 12.), rand(-3.41, 7.18), rand(.54, 1.06), grass=True)
    def on_path(x, y):
        return ((x < 54. and -28.7 < y < -22.75)
                or any(s-1.0 < y < s+3.13 for s in (-99.6, -79.67, -60.39, -37.88, -19.1)))

    for x in (30.8, 39.15, 48.5, 69.7, 78.4, 87.9):
        for i, y in enumerate(centers(-101.6, -8.8, 90)):
            if 11 < i%17 < 15 or on_path(x, y):
                continue
            hedge(x+rand(-.13, .13), y, rand(.89, 1.24), (i//17+int(x)) % 3 == 2)
    for y in (-103., -102., -94.7, -87., -83.64, -74.8, -68.2, -56.7, -42.8, -26.05, -10.7):
        for i, x in enumerate(centers(31., 89., 55)):
            if 52. < x < 67. or on_path(x, y):
                continue
            hedge(x, y+rand(-.18, .18), rand(1., 1.28), y in (-87., -68.2, -42.8, -10.7))
    for y in (-112., -111.3, -110.55, -109.75, -106.25, -105.55):
        for x in centers(66.3, 89.1, 32):
            hedge(x+rand(-.1, .1), y+rand(-.17, .17), rand(.68, .91), y > -108.)
