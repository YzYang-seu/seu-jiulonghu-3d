"""Hipped roofs, with horizontal overlapping courses, capped hips and bonded ridges."""
from math import cos, sin, pi, dist
from mathutils import Vector
from jlh_parts import Part, centers
from jlh_survey import (CAP, EAVE, LANTERN, NORTH_EAVE, OVERHANG, RISE,
                        SOUTH_EAVE, SOUTH_HIP)


def skin(p, mat, loop, thickness):
    # The upper loop follows the counterclockwise eave. Collapse the tip of a hip.
    if loop[-1] == loop[-2]:
        loop = loop[:-1]
    n = len(loop)
    verts = [(x, y, z-thickness) for x, y, z in loop] + loop
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces += [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
    p.add(mat, verts, faces)


def edge(p, a, b, z, trim=True):
    x0, x1 = sorted((a[0], b[0]))
    y0, y1 = sorted((a[1], b[1]))
    for m, width, dz, top in [("coping", .19, -.60, -.16), ("reveal", .21, -.185, -.125),
                              ("coping", .235, -.125, .035), ("ridge", .134, .037, .077)]:
        if x0 == x1:
            p.box(m, x0-width/2, x0+width/2, y0, y1, z+dz, z+top, .008)
        else:
            p.box(m, x0, x1, y0-width/2, y1+width/2, z+dz, z+top, .008)
    if not trim:
        return
    # Galvanised air termination wire and its stand-offs.
    aa, bb = Vector((*a, z+.164)), Vector((*b, z+.164))
    p.column("steel", aa, bb, .009, 6)
    for t in centers(.0, 1., max(1, round(dist(a, b)/1.22))):
        q = aa.lerp(bb, t)
        p.column("steel", q-Vector((0, 0, .106)), q, .012, 6)


def pitch(kit, group, title, outline, spine, base=EAVE, height=RISE, count=38, kerb=0.):
    """One ridge node per eave corner. Adjacent slopes share the same hip line."""
    if len(outline) != len(spine):
        raise ValueError(title)
    tile, trim = Part(), Part()
    for i, a in enumerate(outline):
        j = (i+1) % len(outline)
        b, c, d = outline[j], spine[j], spine[i]

        def point(u, v, t, z):
            return (u[0]+(v[0]-u[0])*t, u[1]+(v[1]-u[1])*t,
                    base+kerb+(height-kerb)*t+z)

        # Closed soffit and deck beneath the lapped field tiles.
        skin(trim, "coping", [(*a, base-.137), (*b, base-.137),
                               (*c, base-.137), (*d, base-.137)], .421)
        edge(trim, a, b, base)
        if kerb:
            # Exposed flat gutter around the inset cap above the tower louvres.
            a = tuple(x+.091*(y-x) for x, y in zip(a, d))
            b = tuple(x+.091*(y-x) for x, y in zip(b, c))
        for row in range(count):
            t0, t1 = row/count, (row+1)/count
            loop = [point(a, d, t0, .054), point(b, c, t0, .054),
                    point(b, c, t1, .022), point(a, d, t1, .022)]
            skin(tile, "roof", loop, .067)
        tip = (*d, base+height+.053)
        trim.column("ridge", (*a, base+kerb+.057), tip, .093, 12)
        if c != d:
            end = (*c, base+height+.053)
            # A shared ridge is visited once for each slope.
            if d < c:
                trim.column("ridge", tip, end, .125, 14)
                trim.column("steel", (*d, tip[2]+.196), (*c, end[2]+.196), .011, 6)
                for t in centers(0., 1., max(1, round(dist(c, d)/1.1))):
                    v = Vector(tip).lerp(Vector(end), t)
                    trim.column("steel", v, v+Vector((0, 0, .201)), .013, 6)
    kit.place(group, title+" · 叠瓦", tile)
    kit.place(group, title+" · 檐口与接闪带", trim)


def south(kit, group):
    a, b = SOUTH_HIP
    c = (a[0], 8.45)
    pitch(kit, group, "南翼坡屋面",
          [*SOUTH_EAVE, (SOUTH_EAVE[1][0], 11.84), (-52.69, 11.84),
           (-52.69, 19.45), (-74.95, 19.45), (-74.95, -8.27), (SOUTH_EAVE[0][0], -8.27)],
          [a, b, b, a, c, c, a, a])


def north(kit, group):
    a, b, c = (-58.42, 46.49), (-9.52, 46.49), (-9.52, 29.83)
    pitch(kit, group, "北翼折转屋面",
          [(-69.90, 34.46), (-20.84, 34.46), (-20.84, NORTH_EAVE[0][1]),
           *NORTH_EAVE, (-3.27, 54.96), (-3.27, 58.45), (-65.43, 58.45),
           (-65.43, 50.27), (-69.90, 50.27)], [a, b, c, c, b, b, b, a, a, a])
    # The bright fittings on the eastern slope are legible in plan only.
    # Approximate them as brackets with two galvanised runners.
    p = Part()
    for t in (.793, .872):
        x = NORTH_EAVE[0][0]*(1-t)+b[0]*t
        z = EAVE+RISE*t
        for y in centers(31.48, 46.56, 7):
            p.box("ridge", x-.16, x+.16, y-.18, y+.18, z-.073, z+.108)
            p.column("steel", (x, y, z+.1), (x, y, z+.205), .039, 8)
        p.column("steel", (x, 31.61, z+.194), (x, 46.51, z+.194), .033)
    kit.place(group, "北翼 · 屋面金属支架", p)


def lantern(kit, group):
    p = Part()
    p.box("tile", -9.22, .22, -.22, 9.22, 23.94, 24.45, .022)
    p.box("coping", -9.27, .27, -.27, 9.27, 24.45, 24.57, .021)
    p.box("dark", -7.45, -1.55, 1.55, 7.45, 24.57, 27.82)
    for x in (-8.39, -.61):
        for y in (.61, 8.39):
            p.box("reveal", x-.36, x+.36, y-.36, y+.36, 24.57, 27.82, .014)
    for zz in centers(24.65, 27.78, 32):
        for x in (-7.51, -1.49):
            p.box("frame", x-.071, x+.071, 1.55, 7.45, zz-.028, zz+.028, rot=(0, .31, 0))
        for y in (1.49, 7.51):
            p.box("frame", -7.45, -1.55, y-.071, y+.071, zz-.028, zz+.028, rot=(-.31, 0, 0))
    for i in range(5):
        u = 1.5+i*1.5
        for v in (1.425, 7.575):
            p.box("frame", -u-.043, -u+.043, v-.082, v+.082, 24.57, 27.82)
            p.box("frame", -v-.082, -v+.082, u-.043, u+.043, 24.57, 27.82)
    kit.place(group, "角塔 · 四向通风百叶", p)
    e = OVERHANG
    curb = Part()
    inset = .091*(4.5+e)+.028
    curb.box("concrete", -9-e+.103, e-.103, -e+.103, 9+e-.103,
             LANTERN-.141, LANTERN-.091)
    curb.box("ridge", -9-e+inset, e-inset, -e+inset, 9+e-inset,
             LANTERN-.091, LANTERN+.337)
    kit.place(group, "角塔 · 天沟与起坡", curb)
    pitch(kit, group, "角塔攒尖", [(-9-e, -e), (e, -e), (e, 9+e), (-9-e, 9+e)],
          [(-4.5, 4.5)]*4, LANTERN, CAP, 23, kerb=.32)


def dish():
    p = Part()
    p.box("concrete", -.44, .44, -.39, .39, 0, .19, .021)
    p.column("steel", (0, 0, .19), (0, 0, 1.23), .056)
    for x in (-.34, .34):
        p.column("steel", (x, .24, .19), (0, 0, .91), .027, 8)
    center = Vector((0, -.09, 1.17))
    axis = Vector((0., -.88, .475)).normalized()
    up = Vector((0., axis.z, -axis.y))
    v, f, n = [], [], 32
    for side in (0, 1):
        start = len(v)
        v.append(tuple(center-axis*(.029*side)))
        for ring in range(1, 7):
            r = ring*.145
            for i in range(n):
                a = i*2*pi/n
                v.append(tuple(center + axis*(.295*r*r-.029*side)
                               + up*(sin(a)*r) + Vector((cos(a)*r, 0, 0))))
            for i in range(n):
                k, j = start+1+(ring-1)*n+i, start+1+(ring-1)*n+(i+1)%n
                face = (start, k, j) if ring == 1 else (k-n, k, j, j-n)
                f.append(face[::-1] if side else face)
    for i in range(n):
        k, j = 1+5*n+i, 1+5*n+(i+1)%n
        f.append((k, k+start, j+start, j))
    p.add("white", v, f, smooth=True)
    for a in (0, 2*pi/3, 4*pi/3):
        stem = center+axis*.22+up*(.84*sin(a))+Vector((.84*cos(a), 0, 0))
        p.column("steel", stem, center+axis*.79, .014, 6)
    p.column("white", center+axis*.70, center+axis*.87, .063)
    return p
