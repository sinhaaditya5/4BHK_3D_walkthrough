"""Mesh helpers shared by the shell and furniture builders (bmesh, no bpy.ops).

All sizes are passed in by the caller (from dimensions.toml); nothing here
knows a house dimension.
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

EPS = 1e-6


# ---------------------------------------------------------------- collections
def collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def link(obj: bpy.types.Object, coll: bpy.types.Collection) -> bpy.types.Object:
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


# ---------------------------------------------------------------- objects
def from_bmesh(name: str, bm: bmesh.types.BMesh, coll, mat=None, location=(0, 0, 0)) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = location
    coll.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    return obj


def add_box(bm, x0, y0, z0, x1, y1, z1, mat_index: int = 0):
    """Append an axis-aligned box to a bmesh (outward normals)."""
    xa, xb = sorted((x0, x1))
    ya, yb = sorted((y0, y1))
    za, zb = sorted((z0, z1))
    v = [bm.verts.new(p) for p in (
        (xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za),
        (xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb))]
    faces = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
    out = []
    for f in faces:
        face = bm.faces.new([v[i] for i in f])
        face.material_index = mat_index
        out.append(face)
    return out


def box(name, x0, y0, z0, x1, y1, z1, coll, mat=None, origin=None) -> bpy.types.Object:
    """Box object. origin=None keeps the origin at the world origin; else the
    object origin is placed at `origin` (mesh stays where it is in the world)."""
    bm = bmesh.new()
    ox, oy, oz = origin if origin is not None else (0, 0, 0)
    add_box(bm, x0 - ox, y0 - oy, z0 - oz, x1 - ox, y1 - oy, z1 - oz)
    return from_bmesh(name, bm, coll, mat, (ox, oy, oz))


def boxes(name, rects, coll, mat=None, origin=None) -> bpy.types.Object | None:
    """One object made of several boxes [(x0,y0,z0,x1,y1,z1, mat_index?)...]."""
    if not rects:
        return None
    bm = bmesh.new()
    ox, oy, oz = origin if origin is not None else (0, 0, 0)
    for r in rects:
        x0, y0, z0, x1, y1, z1 = r[:6]
        add_box(bm, x0 - ox, y0 - oy, z0 - oz, x1 - ox, y1 - oy, z1 - oz, r[6] if len(r) > 6 else 0)
    return from_bmesh(name, bm, coll, mat, (ox, oy, oz))


def add_prism(bm, profile, axis: str, c0: float, c1: float):
    """Append a prism to a bmesh: 2D profile [(a, z)...] extruded across c0..c1.
    axis = the wall's axis: 'x' (a = x, across = y) or 'y' (a = y, across = x)."""
    def P(a, z, c):
        return (a, c, z) if axis == "x" else (c, a, z)

    front = [bm.verts.new(P(a, z, c0)) for a, z in profile]
    back = [bm.verts.new(P(a, z, c1)) for a, z in profile]
    faces = [bm.faces.new(front), bm.faces.new(list(reversed(back)))]
    n = len(profile)
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([front[i], front[j], back[j], back[i]]))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces


def extrude_profile(name, profile, axis: str, c0: float, c1: float, coll, mat=None) -> bpy.types.Object:
    bm = bmesh.new()
    add_prism(bm, profile, axis, c0, c1)
    return from_bmesh(name, bm, coll, mat)


def arch_profile(a0, a1, z0, spring, top, segments):
    """Rectangle up to `spring`, then a half-ellipse up to `top`."""
    cx, rx, rz = (a0 + a1) / 2, (a1 - a0) / 2, top - spring
    pts = [(a0, z0), (a1, z0), (a1, spring)]
    for k in range(1, segments):
        t = math.pi * k / segments
        pts.append((cx + rx * math.cos(t), spring + rz * math.sin(t)))
    pts.append((a0, spring))
    return pts


def cylinder(name, radius, depth, segments, coll, mat=None, location=(0, 0, 0), axis="z", cap=True,
             radius2=None) -> bpy.types.Object:
    """Cylinder (or cone with radius2) whose BASE sits at `location`, along +axis."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth,
                          matrix=Matrix.Translation((0, 0, depth / 2)))
    if axis != "z":
        rot = Matrix.Rotation(math.pi / 2, 4, "Y" if axis == "x" else "X")
        if axis == "y":
            rot = Matrix.Rotation(-math.pi / 2, 4, "X")
        bmesh.ops.transform(bm, matrix=rot, verts=bm.verts[:])
    return from_bmesh(name, bm, coll, mat, location)


def uv_sphere(name, radius, segments, rings, coll, mat=None, location=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    return from_bmesh(name, bm, coll, mat, location)


def ico(name, radius, subdiv, coll, mat=None, location=(0, 0, 0), scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts[:])
    return from_bmesh(name, bm, coll, mat, location)


def rounded_rect_slab(name, cx, cy, sx, sy, z0, z1, radius, segments, coll, mat=None) -> bpy.types.Object:
    """Slab with rounded corners (table tops), centred at (cx, cy)."""
    r = min(radius, sx / 2, sy / 2)
    pts = []
    corners = ((sx / 2 - r, sy / 2 - r, 0), (-sx / 2 + r, sy / 2 - r, 1), (-sx / 2 + r, -sy / 2 + r, 2),
               (sx / 2 - r, -sy / 2 + r, 3))
    for x, y, q in corners:
        for k in range(segments + 1):
            t = (q + k / segments) * math.pi / 2
            pts.append((x + r * math.cos(t), y + r * math.sin(t)))
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return from_bmesh(name, bm, coll, mat, (cx, cy, 0))


# ---------------------------------------------------------------- rectilinear cells
def cells(rects, keep=None):
    """Grid from rectangle edges; covered = cells inside any rect (and keep(cx, cy)).

    rects: [(x0, y0, x1, y1)...]. Returns (xs, ys, set((i, j)))."""
    xs = sorted({round(v, 7) for r in rects for v in (r[0], r[2])})
    ys = sorted({round(v, 7) for r in rects for v in (r[1], r[3])})
    cov = set()
    for i in range(len(xs) - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(len(ys) - 1):
            cy = (ys[j] + ys[j + 1]) / 2
            if any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3] for r in rects) and (keep is None or keep(cx, cy)):
                cov.add((i, j))
    return xs, ys, cov


def poly_cells(poly, extra_x=(), extra_y=()):
    """Cells of a rectilinear polygon (grid from its own vertices)."""
    from dims import point_in_poly  # local import: dims has no bpy
    xs = sorted({round(p[0], 7) for p in poly} | {round(v, 7) for v in extra_x})
    ys = sorted({round(p[1], 7) for p in poly} | {round(v, 7) for v in extra_y})
    cov = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if point_in_poly((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, poly):
                cov.add((i, j))
    return xs, ys, cov


def cells_slab(name, xs, ys, cov, z0, z1, coll, mat=None, top_mat_index=0, bottom_mat_index=0,
               side_mat_index=0) -> bpy.types.Object | None:
    """Closed slab over the covered cells, with shared vertices (manifold)."""
    if not cov:
        return None
    bm = bmesh.new()
    vb, vt = {}, {}

    def V(store, i, j, z):
        if (i, j) not in store:
            store[i, j] = bm.verts.new((xs[i], ys[j], z))
        return store[i, j]

    for i, j in cov:
        f = bm.faces.new([V(vt, i, j, z1), V(vt, i + 1, j, z1), V(vt, i + 1, j + 1, z1), V(vt, i, j + 1, z1)])
        f.material_index = top_mat_index
        f = bm.faces.new([V(vb, i, j, z0), V(vb, i, j + 1, z0), V(vb, i + 1, j + 1, z0), V(vb, i + 1, j, z0)])
        f.material_index = bottom_mat_index
        for (di, dj), (a, b) in (((1, 0), ((i + 1, j), (i + 1, j + 1))), ((-1, 0), ((i, j + 1), (i, j))),
                                 ((0, 1), ((i + 1, j + 1), (i, j + 1))), ((0, -1), ((i, j), (i + 1, j)))):
            if (i + di, j + dj) not in cov:
                f = bm.faces.new([V(vb, *a, z0), V(vb, *b, z0), V(vt, *b, z1), V(vt, *a, z1)])
                f.material_index = side_mat_index
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=EPS, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={"MATERIAL"})
    return from_bmesh(name, bm, coll, mat)


def boundary_edges(xs, ys, cov, inner):
    """Edges between covered cells and cells in `inner`: [((x0,y0),(x1,y1), outward_normal)]."""
    out = []
    for i, j in cov:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in inner:
                if di:
                    x = xs[i + 1] if di > 0 else xs[i]
                    out.append(((x, ys[j]), (x, ys[j + 1]), (di, 0)))
                else:
                    y = ys[j + 1] if dj > 0 else ys[j]
                    out.append(((xs[i], y), (xs[i + 1], y), (0, dj)))
    return out


# ---------------------------------------------------------------- booleans
def boolean(obj, cutter, op="DIFFERENCE", solver="EXACT"):
    """Apply a boolean in place (through the depsgraph, no operators)."""
    mod = obj.modifiers.new("bool", "BOOLEAN")
    mod.operation = op
    mod.object = cutter
    mod.solver = solver
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.remove(mod)
    old = obj.data
    mats = list(old.materials)
    obj.data = me
    if not me.materials:
        for m in mats:
            me.materials.append(m)
    bpy.data.meshes.remove(old)
    return obj


def join(objs, name):
    """Join meshes into the first object (keeps materials)."""
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    base = objs[0]
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=base, selected_editable_objects=objs, object=base):
            bpy.ops.object.join()
    base.name = name
    base.data.name = name
    return base


def remove(obj):
    me = obj.data if obj.type == "MESH" else None
    bpy.data.objects.remove(obj, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


def smooth(obj, angle_deg=30.0):
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        obj.data.set_sharp_from_angle(angle=math.radians(angle_deg))
    except AttributeError:
        pass
    return obj


def set_origin(obj, point):
    """Move the object origin to `point` (world), keeping the mesh in place."""
    p = Vector(point)
    delta = p - obj.matrix_world.translation
    obj.data.transform(Matrix.Translation(-delta))
    obj.location = obj.location + delta
    return obj


def bevel(obj, width, segments=2):
    m = obj.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.harden_normals = False
    return m
