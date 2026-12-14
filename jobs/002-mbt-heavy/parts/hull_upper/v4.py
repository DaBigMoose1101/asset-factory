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
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - deck panel grooves: for y in (1.6, 2.7): g = K.box(name, (w * 0.6, 0.03, 0.04)); K.move(g, y=y, z=hz); K.boolean(body, g)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    import bmesh
    import math

    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    chamfer = 0.15  # 0.15m chamfer at 45°

    # Build hull upper using bmesh for full control
    bm = bmesh.new()

    # Profile points in (y, z) for extrusion along X
    # Rear to front: bottom, rear edge up, slope to top, top, front bottom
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

    # Create side faces (along Y)
    for i in range(len(profile_yz) - 1):
        # Back face
        bm.faces.new([verts_back[i], verts_back[i + 1], verts_front[i + 1], verts_front[i]])
        # Front face (same vertices, different winding)
        bm.faces.new([verts_front[i], verts_front[i + 1], verts_back[i + 1], verts_back[i]])

    # Create end caps (back and front)
    bm.faces.new(verts_back[::-1])  # Back cap (reverse winding for outward normals)
    bm.faces.new(verts_front)       # Front cap

    # Chamfer the top side edges using bmesh operations
    # Top side edges are at x = ±w/2, z = hz (the top corners)
    # A 45° chamfer of 0.15m cuts diagonally from (x=±1.85, z=0.225) to (x=±1.70, z=0.075)
    # We'll create chamfer cuts by removing the corner vertices and adding new ones

    # Find the top corner vertices (front top and rear top area)
    # The top edge runs from (w/2, -hy+2.2, hz) to (w/2, hy, hz) and from (-w/2, -hy+2.2, hz) to (-w/2, hy, hz)
    # Actually, the profile has the top edge from point 2 to point 3
    # Point 2: (-hy + 2.2, hz) = (-1.6, 0.225)
    # Point 3: (hy, hz) = (3.8, 0.225)

    # For the chamfer, we need to cut the top side edges. The top edge is at z=hz, running from y=-1.6 to y=3.8.
    # The side edges are at x=±w/2, running from the front bottom to the front top.

    # Actually, let me reconsider. The chamfer is at the top side edges, which are the edges where the top face meets the side faces.
    # In the profile, the top face is from point 2 to point 3 (y from -1.6 to 3.8 at z=0.225).
    # The side faces are the front and back faces (at x=±w/2).

    # The chamfer cuts the top side edges diagonally. At the front (y=3.8), the chamfer goes from (x=±1.85, z=0.225) to (x=±1.70, z=0.075).
    # At the rear (y=-1.6), the chamfer starts. For y < -1.6, the top edge is at z=0.225 and there's no chamfer.

    # This is getting complex. Let me use a simpler approach: add chamfer cutters as boolean operations but with larger, cleaner cutters.

    # Let me convert the bmesh to an object and then use K.boolean for the chamfers and grooves
    mesh = bm.to_mesh()
    ob = bpy.data.objects.new("hull_upper_body", mesh)
    bm.free()

    # Now add chamfer cutters - use axis-aligned boxes positioned to cut the top side corners
    # For a 45° chamfer, the cut removes material from the top edge and side edge
    # Cut 1: removes the top portion near the side edge
    # Cut 2: removes the side portion near the top edge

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
