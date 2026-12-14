def build_tail_section(bp: PartSpec) -> Object:
    """Tail section between the engines: tapers in height and width toward the rear (+Y), with a slot vent in its rear face.

    Input:  bp["size"] = [1.2, 3, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, hz), (hy, hz - 0.3), (hy, -hz + 0.2)
        -> body = K.profile(name, points, depth=w, axis="X")
      - K.taper(body, axis="Y", factor=0.7)   (narrower at the rear)
      - rear vent: cut = K.box(name, (0.35, 0.1, 0.12)); K.move(cut, y=hy, z=0.0); K.boolean(body, cut)
      - K.bevel_edges(body, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile: tall at front (-Y), shorter at rear (+Y)
    points = [(-hy, -hz), (-hy, hz), (hy, hz - 0.3), (hy, -hz + 0.2)]
    body = K.profile("tail_body", points, depth=w, axis="X")

    # Taper toward the rear (+Y)
    K.taper(body, axis="Y", factor=0.7)

    # Rear vent slot: cut a box into the rear face
    cut = K.box("vent_cut", (0.35, 0.1, 0.12))
    K.move(cut, y=hy, z=0.0)
    K.boolean(body, cut)

    # Bevel sharp edges for visual polish
    K.bevel_edges(body, 0.02, segments=1)

    return body
