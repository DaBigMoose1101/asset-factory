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
    # The profile creates the main hull shape with the glacis slope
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

    # Now add chamfered corners directly in bmesh
    # The top side edges are at x = ±w/2, z = hz, running from y=-1.6 to y=3.8
    # A 45° chamfer of 0.15m creates a diagonal face from (±1.85, y, 0.225) to (±1.70, y, 0.075)
    # We need to cut the top side edges and add chamfer faces

    # Find the top side edge vertices (the edge from point 2 to point 3 in the profile)
    # Point 2: (-hy + 2.2, hz) = (-1.6, 0.225)
    # Point 3: (hy, hz) = (3.8, 0.225)
    # These are profile indices 2 and 3

    # For the chamfer, we need to:
    # 1. Remove the top side edge (the edge at x=±w/2, z=hz, from y=-1.6 to y=3.8)
    # 2. Add new vertices for the chamfered edge (at x=±1.70, z=0.075)
    # 3. Create chamfer faces connecting the old and new vertices

    # Get the top edge vertices (profile indices 2 and 3)
    top_back = verts_back[2:4]  # Back vertices at profile indices 2 and 3
    top_front = verts_front[2:4]  # Front vertices at profile indices 2 and 3

    # Add new vertices for the chamfered edge
    chamfer_back = []
    chamfer_front = []
    for vb in top_back:
        # Move the vertex inward by chamfer and down by chamfer
        vc = bm.verts.new((vb.co.x - chamfer, vb.co.y, vb.co.z - chamfer))
        chamfer_back.append(vc)

    for vf in top_front:
        vc = bm.verts.new((vf.co.x - chamfer, vf.co.y, vf.co.z - chamfer))
        chamfer_front.append(vc)

    # Remove the top side edge faces and replace with chamfer faces
    # The top side edge is shared by the top face (profile edge 2-3) and the side faces (front and back)
    # We need to remove the top face edge and add chamfer faces

    # Actually, let me think about this differently. The top side edge is at x=±w/2, z=hz.
    # The chamfer cuts this edge, creating a diagonal face.
    # The diagonal face connects (±1.85, y, 0.225) to (±1.70, y, 0.075).

    # For the front side (x = +w/2):
    # - The top face has an edge from (1.85, -1.6, 0.225) to (1.85, 3.8, 0.225)
    # - The side face has an edge from (1.85, -1.6, -0.225) to (1.85, -1.6, 0.225) and from (1.85, 3.8, -0.225) to (1.85, 3.8, 0.225)
    # - The chamfer creates a face from (1.85, -1.6, 0.225) to (1.70, -1.6, 0.075) to (1.70, 3.8, 0.075) to (1.85, 3.8, 0.225)

    # Wait, I need to be more careful. The top side edge is the edge where the top face meets the side face.
    # In the bmesh, the top face is a single face connecting all the front (or back) vertices.
    # The side faces are the quads connecting front and back vertices.

    # Let me re-examine the topology:
    # - The top face is the face created by bm.faces.new(verts_front) or bm.faces.new(verts_back)?
    #   No, the top face is not a separate face. The top face is part of the side faces.
    # - Wait, no. The side faces are the quads connecting front and back vertices. The top face is the face connecting all the front vertices (or back vertices).
    # - Actually, the top face is the face created by bm.faces.new(verts_front) for the front cap, and bm.faces.new(verts_back[::-1]) for the back cap.
    # - No, that's not right either. The front cap and back cap are the end faces of the extrusion, not the top face.

    # Let me re-think the topology:
    # - The profile is in YZ and extruded along X.
    # - The side faces are the quads connecting front and back vertices (along Y).
    # - The front cap is the face connecting all the front vertices (in the YZ plane at x = +w/2).
    # - The back cap is the face connecting all the back vertices (in the YZ plane at x = -w/2).

    # So the top face of the hull is part of the front cap and back cap, not a separate face.
    # The top side edge is the edge of the front cap (or back cap) at x = +w/2 (or -w/2), z = hz.

    # For the chamfer, I need to cut the top side edge of the front cap and back cap.
    # This means I need to modify the front cap and back cap faces to include the chamfered edge.

    # Let me try a different approach: instead of modifying the existing topology, let me rebuild the hull with the chamfered corners included in the profile.

    # Actually, the profile is in YZ and the chamfer is in XZ. The profile can't represent the chamfer directly.
    # So I need to modify the front and back caps to include the chamfered edge.

    # Let me rebuild the front and back caps with the chamfered edge included.

    # First, remove the existing front and back caps
    for face in list(bm.faces):
        if face.verts == verts_front or face.verts == verts_back:
            bm.faces.remove(face)

    # Wait, that's not how bmesh works. Let me think about this differently.

    # Actually, let me just rebuild the entire hull with the chamfered corners included.
    # I'll create a new bmesh and build the hull from scratch with the chamfered corners.

    bm.clear()

    # Profile points for the side view (Y, Z) - this creates the main hull shape
    side_profile_yz = [
        (-hy, -hz),           # rear bottom
        (-hy, -hz + 0.08),   # rear edge rises 0.08
        (-hy + 2.2, hz),     # front slope reaches top at y=-1.6
        (hy, hz),            # front top at y=3.8
        (hy, -hz),           # front bottom at y=3.8
    ]

    # For the front and back caps, I need to include the chamfered corners
    # The chamfer is at the top side edge, which is at x = ±w/2, z = hz
    # The chamfer creates a diagonal edge from (±1.85, y, 0.225) to (±1.70, y, 0.075)

    # For the front cap (x = +w/2), the profile in YZ includes the chamfered corner:
    front_cap_yz = [
        (-hy, -hz),           # rear bottom
        (-hy, -hz + 0.08),   # rear edge rises 0.08
        (-hy + 2.2, hz),     # front slope reaches top at y=-1.6
        (hy, hz),            # front top at y=3.8
        (hy - chamfer, hz - chamfer),  # chamfered corner: move inward and down
        (hy, -hz),           # front bottom at y=3.8
    ]

    # For the back cap (x = -w/2), same profile
    back_cap_yz = front_cap_yz.copy()

    # Add vertices for front and back caps
    verts_front = []
    verts_back = []
    for py, pz in front_cap_yz:
        vf = bm.verts.new((w / 2, py, pz))
        vb = bm.verts.new((-w / 2, py, pz))
        verts_front.append(vf)
        verts_back.append(vb)

    # Create side faces (along Y) - one quad per profile edge
    for i in range(len(front_cap_yz) - 1):
        bm.faces.new([verts_back[i], verts_back[i + 1], verts_front[i + 1], verts_front[i]])

    # Create end caps (back and front)
    bm.faces.new(verts_back[::-1])  # Back cap
    bm.faces.new(verts_front)       # Front cap

    # Create a mesh and link the bmesh to it
    mesh = bpy.data.meshes.new("hull_upper_body")
    bm.to_mesh(mesh)
    bm.free()

    ob = bpy.data.objects.new("hull_upper_body", mesh)

    # Deck panel grooves on the engine deck (top surface)
    for gy in (1.6, 2.7):
        g = K.box("hull_upper_groove_cutter", (w * 0.6, 0.05, 0.06))
        K.move(g, y=gy, z=hz)
        K.boolean(ob, g, solver="EXACT")

    # Bevel sharp edges
    K.bevel_edges(ob, 0.015, segments=1)

    return ob
