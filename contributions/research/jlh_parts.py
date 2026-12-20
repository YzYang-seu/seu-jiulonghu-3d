"""Metre-scale parts. In a façade's frame +X runs to the right, +Y goes indoors."""
import hashlib
from math import cos, sin, pi
from mathutils import Vector, Euler
import bmesh

TAU = 2 * pi
SOUTH, EAST, NORTH, WEST = 0, pi / 2, pi, -pi / 2
CUBE = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def centers(lo, hi, count):
    return [lo + (j + .5) * (hi - lo) / count for j in range(count)]


def offset(origin, angle, x, y=0, z=0):
    return (origin[0] + x*cos(angle) - y*sin(angle),
            origin[1] + y*cos(angle) + x*sin(angle), origin[2] + z)


class Part:
    """One editable multi-material mesh per construction unit, in local coordinates."""

    def __init__(self):
        self.v, self.f, self.ids = [], [], []
        self.slots, self.rounded, self.smooth = {}, {}, []

    def add(self, mat, verts, faces, bevel=0, smooth=False):
        start = len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(start + k for k in face) for face in faces)
        self.ids.extend([self.slots.setdefault(mat, len(self.slots))] * len(faces))
        if bevel:
            self.rounded.setdefault(bevel, []).append((start, len(self.v)))
        if smooth:
            self.smooth.extend(range(len(self.f) - len(faces), len(self.f)))

    def box(self, m, x0, x1, y0, y1, z0, z1, bevel=0, rot=None):
        if not (x1 > x0 and y1 > y0 and z1 > z0):
            raise ValueError((m, x0, x1, y0, y1, z0, z1))
        v = [(x, y, z) for z in (z0, z1)
             for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if rot:
            center = Vector(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
            r = Euler(rot).to_matrix()
            v = [tuple(center + r @ (Vector(p)-center)) for p in v]
        self.add(m, v, CUBE, min(bevel, .42*min(x1-x0, y1-y0, z1-z0)))

    def column(self, m, p, q, radius, n=10, end=None):
        """Closed tube, optionally tapered, oriented on the given segment."""
        p, q = Vector(p), Vector(q)
        axis = (q - p).normalized()
        if axis.length < .99 or radius <= 0 or n < 3:
            raise ValueError((m, p, q, radius, n))
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        ring = [u*cos(TAU*j/n)+v*sin(TAU*j/n) for j in range(n)]
        pts = [tuple(o+r*d) for o, r in ((p, radius), (q, end or radius)) for d in ring]
        faces = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        self.add(m, pts, faces + [tuple(reversed(range(n))), tuple(range(n, 2*n))])
        if n >= 10:
            self.smooth.extend(range(len(self.f)-2-n, len(self.f)-2))

    def ring(self, m, center, axis, radius, tube, n=32, sides=6):
        a = Vector(axis).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        pts, faces = [], []
        for i in range(n):
            t = i*TAU/n
            d = u*cos(t) + v*sin(t)
            for j in range(sides):
                phi = j*TAU/sides
                pts.append(tuple(Vector(center) + d*(radius+tube*cos(phi)) + a*(tube*sin(phi))))
                k = (i+1) % n
                nxt = (j+1) % sides
                faces.append((i*sides+j, k*sides+j, k*sides+nxt, i*sides+nxt))
        self.add(m, pts, faces, smooth=True)


class Builder:
    def __init__(self, bpy, anchor, angle, palette):
        self.b = bpy
        self.scene = bpy.context.scene
        self.anchor, self.angle = tuple(anchor), angle
        self.palette = palette
        self.library, self.geometry = {}, {}

    def group(self, name, parent=None):
        c = self.b.data.collections.new(name)
        (parent or self.scene.collection).children.link(c)
        return c

    def world(self, xyz):
        return offset(self.anchor, self.angle, *xyz)

    def link(self, collection, name, data, origin, yaw=0, scale=None):
        obj = self.b.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = self.world(origin)
        obj.rotation_euler.z = self.angle + yaw
        if scale is not None:
            obj.scale = scale
        return obj

    def mesh(self, name, part):
        # The same vertex/face layout can use different object-level material slots.
        key = hashlib.sha256(repr((part.v, part.f, part.ids, part.rounded, part.smooth)).encode()).digest()
        mats = [self.palette[k] for k in part.slots]
        if key in self.geometry:
            return self.geometry[key], mats
        me = self.b.data.meshes.new(name)
        me.from_pydata(part.v, [], part.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', part.ids)
        for i in part.smooth:
            me.polygons[i].use_smooth = True
        if part.rounded:
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            batches = []
            for width, spans in part.rounded.items():
                edges = {e for start, stop in spans for i in range(start, stop)
                         for e in bm.verts[i].link_edges}
                batches.append((width, sorted(edges, key=lambda e: e.index)))
            for width, edges in batches:
                bmesh.ops.bevel(bm, geom=edges, offset=width, segments=2, profile=.5,
                                affect='EDGES', clamp_overlap=True)
            bm.to_mesh(me)
            bm.free()
        me.update()
        if me.validate():
            raise ValueError('Invalid geometry in ' + name)
        self.geometry[key] = me
        return me, mats

    def place(self, group, name, part, origin=(0, 0, 0), yaw=0):
        if name not in self.library:
            self.library[name] = self.mesh(name, part() if callable(part) else part)
        mesh, mats = self.library[name]
        obj = self.link(group, name, mesh, origin, yaw)
        for slot, mat in zip(obj.material_slots, mats):
            if slot.material != mat:
                slot.link = 'OBJECT'
                slot.material = mat
        return obj
