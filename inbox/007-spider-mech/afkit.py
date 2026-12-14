"""afkit - Asset Factory modeling kit for Blender 5.2 LTS (Python 3.13).

Every function is headless-safe: no bpy.ops, no reliance on selection, active
object or edit mode. Everything is built with bmesh and bpy.data, and modifiers
are applied through the evaluated depsgraph.

Conventions (see STANDARDS.md):
  * 1 Blender unit = 1 metre. Use K.MM / K.CM for small sizes.
  * Z is up. The asset faces -Y, so +X is the asset's LEFT side (Blender's .L side).
  * Part functions build geometry around the origin in the part's own frame.
    The runner centres the result and moves it to the blueprint location.
  * Every kit function that consumes objects (join, boolean cutters) deletes
    them, so nothing is left behind in the scene.
"""
import math

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
from mathutils import Matrix, Vector

MM = 0.001
CM = 0.01

_COLL = None  # set by the runner: collection that receives new objects


# ----------------------------------------------------------------- internals

def _collection():
    return _COLL if _COLL is not None else bpy.context.scene.collection


def _new(name, bm):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    _collection().objects.link(ob)
    return ob


_AXIS_FROM_Z = {
    "Z": Matrix.Identity(4),
    "X": Matrix.Rotation(math.radians(90), 4, "Y"),
    "Y": Matrix.Rotation(math.radians(-90), 4, "X"),
}


def _orient(bm, axis):
    axis = axis.upper()
    if axis not in _AXIS_FROM_Z:
        raise ValueError(f"axis must be 'X', 'Y' or 'Z', got {axis!r}")
    if axis != "Z":
        bmesh.ops.transform(bm, matrix=_AXIS_FROM_Z[axis], verts=bm.verts)


def _apply_modifier(ob, mtype, **props):
    mod = ob.modifiers.new(name="af_" + mtype.lower(), type=mtype)
    for key, value in props.items():
        setattr(mod, key, value)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    evaluated = ob.evaluated_get(dg)
    new_mesh = bpy.data.meshes.new_from_object(evaluated)
    old_mesh = ob.data
    ob.modifiers.clear()
    ob.data = new_mesh
    new_mesh.name = ob.name
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)
    return ob


# ---------------------------------------------------------------- primitives

def box(name, size, bevel=0.0, bevel_segments=2):
    """Box centred on the origin. size=(x, y, z) in metres. Optional edge bevel width."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = _new(name, bm)
    if bevel > 0:
        bevel_edges(ob, bevel, bevel_segments, angle_deg=30)
    return ob


def cylinder(name, radius, depth, segments=24, axis="Z"):
    """Closed cylinder centred on the origin, running along axis ('X', 'Y' or 'Z')."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius, radius2=radius, depth=depth)
    _orient(bm, axis)
    return _new(name, bm)


def cone(name, radius_bottom, radius_top, depth, segments=24, axis="Z"):
    """Cone or frustum centred on the origin. radius_top may be 0. Bottom is at -axis."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius_bottom, radius2=radius_top, depth=depth)
    _orient(bm, axis)
    return _new(name, bm)


def tube(name, radius_outer, radius_inner, depth, segments=24, axis="Z"):
    """Hollow tube (gun barrel, pipe, ring) centred on the origin along axis."""
    if radius_inner >= radius_outer:
        raise ValueError("radius_inner must be smaller than radius_outer")
    bm = bmesh.new()
    rings = []
    for z in (-depth / 2, depth / 2):
        for r in (radius_outer, radius_inner):
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segments),
                                        r * math.sin(2 * math.pi * i / segments), z))
                          for i in range(segments)])
    ob_lo, ib_lo, ob_hi, ib_hi = rings
    for i in range(segments):
        j = (i + 1) % segments
        bm.faces.new((ob_lo[i], ob_lo[j], ob_hi[j], ob_hi[i]))   # outer wall
        bm.faces.new((ib_lo[j], ib_lo[i], ib_hi[i], ib_hi[j]))   # inner wall
        bm.faces.new((ob_hi[i], ob_hi[j], ib_hi[j], ib_hi[i]))   # top ring
        bm.faces.new((ob_lo[j], ob_lo[i], ib_lo[i], ib_lo[j]))   # bottom ring
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _orient(bm, axis)
    return _new(name, bm)


def sphere(name, radius, segments=24, rings=12):
    """UV sphere centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    return _new(name, bm)


def profile(name, points, depth, axis="Y"):
    """Extrude a closed 2D outline (list of (u, v) in metres) by depth, centred on the origin.

    axis='Y': points are (x, z), extruded along Y  -> side profiles (hull, wedge, ramp)
    axis='X': points are (y, z), extruded along X  -> front profiles
    axis='Z': points are (x, y), extruded along Z  -> plan shapes (deck plates)
    The outline must not cross itself. Winding order does not matter.
    """
    if len(points) < 3:
        raise ValueError("profile needs at least 3 points")
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, -depth / 2)) for u, v in points]
    hi = [bm.verts.new((u, v, depth / 2)) for u, v in points]
    n = len(points)
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # points were laid out in the XY plane and extruded along Z; rotate into place
    rot = {"Z": Matrix.Identity(4),
           "Y": Matrix.Rotation(math.radians(90), 4, "X"),     # (u,v,w) -> (u,-w,v)
           "X": Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")}
    if axis.upper() not in rot:
        raise ValueError(f"axis must be 'X', 'Y' or 'Z', got {axis!r}")
    bmesh.ops.transform(bm, matrix=rot[axis.upper()], verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _new(name, bm)


# ---------------------------------------------------------- curved forms
# outline_* return lists of (u, v) points for profile(), loft() and revolve(). Use them instead of
# hand-typed polygons wherever a surface should read as curved.

def outline_ellipse(width, height, segments=24, cx=0.0, cy=0.0):
    """Ellipse outline width x height centred on (cx, cy). Starts at +u, counter-clockwise."""
    return [(cx + width / 2 * math.cos(2 * math.pi * i / segments),
             cy + height / 2 * math.sin(2 * math.pi * i / segments)) for i in range(segments)]


def outline_superellipse(width, height, n=3.0, segments=32, cx=0.0, cy=0.0, n_bottom=None):
    """Soft-box outline: n=2 is an ellipse, 3-4 a rounded hull section, 6+ nearly a box with round corners.

    n_bottom: a different n for the lower half (v < cy), e.g. n=2.5 round top, n_bottom=5 flat belly.
    Starts at +u, counter-clockwise; same segments -> same point count, ready for loft().
    """
    pts = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        c, s = math.cos(a), math.sin(a)
        e = n if (s >= 0 or n_bottom is None) else n_bottom
        pts.append((cx + width / 2 * math.copysign(abs(c) ** (2 / e), c),
                    cy + height / 2 * math.copysign(abs(s) ** (2 / e), s)))
    return pts


def outline_rounded_rect(width, height, radius, corner_segments=4, cx=0.0, cy=0.0):
    """Rectangle width x height with rounded corners (radius > 0, clamped to fit). 4 * (corner_segments + 1) points."""
    if radius <= 0:
        raise ValueError("radius must be > 0 (use a plain point list for sharp corners)")
    r = min(radius, width / 2 - 1e-3, height / 2 - 1e-3)
    hw, hh = width / 2 - r, height / 2 - r
    pts = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(corner_segments + 1):
            a = math.pi / 2 * (k + j / corner_segments)
            pts.append((cx + sx * hw + r * math.cos(a), cy + sy * hh + r * math.sin(a)))
    return pts


def outline_arc(cx, cy, radius, start_deg, end_deg, segments=8):
    """Points along a circular arc, both ends included. Concatenate with other points to build curved outlines."""
    return [(cx + radius * math.cos(math.radians(start_deg + (end_deg - start_deg) * i / segments)),
             cy + radius * math.sin(math.radians(start_deg + (end_deg - start_deg) * i / segments)))
            for i in range(segments + 1)]


def outline_smooth(points, subdivisions=4, closed=True):
    """Turn a coarse polygon into a smooth curve through every point (Catmull-Rom spline).

    Give a point a third value True, e.g. (0.4, 0.0, True), to keep it a sharp corner (tips, trailing edges).
    Each edge becomes `subdivisions` segments. The result is clamped to the input's bounding box, so a
    side profile drawn to bp["size"] still measures bp["size"].
    """
    pts = [(float(p[0]), float(p[1])) for p in points]
    sharp = [len(p) > 2 and bool(p[2]) for p in points]
    n = len(pts)
    if n < 2:
        raise ValueError("outline_smooth needs at least 2 points")
    lo_u, hi_u = min(p[0] for p in pts), max(p[0] for p in pts)
    lo_v, hi_v = min(p[1] for p in pts), max(p[1] for p in pts)

    def tangent(i):
        if sharp[i] or (not closed and i in (0, n - 1)):
            return (0.0, 0.0)
        a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        return ((b[0] - a[0]) / 2, (b[1] - a[1]) / 2)

    out = []
    for i in range(n if closed else n - 1):
        p0, p1 = pts[i], pts[(i + 1) % n]
        m0, m1 = tangent(i), tangent((i + 1) % n)
        for k in range(subdivisions):
            t = k / subdivisions
            h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
            h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            u = h00 * p0[0] + h10 * m0[0] + h01 * p1[0] + h11 * m1[0]
            v = h00 * p0[1] + h10 * m0[1] + h01 * p1[1] + h11 * m1[1]
            out.append((min(max(u, lo_u), hi_u), min(max(v, lo_v), hi_v)))
    if not closed:
        out.append(pts[-1])
    return out


def _area2(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))


def _place(axis, u, v, t):
    """Cross-section coords (u, v) at position t on axis -> (x, y, z). Matches profile()'s (u, v) planes."""
    return {"Y": (u, t, v), "X": (t, u, v), "Z": (u, v, t)}[axis]


def _smooth_stations(sections, steps):
    """Catmull-Rom through the stations, per outline point, so the skin curves along its length."""
    n = max(len(o) for _, o in sections)
    rows = [[(float(t), float(p[0]), float(p[1])) for p in (o if len(o) > 1 else o * n)] for t, o in sections]
    lo = [min(r[i][k] for r in rows for i in range(n)) for k in range(3)]
    hi = [max(r[i][k] for r in rows for i in range(n)) for k in range(3)]
    out = []
    m = len(rows)
    for s in range(m - 1):
        for k in range(steps):
            u = k / steps
            ring = []
            for i in range(n):
                p0, p1, p2, p3 = (rows[max(s - 1, 0)][i], rows[s][i], rows[s + 1][i], rows[min(s + 2, m - 1)][i])
                pt = []
                for c in range(3):
                    v = 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u * u
                               + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * u ** 3)
                    pt.append(min(max(v, lo[c]), hi[c]))
                ring.append(pt)
            if k == 0:
                out.append((rows[s][0][0], sections[s][1]))   # the given station, unchanged (keeps tips)
            else:
                out.append((sum(p[0] for p in ring) / n, [(p[1], p[2]) for p in ring]))
    out.append(sections[-1])
    return out


def loft(name, sections, axis="Y", smooth=3):
    """Skin one smooth solid through cross-sections along axis (fuselages, hulls, carapaces, limbs, pods).

    sections: [(t, outline), ...] in order along the axis; t = position on the axis (metres),
    outline = [(u, v), ...] in the cross-section plane. Every full outline needs the SAME point count and
    the same start side: build them with the same outline_* helper and segments.
      axis='Y': (u, v) = (x, z)    axis='X': (u, v) = (y, z)    axis='Z': (u, v) = (x, y)
    Offset an outline (cx/cy) to move that station up/down or sideways (e.g. a nose lower than the cockpit).
    The first or last outline may be one point [(u, v)]: the skin closes to a tip there. Other ends are capped.
    smooth: rings per gap between stations; the skin follows a spline through the stations (1 = straight
    segments with a kink at each station). 5-8 stations are plenty.
    tris ~= 2 * points * (stations - 1) * smooth. Shaded smooth, hard edges > 40 deg.
    """
    axis = axis.upper()
    if axis not in ("X", "Y", "Z"):
        raise ValueError(f"axis must be 'X', 'Y' or 'Z', got {axis!r}")
    if len(sections) < 2:
        raise ValueError("loft needs at least 2 sections")
    full = [len(o) for _, o in sections if len(o) > 1]
    if not full or len(set(full)) != 1:
        raise ValueError(f"every outline must have the same number of points, got {[len(o) for _, o in sections]}")
    for i, (_, o) in enumerate(sections):
        if len(o) == 1 and 0 < i < len(sections) - 1:
            raise ValueError("only the first or last section may be a single-point tip")
        if len(o) == 2:
            raise ValueError("an outline needs 1 point (tip) or at least 3")
    sections = [(t, [(float(p[0]), float(p[1])) for p in o]) for t, o in sections]
    for i, (_, o) in enumerate(sections):     # one winding for every ring, start point kept
        if len(o) > 2 and _area2(o) < 0:
            sections[i] = (sections[i][0], [o[0]] + o[:0:-1])
    if smooth and smooth > 1:
        sections = _smooth_stations(sections, int(smooth))
    bm = bmesh.new()
    rings = []
    for t, outline in sections:
        pts = [(float(p[0]), float(p[1])) for p in outline]
        if len(pts) > 2 and _area2(pts) < 0:
            pts = [pts[0]] + pts[:0:-1]
        rings.append([bm.verts.new(_place(axis, u, v, float(t))) for u, v in pts])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            raise ValueError("two tips in a row")
        if len(a) == 1:
            for i in range(len(b)):
                bm.faces.new((a[0], b[i], b[(i + 1) % len(b)]))
        elif len(b) == 1:
            for i in range(len(a)):
                bm.faces.new((a[i], a[(i + 1) % len(a)], b[0]))
        else:
            for i in range(len(a)):
                j = (i + 1) % len(a)
                bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return shade_auto(_new(name, bm), 40)


def revolve(name, points, segments=24, axis="Z"):
    """Lathe: spin a side profile around axis (domes, turret bodies, nozzles, pads, stepped barrels, knobs).

    points: [(r, h), ...] from one end to the other; r >= 0 is the distance from the axis, h the position
    along it. An end point with r == 0 closes that end on the axis (a dome or point); an end off the axis
    is capped flat. Use outline_arc / outline_smooth to round the profile. Hard edges > 40 deg stay crisp.
    """
    if len(points) < 2:
        raise ValueError("revolve needs at least 2 points")
    for i, (r, _) in enumerate(points):
        if r < 0:
            raise ValueError("r must be >= 0")
        if r < 1e-6 and 0 < i < len(points) - 1:
            raise ValueError("only the first or last point may lie on the axis (r == 0)")
    bm = bmesh.new()
    rings = []
    for r, h in points:
        if r < 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, h))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segments),
                                        r * math.sin(2 * math.pi * i / segments), h))
                          for i in range(segments)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            raise ValueError("two axis points in a row")
        if len(a) == 1:
            for i in range(segments):
                bm.faces.new((a[0], b[i], b[(i + 1) % segments]))
        elif len(b) == 1:
            for i in range(segments):
                bm.faces.new((a[i], a[(i + 1) % segments], b[0]))
        else:
            for i in range(segments):
                j = (i + 1) % segments
                bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _orient(bm, axis)
    return shade_auto(_new(name, bm), 40)


# ----------------------------------------------------------- transforms

def move(ob, x=0.0, y=0.0, z=0.0):
    """Translate the object's mesh in place by (x, y, z) metres. Returns ob."""
    ob.data.transform(Matrix.Translation((x, y, z)))
    ob.data.update()
    return ob


def rotate(ob, x_deg=0.0, y_deg=0.0, z_deg=0.0):
    """Rotate the object's mesh about the origin (XYZ euler, degrees). Returns ob."""
    m = (Matrix.Rotation(math.radians(z_deg), 4, "Z")
         @ Matrix.Rotation(math.radians(y_deg), 4, "Y")
         @ Matrix.Rotation(math.radians(x_deg), 4, "X"))
    ob.data.transform(m)
    ob.data.update()
    return ob


def scale(ob, x=1.0, y=1.0, z=1.0):
    """Scale the object's mesh about the origin. Negative values are rejected."""
    if min(x, y, z) <= 0:
        raise ValueError("scale factors must be positive; use mirror() to flip")
    ob.data.transform(Matrix.Diagonal((x, y, z, 1.0)))
    ob.data.update()
    return ob


def bake_transform(ob):
    """Bake ob.location/rotation/scale into the mesh and reset the object transform."""
    ob.data.transform(ob.matrix_basis)
    ob.matrix_basis = Matrix.Identity(4)
    if ob.parent is None:
        ob.matrix_world = Matrix.Identity(4)   # matrix_world is stale until the depsgraph updates
    ob.data.update()
    return ob


def copy(ob, name):
    """Duplicate an object with its own mesh data."""
    new = ob.copy()
    new.data = ob.data.copy()
    new.name = name
    new.data.name = name
    _collection().objects.link(new)
    return new


def delete(ob):
    """Remove an object and its mesh if nothing else uses it."""
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


# ---------------------------------------------------------- combining

def join(name, objs):
    """Merge objects (baking their transforms) into one new object. Inputs are deleted."""
    objs = [o for o in objs if o is not None]
    if not objs:
        raise ValueError("join() got no objects")
    bm = bmesh.new()
    mats = []
    for o in objs:
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        remap = []
        for m in tmp.materials:
            if m is not None and m not in mats:
                mats.append(m)
            remap.append(mats.index(m) if m is not None else 0)
        for p in tmp.polygons:
            p.material_index = remap[p.material_index] if p.material_index < len(remap) else 0
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    for o in objs:
        delete(o)
    ob = _new(name, bm)
    for m in mats:
        ob.data.materials.append(m)
    return ob


def boolean(target, cutter, op="DIFFERENCE", solver="EXACT"):
    """Boolean the cutter into target (op: DIFFERENCE, UNION, INTERSECT). Cutter is deleted.

    Position the cutter with move()/rotate() first. Both meshes should be closed.
    solver: 'EXACT' (default, robust), 'FLOAT' (fast), 'MANIFOLD' (fast, needs manifold input).
    """
    _apply_modifier(target, "BOOLEAN", object=cutter, operation=op, solver=solver)
    delete(cutter)
    return target


def mirror(ob, axis="X", merge=True):
    """Mirror the mesh across the object's origin on axis, keeping both halves."""
    idx = "XYZ".index(axis.upper())
    return _apply_modifier(ob, "MIRROR", use_axis=tuple(i == idx for i in range(3)),
                           use_mirror_merge=merge)


def array(ob, count, offset):
    """Repeat the mesh count times, each copy shifted by offset=(x, y, z) metres. Returns ob."""
    if count < 1:
        raise ValueError("count must be >= 1")
    return _apply_modifier(ob, "ARRAY", count=count, use_relative_offset=False,
                           use_constant_offset=True, constant_offset_displace=Vector(offset))


def ring_array(ob, count, radius, axis="Z", name=None):
    """Place count copies of ob evenly on a circle of radius around the origin; returns one object.

    The source object is consumed. Useful for bolts, wheels on a hub, vents.
    """
    copies = []
    for i in range(count):
        c = copy(ob, f"{ob.name}_{i}")
        ang = 2 * math.pi * i / count
        if axis.upper() == "Z":
            move(c, radius, 0, 0)
            rotate(c, z_deg=math.degrees(ang))
        elif axis.upper() == "Y":
            move(c, radius, 0, 0)
            rotate(c, y_deg=math.degrees(ang))
        else:
            move(c, 0, radius, 0)
            rotate(c, x_deg=math.degrees(ang))
        copies.append(c)
    result_name = name or ob.name
    delete(ob)
    return join(result_name, copies)


# ---------------------------------------------------------- surface ops

def bevel_edges(ob, width, segments=2, angle_deg=30):
    """Bevel edges sharper than angle_deg. width in metres (try 0.01-0.03 for armour)."""
    return _apply_modifier(ob, "BEVEL", width=width, segments=segments,
                           limit_method="ANGLE", angle_limit=math.radians(angle_deg))


def solidify(ob, thickness, offset=-1.0):
    """Give a thin/open surface real thickness (metres)."""
    return _apply_modifier(ob, "SOLIDIFY", thickness=thickness, offset=offset)


def subdivide(ob, levels=1, crease_angle_deg=None):
    """Catmull-Clark smoothing: turn a coarse cage (box, profile, loft) into a smooth form. Tris x 4**levels.

    crease_angle_deg: edges sharper than this stay crisp (e.g. 50 keeps panel edges and rounds gentle bends).
    Corners and edges pull inward, so finish with K.fit(ob, bp["size"]) to restore the exact size.
    """
    if crease_angle_deg is not None:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        layer = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
        limit = math.radians(crease_angle_deg)
        for e in bm.edges:
            e[layer] = 1.0 if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit else 0.0
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    _apply_modifier(ob, "SUBSURF", levels=levels, render_levels=levels)
    return shade_auto(ob, 40)


def taper(ob, axis="Y", factor=0.8):
    """Linearly shrink the cross-section along axis: the +axis end ends up `factor` times as wide."""
    idx = "XYZ".index(axis.upper())
    me = ob.data
    coords = [v.co[idx] for v in me.vertices]
    lo, hi = min(coords), max(coords)
    span = (hi - lo) or 1.0
    for v in me.vertices:
        t = (v.co[idx] - lo) / span
        s = 1.0 + (factor - 1.0) * t
        for k in range(3):
            if k != idx:
                v.co[k] *= s
    me.update()
    return ob


def shade_auto(ob, angle_deg=30):
    """Smooth shading with hard edges above angle_deg (replaces old auto-smooth)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    limit = math.radians(angle_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) > limit:
            e.smooth = False
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


# ---------------------------------------------------------- materials

def material(name, color=(0.5, 0.5, 0.5), metallic=0.0, roughness=0.5):
    """Get or create a Principled BSDF material. color is linear RGB 0-1."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (color[0], color[1], color[2], 1.0)
    mat.metallic = metallic
    mat.roughness = roughness
    tree = mat.node_tree
    if tree is not None:
        bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            values = {"Base Color": (color[0], color[1], color[2], 1.0),
                      "Metallic": metallic, "Roughness": roughness}
            for key, value in values.items():
                if key in bsdf.inputs:
                    bsdf.inputs[key].default_value = value
    return mat


def assign(ob, mat):
    """Give the whole object a single material (replaces existing slots)."""
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0
    return ob


# ---------------------------------------------------------- measuring

def dims(ob):
    """Return the object's mesh bounding-box size (x, y, z) in metres, ignoring object transform."""
    xs = [v.co.x for v in ob.data.vertices]
    ys = [v.co.y for v in ob.data.vertices]
    zs = [v.co.z for v in ob.data.vertices]
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))


def center(ob):
    """Move the mesh so its bounding box is centred on the origin. Returns ob."""
    vs = ob.data.vertices
    mid = [(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)]
    return move(ob, -mid[0], -mid[1], -mid[2])


def fit(ob, size):
    """Scale the mesh non-uniformly so its bounding box is exactly size=(x, y, z), centred."""
    center(ob)
    d = dims(ob)
    return scale(ob, *(size[i] / d[i] if d[i] > 1e-9 else 1.0 for i in range(3)))
