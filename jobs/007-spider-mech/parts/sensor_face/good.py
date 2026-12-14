def build_sensor_face(bp: PartSpec) -> Object:
    """Dark sensor face under the shell's nose: a block whose front (-Y) face leans back toward the top, three horizontal grille slats on the front, and a round sensor socket ring on the left of the front face.

    Input:  bp["size"] = [0.7, 0.3, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.profile(name, points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis="X")   (points are (y, z))
      - K.bevel_edges(block, 0.015, segments=2)
      - front face y at height z: yf(z) = -l / 2 + 0.04 + 0.06 * (z + h / 2) / h
      - slats: for z in (-0.13, -0.08, -0.03): s = K.box(name, (0.3, 0.04, 0.025)); K.move(s, x=-0.1, y=yf(z) - 0.01, z=z)
      - socket = K.tube(name, radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis="Y"); K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)   (front at -l/2)
      - return K.join(name, [block, slats..., socket])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main block with front face leaning back toward the top
    block = K.profile(name + "_block", points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis="X")
    K.bevel_edges(block, 0.015, segments=2)

    # Helper: front face y position at height z
    def yf(z: float) -> float:
        return -l / 2 + 0.04 + 0.06 * (z + h / 2) / h

    # Three horizontal grille slats on the front face
    slats = []
    for z_pos in (-0.13, -0.08, -0.03):
        s = K.box(name + "_slat", (0.3, 0.04, 0.025))
        K.move(s, x=-0.1, y=yf(z_pos) - 0.01, z=z_pos)
        slats.append(s)

    # Round sensor socket ring on the left of the front face
    socket = K.tube(name + "_socket", radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis="Y")
    K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)

    # Join all parts into a single object
    return K.join(name, [block] + slats + [socket])
