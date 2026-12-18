"""Deterministic geometry checks. These are the asset factory's unit tests.

Every check is derived from the blueprint, so nobody (human or model) writes
tests by hand: a part passes when its mesh matches the numbers the planner set.
"""
import bpy  # noqa: F401  (bmesh needs bpy loaded first)
import bmesh
from mathutils import Vector


def mesh_stats(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.edges.ensure_lookup_table()
    stats = {
        "verts": len(bm.verts),
        "faces": len(bm.faces),
        "tris": sum(len(f.verts) - 2 for f in bm.faces),
        "non_manifold_edges": sum(1 for e in bm.edges if not e.is_manifold and e.link_faces),
        "boundary_edges": sum(1 for e in bm.edges if e.is_boundary),
        "loose_verts": sum(1 for v in bm.verts if not v.link_edges),
        "loose_edges": sum(1 for e in bm.edges if not e.link_faces),
        "degenerate_faces": sum(1 for f in bm.faces if f.calc_area() < 1e-10),
    }
    closed = stats["non_manifold_edges"] == 0 and stats["boundary_edges"] == 0 and stats["faces"] > 0
    stats["closed"] = closed
    stats["volume"] = bm.calc_volume(signed=True) if closed else 0.0
    bm.free()
    return stats


def local_dims(ob):
    vs = ob.data.vertices
    if not len(vs):
        return (0.0, 0.0, 0.0)
    return tuple(max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3))


def world_aabb(ob):
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.data.vertices]
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def aabb_gap(a, b):
    """Largest per-axis separation between two AABBs (0 or negative = touching/overlapping)."""
    (alo, ahi), (blo, bhi) = a, b
    return max(max(blo[i] - ahi[i], alo[i] - bhi[i]) for i in range(3))


def _corners(ob):
    lo, hi = world_aabb(ob)
    return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]


def _inside(ob, point):
    """Point-in-closed-mesh test via the closest surface point's normal (objects are world-baked)."""
    ok, loc, normal, _ = ob.closest_point_on_mesh(ob.matrix_world.inverted() @ point)
    if not ok:
        return False
    return (loc - (ob.matrix_world.inverted() @ point)).dot(normal) >= -1e-4


def _check(name, ok, detail=""):
    return {"name": name, "ok": bool(ok), "detail": detail}


def part_checks(ob, part, defaults):
    """Checks for one built part in its own frame (centred, before placement)."""
    out = []
    st = mesh_stats(ob)
    if st["faces"] == 0:
        return [_check("has_geometry", False, "function returned an object with no faces")], st

    size = part["size"]
    rel = part.get("tol", defaults.get("size_tol_rel", 0.05))
    abs_min = defaults.get("size_tol_abs", 0.01)
    got = local_dims(ob)
    for i, axis in enumerate("xyz"):
        tol = max(rel * size[i], abs_min)
        ok = abs(got[i] - size[i]) <= tol
        out.append(_check(f"size_{axis}", ok,
                          f"got {got[i]:.3f} m, expected {size[i]:.3f} +/- {tol:.3f}"))

    max_tris = part.get("max_tris")
    if max_tris:
        out.append(_check("tri_budget", st["tris"] <= max_tris, f"{st['tris']} tris, budget {max_tris}"))

    if not part.get("open", False):
        out.append(_check("closed_manifold", st["closed"],
                          f"{st['non_manifold_edges']} non-manifold, {st['boundary_edges']} open edges"))
        if st["closed"]:
            out.append(_check("normals_outward", st["volume"] > 0,
                              f"signed volume {st['volume']:.4f} m3 (negative means inside-out)"))
    out.append(_check("no_loose_geometry", st["loose_verts"] == 0 and st["loose_edges"] == 0,
                      f"{st['loose_verts']} loose verts, {st['loose_edges']} loose edges"))
    out.append(_check("no_degenerate_faces", st["degenerate_faces"] == 0,
                      f"{st['degenerate_faces']} zero-area faces"))
    has_mat = any(m is not None for m in ob.data.materials)
    out.append(_check("has_material", has_mat, "no material assigned" if not has_mat else ""))
    if part.get("tier") == "final":
        out += final_checks(ob, defaults, st)
    return out, st


def final_checks(ob, defaults, st):
    """Extra checks for game meshes: micro edges and sliver faces break welding, baking and LODs.

    A sliver is a face narrower than `sliver_width_m` (area / longest edge), the debris boolean cuts
    leave behind. Long thin faces of a dense cylinder are fine: they are millimetres wide."""
    min_edge = defaults.get("min_edge_m", 0.0005)
    min_width = defaults.get("sliver_width_m", 0.0003)
    max_frac = defaults.get("max_bad_fraction", 0.01)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    edges = len(bm.edges) or 1
    micro = sum(1 for e in bm.edges if e.calc_length() < min_edge)
    slivers = 0
    for f in bm.faces:
        longest = max(e.calc_length() for e in f.edges)
        if longest > min_edge and f.calc_area() / longest < min_width:
            slivers += 1
    n = len(bm.faces) or 1
    bm.free()
    st["micro_edges"] = micro
    st["sliver_faces"] = slivers
    return [
        _check("no_micro_edges", micro / edges <= max_frac,
               f"{micro} of {edges} edges shorter than {min_edge * 1000:.1f} mm (allowed {max_frac:.0%})"),
        _check("few_sliver_faces", slivers / n <= max_frac,
               f"{slivers} of {n} faces narrower than {min_width * 1000:.1f} mm (allowed {max_frac:.0%}); "
               "usually from boolean cuts through dense geometry: cut fewer, simpler cutters"),
    ]


def assembly_checks(placed, blueprint, defaults):
    """Whole-asset checks on placed objects. placed: list of (part, object, is_base)."""
    out = []
    boxes = {}
    for part, ob, _ in placed:
        lo, hi = world_aabb(ob)
        if part["id"] in boxes:
            plo, phi = boxes[part["id"]]
            lo = Vector((min(lo[i], plo[i]) for i in range(3)))
            hi = Vector((max(hi[i], phi[i]) for i in range(3)))
        boxes[part["id"]] = (lo, hi)

    attach_tol = defaults.get("attach_tol", 0.02)
    for part, _, is_base in placed:
        tgt = part.get("attach_to")
        if not is_base or not tgt:
            continue
        if tgt not in boxes:
            out.append(_check(f"attached:{part['id']}", False, f"attach_to target {tgt!r} was not built"))
            continue
        gap = aabb_gap(boxes[part["id"]], boxes[tgt])
        out.append(_check(f"attached:{part['id']}", gap <= attach_tol,
                          f"gap to {tgt} is {max(gap, 0):.3f} m (allowed {attach_tol})"))

    visual = [(p, o) for p, o, _ in placed if p.get("role", "visual") == "visual"]
    if blueprint.get("ground") and visual:
        zmin = min(world_aabb(o)[0].z for _, o in visual)
        out.append(_check("on_ground", abs(zmin) <= attach_tol,
                          f"lowest visual point z={zmin:.3f} m, expected 0"))

    if visual:
        shells = [o for p, o in visual if mesh_stats(o)["closed"]]
        for p, o, is_base in placed:
            if p.get("role") == "component" and is_base:
                outside = [c for c in _corners(o) if not any(_inside(s, c) for s in shells)]
                out.append(_check(f"component_inside:{p['id']}", not outside,
                                  f"{len(outside)} of 8 corners stick out of the armour/visual mesh"
                                  if outside else "enclosed"))

    total = sum(mesh_stats(o)["tris"] for p, o in visual)
    key = "tris_final" if defaults.get("tier") == "final" else "tris_lod0"
    budget = blueprint.get("budget", {}).get(key)
    if budget:
        out.append(_check("asset_tri_budget", total <= budget, f"{total} tris, budget {budget}"))
    return out, {"tris_visual": total}
