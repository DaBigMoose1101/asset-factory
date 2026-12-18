"""Texture stage: full PBR texture sets from the bakes and the look preset, game materials, review sheet.

Per texture set:
  material id map  rasterised from UV0 (which material covers each texel)
  look preset      looks.PRESETS[look.preset] turns ao + curvature + material params into maps
  raw maps         final/textures/raw/<set>_<map>.png: base_color (sRGB), normal (16-bit, OpenGL),
                   roughness, metallic, ao, emissive (sRGB, only when a material glows)
Then every mesh gets one material per texture set, M_<asset>_<set> (Principled + the raw maps), so
the .blend, the GLB and the review sheet show the real textures. Export packs channels per engine.
"""
import os
import shutil

import bpy  # bpy first: bmesh needs it when bpy is a module
import numpy as np

import gamemesh as GM
import looks
import render
import uv as UV
from bake import save_image


def load_gray(path, res):
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    if tuple(img.size) != (res, res):
        img.scale(res, res)
    px = np.empty(res * res * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(res, res, 4)[..., 0]


def material_map(meshes, ts, res):
    """Index into ts['materials'] per texel of UV0 (-1 where no face of the set lands)."""
    names = ts["materials"]
    index = {n: i for i, n in enumerate(names)}
    mat = np.full((res, res), -1, dtype=np.int64)
    for ob in meshes:
        tris, _, ids = UV._tris([ob], UV.UV0, lambda m, lt: m in index)
        if not len(tris):
            continue
        me = ob.data
        mats = [m.name if m else "" for m in me.materials]
        poly_mat = np.array([index.get(mats[p.material_index], -1) if mats else -1 for p in me.polygons])
        owner, _ = UV.rasterise(tris, ids, res)
        hit = owner >= 0
        mat[hit] = poly_mat[owner[hit]]
    return mat


def dilate_arr(arr, filled, px):
    """Pad values outward from filled texels by px pixels (arr: res x res or res x res x c)."""
    a = arr.astype(np.float32).copy()
    f = filled.copy()
    expand = a.ndim == 2
    if expand:
        a = a[..., None]
    for _ in range(px):
        if f.all():
            break
        acc = np.zeros_like(a)
        cnt = np.zeros(f.shape, dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            sf = np.roll(f, (dy, dx), axis=(0, 1))
            acc += np.roll(a, (dy, dx), axis=(0, 1)) * sf[..., None]
            cnt += sf
        grow = (~f) & (cnt > 0)
        a[grow] = acc[grow] / cnt[grow][:, None]
        f |= grow
    return a[..., 0] if expand else a


def to_srgb(lin):
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def write_png(path, arr, srgb=False, depth="8"):
    """arr: res x res (gray) or res x res x 3, linear 0-1 (converted to sRGB when srgb)."""
    res = arr.shape[0]
    rgb = np.repeat(arr[..., None], 3, axis=2) if arr.ndim == 2 else arr
    if srgb:
        rgb = to_srgb(rgb)
    rgba = np.concatenate([rgb, np.ones((res, res, 1), dtype=np.float32)], axis=2).astype(np.float32)
    name = os.path.basename(path)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, res, res, alpha=False, float_buffer=depth == "16")
    img.colorspace_settings.name = "Non-Color"     # pixels are written as-is; sRGB is already applied
    img.pixels.foreach_set(rgba.ravel())
    save_image(img, path, depth)
    bpy.data.images.remove(img)


def game_material(name, files, emission_strength):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def tex(key, colorspace):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(files[key], check_existing=True)
        node.image.colorspace_settings.name = colorspace
        node.label = key
        return node

    nt.links.new(tex("base_color", "sRGB").outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex("roughness", "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tex("metallic", "Non-Color").outputs["Color"], bsdf.inputs["Metallic"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("normal", "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if "emissive" in files:
        nt.links.new(tex("emissive", "sRGB").outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    ao = tex("ao", "Non-Color")            # kept for the exporters; Blender itself does not use AO maps
    ao.name = "af_ao"
    mat["af_emission_strength"] = emission_strength
    return mat


def assign_set_materials(meshes, sets, mats):
    """Replace each mesh's source materials with one material per texture set."""
    of = {m: ts["name"] for ts in sets for m in ts["materials"]}
    for ob in meshes:
        me = ob.data
        src = [m.name if m else "" for m in me.materials]
        used = []
        for p in me.polygons:
            s = of.get(src[p.material_index] if src else "", sets[0]["name"])
            if s not in used:
                used.append(s)
        remap = [used.index(of.get(n, sets[0]["name"])) for n in src] or [0]
        idx = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("material_index", idx)
        idx = np.array(remap, dtype=np.int32)[np.clip(idx, 0, len(remap) - 1)]
        me.materials.clear()
        for s in used:
            me.materials.append(mats[s])
        me.polygons.foreach_set("material_index", idx)
        me.update()


def run(bp, cfg, job, profile):
    bcfg = cfg.get("bake", {})
    tcfg = cfg.get("texture", {})
    meshes = GM.game_meshes()
    objs = list(meshes.values())
    sets = GM.texture_sets(bp, meshes)
    look = dict(bp.get("look") or {})
    preset = looks.PRESETS[look.get("preset", "clean_stylized")]
    bakedir = os.path.join(job, "final", "bake")
    rawdir = os.path.join(job, "final", "textures", "raw")
    if os.path.isdir(rawdir):
        shutil.rmtree(rawdir)
    os.makedirs(rawdir)
    report = {"look": look.get("preset", "clean_stylized"), "sets": {}}
    mats = {}
    checks = []
    for ts in sets:
        res = int(bcfg.get("test_resolution") or ts["resolution"])
        n = ts["name"]
        users = [o for o in objs if any(m and m.name in ts["materials"] for m in o.data.materials)]
        mat = material_map(users, ts, res)
        filled = mat >= 0
        ctx = {"mat": mat, "look": look,
               "ao": load_gray(os.path.join(bakedir, f"{n}_ao.png"), res),
               "curv": load_gray(os.path.join(bakedir, f"{n}_curvature.png"), res),
               "materials": [dict(bp.get("materials", {}).get(m, {}), name=m) for m in ts["materials"]]}
        maps = preset(ctx)
        pad = tcfg.get("dilate_px", 16)
        files = {}
        for key, srgb in (("base_color", True), ("roughness", False), ("metallic", False), ("ao", False)):
            arr = maps["base" if key == "base_color" else key]
            files[key] = os.path.join(rawdir, f"{n}_{key}.png")
            write_png(files[key], dilate_arr(arr, filled, pad), srgb=srgb)
        if maps["emission_strength"] > 0:
            files["emissive"] = os.path.join(rawdir, f"{n}_emissive.png")
            write_png(files["emissive"], dilate_arr(maps["emissive"], filled, pad), srgb=True)
        files["normal"] = os.path.join(rawdir, f"{n}_normal.png")
        shutil.copy(os.path.join(bakedir, f"{n}_normal.png"), files["normal"])
        mname = profile.get("naming", {}).get("material", "M_{asset}_{material}").format(
            asset=bp["asset"], material=n)
        mats[n] = game_material(mname, files, maps["emission_strength"])
        cover = float(filled.mean())
        report["sets"][n] = {"resolution": res, "maps": sorted(os.path.basename(p) for p in files.values()),
                             "material": mname, "coverage_pct": round(100 * cover, 1),
                             "emission_strength": maps["emission_strength"]}
        checks.append({"name": f"texture_coverage:{n}", "ok": cover > 0.05,
                       "detail": f"{100 * cover:.1f} % of texels belong to a material"})
    assign_set_materials(objs, sets, mats)
    for o in GM.components():
        o.hide_render = True
    sheet = os.path.join(job, "final", "textures", "sheet_textured.png")
    render.contact_sheet(objs, sheet, "materials", engines=["CYCLES"],
                         size=tcfg.get("sheet_size", 512), samples=tcfg.get("sheet_samples", 32))
    report["sheet"] = os.path.relpath(sheet, job)
    GM.write_json(os.path.join(job, "final", "textures", "texture_report.json"), report)
    return {"texture": report, "checks": checks,
            "summary": "; ".join(f"{n}: {len(v['maps'])} maps at {v['resolution']} px ({v['material']})"
                                 for n, v in report["sets"].items()) + f"; sheet {report['sheet']}"}
