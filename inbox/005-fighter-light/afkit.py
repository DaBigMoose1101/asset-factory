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


def subdivide(ob, levels=1):
    """Catmull-Clark smoothing (organic/rounded shapes). Multiplies poly count by 4**levels."""
    return _apply_modifier(ob, "SUBSURF", levels=levels, render_levels=levels)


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
