def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: three short open tubes side by side, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.24, 0.3, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.12, 0.08), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.06, z=-h / 2 + 0.04)
      - tubes: for x in (-0.075, 0.0, 0.075): t = K.tube(name, radius_outer=0.04, radius_inner=0.03, depth=0.22, segments=10, axis="Y");
        K.rotate(t, x_deg=-30)   (front -Y end rises); K.move(t, x=x, y=-0.03, z=0.03); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Mounting block at the back bottom (y 0.03..0.15, z -0.125..-0.045)
    mount = K.box(f"{name}_mount", (w, 0.12, 0.08))
    K.move(mount, y=l / 2 - 0.06, z=-h / 2 + 0.04)

    # Three open tubes, front (-Y) end raised 30 degrees; their backs sink into the mount.
    # Tilted tube extents: y -0.145..0.085, z -0.06..0.12, so the part fills its bbox.
    for x in (-0.075, 0.0, 0.075):   # 5 mm inside the mount sides (coplanar or sliver faces break the union)
        tube = K.tube(f"{name}_tube", radius_outer=0.04, radius_inner=0.03, depth=0.22,
                      segments=8, axis="Y")
        K.rotate(tube, x_deg=-30)
        K.move(tube, x=x, y=-0.03, z=0.03)
        K.boolean(mount, tube, op="UNION")

    mount.name = name
    return mount
