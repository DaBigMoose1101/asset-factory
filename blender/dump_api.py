"""Dump a version-matched API index from the Blender that will run the jobs.

The linter uses it to reject hallucinated names before Blender ever runs:
unknown attributes, operators, modifier types, node types, enum values and
Principled BSDF socket names. Rebuild it whenever you upgrade Blender.
"""
import builtins
import json
import sys

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
import mathutils


def _rna_names():
    names = set()
    structs = 0
    for name in dir(bpy.types):
        t = getattr(bpy.types, name, None)
        rna = getattr(t, "bl_rna", None)
        if rna is None:
            continue
        structs += 1
        names.update(p.identifier for p in rna.properties)
        names.update(f.identifier for f in rna.functions)
        names.update(n for n in dir(t) if not n.startswith("__"))
    return names, structs


def _enum(struct, prop):
    return [i.identifier for i in struct.bl_rna.properties[prop].enum_items]


def dump(out_path):
    rna, structs = _rna_names()
    py_names = set()
    for mod in (mathutils, bmesh, bmesh.types, bmesh.ops, bmesh.utils, bmesh.geometry):
        py_names.update(n for n in dir(mod) if not n.startswith("__"))
    for t in (mathutils.Vector, mathutils.Matrix, mathutils.Euler, mathutils.Quaternion,
              mathutils.Color, bmesh.types.BMesh, bmesh.types.BMVert, bmesh.types.BMEdge,
              bmesh.types.BMFace, bmesh.types.BMLoop, bmesh.types.BMLayerAccessLoop,
              bmesh.types.BMVertSeq, bmesh.types.BMEdgeSeq, bmesh.types.BMFaceSeq,
              list, dict, str, tuple, set, int, float, bool, bytes):
        py_names.update(n for n in dir(t) if not n.startswith("__"))
    py_names.update(n for n in dir(builtins) if not n.startswith("__"))

    ops = {}
    for mod_name in dir(bpy.ops):
        if mod_name.startswith("_"):
            continue
        ops[mod_name] = sorted(n for n in dir(getattr(bpy.ops, mod_name)) if not n.startswith("_"))

    node_types = sorted(
        getattr(getattr(bpy.types, n), "bl_rna").identifier
        for n in dir(bpy.types)
        if n.startswith(("ShaderNode", "GeometryNode", "CompositorNode", "FunctionNode", "NodeGroup"))
    )
    mat = bpy.data.materials.new("_af_probe")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    principled = [s.name for s in bsdf.inputs]
    bpy.data.materials.remove(mat)

    index = {
        "blender": bpy.app.version_string,
        "python": sys.version.split()[0],
        "rna_structs": structs,
        "names": sorted(rna | py_names),
        "operators": ops,
        "modifier_types": _enum(bpy.types.Modifier, "type"),
        "boolean_solvers": _enum(bpy.types.BooleanModifier, "solver"),
        "boolean_operations": _enum(bpy.types.BooleanModifier, "operation"),
        "render_engines": [e for e in _enum(bpy.types.RenderSettings, "engine")],
        "node_types": node_types,
        "principled_inputs": principled,
        "bmesh_ops": sorted(n for n in dir(bmesh.ops) if not n.startswith("_")),
    }
    with open(out_path, "w") as fh:
        json.dump(index, fh)
    return index
