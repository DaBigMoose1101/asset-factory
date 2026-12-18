"""Look presets: turn baked masks + per-material parameters into PBR texture maps, in UV space.

A preset is `fn(ctx) -> maps`. ctx carries (all arrays res x res, image rows bottom-up like Blender):
  mat    int material index into ctx["materials"] per texel (-1 = empty)
  ao     0-1 ambient occlusion            curv  0-1 curvature (0.5 flat, 1 convex, 0 concave)
  materials  [{name, color (linear rgb), metallic, roughness, emission (rgb), emission_strength}]
  look   the blueprint's look block (preset parameters)
It returns linear float maps: base (res,res,3), roughness, metallic, ao (res,res), emissive (res,res,3)
and emission_strength (float: emissive is stored as colour * strength / emission_strength).

To add a look: write a function here, register it in PRESETS, and add its name to blueprint.LOOKS.
"""
import numpy as np


def _per_material(ctx, key, default, dims=1):
    lut = np.array([m.get(key, default) if m.get(key) is not None else default for m in ctx["materials"]]
                   + [default], dtype=np.float32)
    idx = np.where(ctx["mat"] >= 0, ctx["mat"], len(ctx["materials"]))
    out = lut[idx]
    return out if dims > 1 else out.reshape(idx.shape)


def clean_stylized(ctx):
    """Flat colour blocks, gentle AO, soft light edges, darker cavities, little roughness variation."""
    look = ctx["look"]
    ao_strength = look.get("ao_strength", 0.6)
    edge = look.get("edge_highlight", 0.2)
    cavity = look.get("cavity", 0.25)
    rough_edge = look.get("roughness_edge", -0.08)
    rough_cavity = look.get("roughness_cavity", 0.1)

    convex = np.clip((ctx["curv"] - 0.5) * 2.0, 0.0, 1.0)
    concave = np.clip((0.5 - ctx["curv"]) * 2.0, 0.0, 1.0)
    ao_term = 1.0 - ao_strength * (1.0 - ctx["ao"])

    base = _per_material(ctx, "color", (0.5, 0.5, 0.5), dims=3)
    base = base * (ao_term * (1.0 - cavity * concave))[..., None]
    base = base + (edge * convex)[..., None] * (1.0 - base)
    rough = np.clip(_per_material(ctx, "roughness", 0.5) + rough_edge * convex + rough_cavity * concave, 0.04, 1.0)
    metal = _per_material(ctx, "metallic", 0.0)

    strengths = [float(m.get("emission_strength", 1.0)) if m.get("emission") else 0.0 for m in ctx["materials"]]
    top = max(strengths + [0.0])
    emissive = np.zeros_like(base)
    if top > 0:
        em = np.array([[c * s / top for c in (m.get("emission") or (0, 0, 0))]
                       for m, s in zip(ctx["materials"], strengths)] + [[0, 0, 0]], dtype=np.float32)
        idx = np.where(ctx["mat"] >= 0, ctx["mat"], len(ctx["materials"]))
        emissive = em[idx]
    return {"base": np.clip(base, 0.0, 1.0), "roughness": rough, "metallic": metal, "ao": ctx["ao"],
            "emissive": emissive, "emission_strength": top}


PRESETS = {"clean_stylized": clean_stylized}
