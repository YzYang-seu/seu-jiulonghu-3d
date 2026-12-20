"""Walls are built around apertures. No backing polygon closes the windows."""
import random
from math import pi, sin, dist
from jlh_parts import CUBE, Part, centers, offset, SOUTH

LEVELS = (.15, 4.32, 8.33, 12.34, 16.35, 20.02)


def sash(p, a, b, y, bottom, top, count=3, glass="glass", transom=.54, screen=False):
    """Rebated frame, lower and upper lights and a sill with a drip edge."""
    p.box("frame", a, b, y, y+.111, bottom, bottom+.069)
    p.box("frame", a, b, y, y+.111, top-.072, top)
    line = top - transom
    for j in range(count+1):
        u = a+(b-a)*j/count
        p.box("frame", max(a, u-.037), min(b, u+.037), y-.012, y+.109, bottom+.069, top-.072)
    for j, u in enumerate(centers(a, b, count)):
        w = (b-a)/count/2 - .037
        p.box("frame", u-w, u+w, y, y+.106, line-.032, line+.032)
        for z, high in [(bottom+.069, line-.032), (line+.032, top-.072)]:
            p.box(glass, u-w, u+w, y+.043, y+.055, z, high)
        if j == 0:
            p.box("steel", u+w-.062, u+w-.038, y+.069, y+.163,
                  bottom+.54, bottom+.68)
    # One cap, including the drip beyond the louvres. End the wall at the
    # underside, keeping the full horizontal bearing clear of coincident faces.
    p.box("coping" if screen else "reveal", a-.019, b+.019,
          -.025 if screen else y-.137, y+.251, bottom-.049, bottom, .007)


def grille(p, x0, x1, y, z0, z1, m="louver", slats=10):
    p.box("dark", x0, x1, y+.074, y+.098, z0, z1)
    for x in (x0+.018, (x0+x1)/2, x1-.018):
        p.box(m, x-.018, x+.018, y-.008, y+.077, z0, z1)
    for z in (z0+.018, z1-.018):
        p.box(m, x0, x1, y, y+.074, z-.018, z+.018)
    h = (z1-z0-.076)/slats
    for z in centers(z0+.038, z1-.038, slats):
        p.box(m, x0+.034, x1-.034, y+.012, y+.069, z-h*.215, z+h*.215,
              rot=(-.37, 0, 0))


def garden_door(p, side):
    """Inferred service exit at the end of the courtyard path."""
    half = 1.245
    p.box("plinth", -side, -half, 0., .74, -.27, LEVELS[1])
    p.box("plinth", half, side, 0., .74, -.27, LEVELS[1])
    p.box("plinth", -half, half, 0., .74, 3.16, LEVELS[1])
    p.box("stone", -half, half, -.43, .51, -.27, .15, .008)
    p.box("stone", -half, half, -.783, -.43, -.27, .075, .008)
    for x in (-half+.034, 0., half-.034):
        p.box("frame", x-.034, x+.034, .265, .365, .15, 3.16)
    for a, b in ((-half+.068, -.034), (.034, half-.068)):
        for z, top in [(.15, .267), (2.52, 2.61), (3.094, 3.16)]:
            p.box("frame", a, b, .27, .36, z, top)
        for z, top in [(.267, 2.52), (2.61, 3.094)]:
            p.box("clear", a, b, .302, .314, z, top)
        p.box("teal", a, b, .297, .302, 1.32, 1.38)
        x = .159 if a > 0 else -.159
        p.column("inox", (x, .167, .84), (x, .167, 1.68), .018, 10)
        for z in (.89, 1.63):
            p.column("inox", (x, .167, z), (x, .302, z), .015)
    p.box("frame", -1.54, 1.54, -1.02, 0., 3.16, 3.284, .014)
    p.box("tube", -.518, .518, -.64, -.41, 3.104, 3.16)
    for x in (-1.42, 1.42):
        p.column("inox", (x, -.91, 3.284), (x, 0., 3.98), .019)


def bay(width, style, exit_bay=False):
    p = Part()
    side = width/2
    inset = .57 if style != "flat" else .21
    half = min(1.326, width*.343)
    for i, (z, top) in enumerate(zip(LEVELS, LEVELS[1:])):
        if exit_bay and i == 0:
            garden_door(p, side)
            continue
        lo = -.27 if i == 0 else z
        wall = "plinth" if i == 0 else "tile"
        head = top - (.37 if i == 4 else .81)
        sill = z + (1.01 if i == 0 else 1.09)
        d = .218 if i == 0 else inset
        if style == "flat":
            half = min(1.14, width*.301)
        if i == 4 and style != "flat":
            # A recessed gallery under the projecting eave. Alternate air
            # conditioning bays are screened with darker aluminium fins.
            half = side-.362
            d = .716
            p.box("tile", -side, side, 0, d+.23, lo, z+.259, .012)
            p.box("coping", -side, side, -.107, d+.26, z+.259, z+.368, .012)
            p.box("reveal", -side, -half, .14, d+.23, z+.368, top)
            p.box("reveal", half, side, .14, d+.23, z+.368, top)
            p.box("reveal", -half, half, d-.08, d+.23, head, top)
            if style == "screen":
                k = -half + min(1.32, (2*half)*.43)
                grille(p, -half, k, .151, z+.37, head, "frame", 23)
                p.box("frame", k-.041, k+.041, .15, d+.11, z+.368, head)
                sash(p, k+.04, half, d, z+.38, head, 2)
            else:
                sash(p, -half, half, d, z+.38, head, 3)
            continue
        p.box(wall, -side, -half, 0, d+.25, lo, top)
        p.box(wall, half, side, 0, d+.25, lo, top)
        p.box(wall, -half, half, 0, d+.25, head, top)
        if i and style != "flat":
            p.box(wall, -half, half, 0, d+.25, lo, z+.19)
            p.box("reveal", -half, half, .19, d+.25, z+.19, sill-.049)
            grille(p, -half, half, .021, z+.19, sill-.049)
        else:
            p.box(wall, -half, half, 0, d+.25, lo, sill-.049)
        sash(p, -half, half, d, sill, head, 2 if half < 1.04 else 3,
             screen=i > 0 and style != "flat")
        if style == "flat":
            # A shallow precast surround on the end piers.
            p.box("reveal", -half-.09, half+.09, -.096, 0, sill-.089, sill, .012)
            for x in (-half-.044, half+.044):
                p.box("reveal", x-.044, x+.044, -.096, 0, sill, head+.07, .008)
    return p


def lining(width, variant, exit_bay=False):
    """An interior reveal, ceiling light, wall return and differing curtain positions."""
    p = Part()
    s = width/2
    rng = random.Random(1100+variant)
    for j, (z, top) in enumerate(zip(LEVELS, LEVELS[1:])):
        if exit_bay and j == 0:
            continue
        if j == 0 or variant % 3 == 0:
            p.box("room", s-.106, s, 1.01, 3.42, z, top-.22)
        y = .99 if j < 4 else 1.07
        # Two layers of folded fabric, open by a different amount in each room.
        for sign in [-1, 1]:
            w = min(width*.335, 1.28)
            span = w*rng.uniform(.03, 1.03)
            n = 1 + int(span/.093)
            for i in range(n):
                x1 = sign*(w-i*span/n)
                x2 = sign*(w-(i+1)*span/n)
                p.box("blind", min(x1, x2), max(x1, x2), y, y+.021,
                      z+.406, top-.32, rot=(0, 0, .54 if i%2 else -.54))
        if rng.random() < .48:
            # Shorter fittings on the end walls avoid the perpendicular row.
            half = .385 if width < 3.65 else .60
            back = 1.87 if width < 3.65 else 2.3
            p.box("lamp" if rng.random() < .43 else "tube", -half, half, back, back+.274,
                  top-.319, top-.24)
    return p


def run(kit, group, origin, yaw, length, count, flat=False, exit_index=None):
    width = length/count
    for i, x in enumerate(centers(0, length, count)):
        kind = "flat" if flat else ("screen" if i%2 == 0 else "open")
        at = offset(origin, yaw, x)
        title = {"flat": "端窗", "open": "退台窗", "screen": "退台窗及百叶"}[kind]
        exit_bay = i == exit_index
        if exit_bay:
            title = "院门及退台窗"
        kit.place(group, f"{title} · {width:.4f}", lambda: bay(width, kind, exit_bay), at, yaw)
        variant = (i+round(abs(origin[0])+origin[1])) % 4
        key = "院门上层遮阳" if exit_bay else "内侧遮阳"
        kit.place(group, f"{key} · {width:.4f} · {variant}",
                  lambda: lining(width, variant, exit_bay), at, yaw)


def blank(p, a, b, left, right):
    # Mitre the end piers so adjoining faces share an edge, not a strip of
    # coincident tile. Use a shallower section at narrow corner piers.
    plan = [(a, 0), (b, 0), (b-right, right or .56), (a+left, left or .56)]
    for m, low, high in [("plinth", -.27, LEVELS[1]), ("tile", LEVELS[1], LEVELS[-1])]:
        p.add(m, [(x, y, z) for z in (low, high) for x, y in plan], CUBE)


def facades(kit, group, faces):
    starts, ends = {}, {}
    for _, a, b, direction, spans in faces:
        starts[a] = direction, spans[0][0] if spans else dist(a, b)
        ends[b] = direction, dist(a, b)-spans[-1][1] if spans else dist(a, b)
    joints = {}
    for pt in starts.keys() & ends.keys():
        out_angle, gap = starts[pt]
        in_angle, other = ends[pt]
        if sin(out_angle-in_angle) > .99:
            joints[pt] = max(0., min(.56, gap-.01, other-.01))
    for name, a, b, direction, spans in faces:
        plane(kit, group, name, a, b, direction, spans, joints)


def plane(kit, group, title, a, b, yaw, sections, joints):
    """Cover [a,b] with piers and independently instanced window bay runs."""
    length = abs(b[0]-a[0])+abs(b[1]-a[1])
    p = Part()
    cursor = 0.
    origin = (*a, 0.)
    for start, end, n, flat, *exit_index in sections:
        if start > cursor + 1e-6:
            blank(p, cursor, start, joints.get(a, 0) if not cursor else 0, 0)
        if start < cursor-1e-6 or end > length + 1e-5:
            raise ValueError((title, start, end, length))
        run(kit, group, offset(origin, yaw, start), yaw, end-start, n, flat, *exit_index)
        cursor = end
    if cursor < length-1e-6:
        blank(p, cursor, length, joints.get(a, 0) if not cursor else 0, joints.get(b, 0))
    if p.v:
        kit.place(group, title, p, origin, yaw)


def ac_unit():
    p = Part()
    p.box("ac", -.464, .464, -.425, -.063, .042, .717, .024)
    p.box("reveal", -.44, .194, -.446, -.426, .088, .678)
    p.column("dark", (-.12, -.444, .383), (-.12, -.45, .383), .27, 32)
    for i in range(5):
        a = pi*i/5
        p.box("steel", -.138, -.102, -.461, -.449, .13, .636, rot=(0, a, 0))
    for j in range(1, 9):
        p.ring("ac", (-.12, -.465, .383), (0, 1, 0), j*.0333, .0042, 28, 4)
    for x in (-.335, .335):
        p.box("steel", x-.03, x+.03, -.451, 0, 0, .044)
        p.box("steel", x-.03, x+.03, -.033, 0, -.2, 0)
        p.column("steel", (x, -.33, 0), (x, -.022, -.194), .016, 6)
    for z in centers(.13, .62, 12):
        p.box("reveal", .26, .407, -.428, -.421, z, z+.013)
    # Condensate and insulated refrigerant line, returning into the wall.
    for z in (.19, .32):
        p.column("white", (.44, -.236, z), (.53, -.236, z), .017, 8)
        p.column("white", (.53, -.236, z), (.53, -.118, z-.074), .017, 8)
        p.column("white", (.53, -.118, z-.074), (.533, .024, z-.074), .017, 8)
    return p


def drain():
    p = Part()
    p.column("reveal", (0, -.106, .27), (0, -.106, 19.86), .063, 12)
    p.column("reveal", (0, -.106, .27), (0, -.324, .114), .063, 12)
    for z in centers(.34, 19.82, 9):
        p.column("steel", (0, -.106, z), (0, -.106, z+.061), .072, 12)
        p.box("steel", -.037, .037, -.107, 0, z, z+.061)
    return p


def sample(kit, group):
    run(kit, group, (-3.75, 0., 0.), SOUTH, 7.5, 2)
    p = Part()
    for z in LEVELS:
        p.box("room", -3.75, 3.75, 1.01, 6., z-.21, z)
    p.box("room", -3.75, 3.75, 6., 6.18, 0., 20.)
    p.box("coping", -3.75, 3.75, -.91, 1.02, 19.92, 20.34, .022)
    p.box("stone", -20., 20., -24., 15., -.207, -.016)
    kit.place(group, "两跨试段 · 楼板及地坪", p)
    kit.place(group, "分体机 · 室外机", ac_unit, (0., 0., 10.51))
