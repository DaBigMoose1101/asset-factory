def build_hull_upper(bp: PartSpec) -> Object:
    """Upper hull deck overhanging the tracks: long heavy shallow glacis, chamfered top side edges, two shallow panel grooves on the engine deck.

    Input:  bp["size"] = [3.7, 7.6, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (heavy glacis: front 2.2 m slopes down to 0.08 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(ob, cutter)   (0.15 m chamfer along each top side edge)
      - deck panel grooves: for y in (1.6, 2.7): g = K.box(name, (w * 0.6, 0.03, 0.04)); K.move(g, y=y, z=hz); K.boolean(ob, g)
      - K.bevel_edges(ob, 0.015, segments=1)
    """
    import bmesh
    import math

    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    chamfer = 0.15  # 0.15m chamfer at 45°

    # Build hull upper using bmesh for full control
    bm = bmesh.new()

    # Profile points in (y, z) for extrusion along X
    profile_yz = [
        (-hy, -hz),           # rear bottom
        (-hy, -hz + 0.08),   # rear edge rises 0.08
        (-hy + 2.2, hz),     # front slope reaches top at y=-1.6
        (hy, hz),            # front top at y=3.8
        (hy, -hz),           # front bottom at y=3.8
    ]

    # Add vertices for front and back faces
    verts_front = []
    verts_back = []
    for py, pz in profile_yz:
        vf = bm.verts.new((w / 2, py, pz))
        vb = bm.verts.new((-w / 2, py, pz))
        verts_front.append(vf)
        verts_back.append(vb)

    # Create side faces (along Y) - one quad per profile edge
    for i in range(len(profile_yz) - 1):
        bm.faces.new([verts_back[i], verts_back[i + 1], verts_front[i + 1], verts_front[i]])

    # Create end caps (back and front)
    bm.faces.new(verts_back[::-1])  # Back cap
    bm.faces.new(verts_front)       # Front cap

    # Create a mesh and link the bmesh to it
    mesh = bpy.data.meshes.new("hull_upper_body")
    bm.to_mesh(mesh)
    bm.free()

    ob = bpy.data.objects.new("hull_upper_body", mesh)

    # Chamfer cutters on both top side edges
    # Use axis-aligned boxes positioned to cut the top side corners
    for sx in (-1, 1):
        # Top cut: removes material from z=hz down to z=hz-chamfer near the side edge
        cutter1 = K.box("hull_upper_chamfer_cut1", (0.3, l, chamfer))
        K.move(cutter1, x=sx * (w / 2 - 0.15), z=hz - chamfer / 2)
        K.boolean(ob, cutter1, solver="EXACT")

        # Side cut: removes material from x=w/2 inward near the top
        cutter2 = K.box("hull_upper_chamfer_cut2", (chamfer, l, 0.3))
        K.move(cutter2, x=sx * (w / 2 - chamfer / 2), z=hz - 0.15)
        K.boolean(ob, cutter2, solver="EXACT")

    # Deck panel grooves on the engine deck (top surface)
    for gy in (1.6, 2.7):
        g = K.box("hull_upper_groove_cutter", (w * 0.6, 0.05, 0.06))
        K.move(g, y=gy, z=hz)
        K.boolean(ob, g, solver="EXACT")

    # Bevel sharp edges
    K.bevel_edges(ob, 0.015, segments=1)

    return ob
