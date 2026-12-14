def build_track_left(bp: PartSpec) -> Object:
    """One track run seen from the side: stadium-shaped belt with five road wheels on the outer (+X) face.

    Input:  bp["size"] = [0.6, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; c = l / 2 - r   (centres of the two end arcs at y = -c and y = +c)
      - stadium outline (y, z): 12 segments per end; front arc points (-c - r*sin(t), r*cos(t)) for t in 0..pi,
        rear arc (c + r*sin(t), -r*cos(t)) for t in 0..pi   (13 points each, no duplicates)
      - belt = K.profile(name, points, depth=w - 0.05, axis="X"); K.move(belt, x=-0.025)   (outer face at x = w/2 - 0.05)
      - wheel = K.cylinder(name, radius=0.3, depth=0.1, segments=16, axis="X"), moved to (w/2 - 0.05, -2*s, -0.1)
        with s = 2 * c / 4; K.array(wheel, 5, (0, s, 0))   (five wheels from y = -c to y = +c, protruding 0.05 m)
      - K.boolean(belt, wheel, op="UNION")
    """
    w, l, h = bp["size"]
    r = h / 2
    c = l / 2 - r

    # Stadium outline in (y, z): front arc (left) + rear arc (right)
    front_arc = []
    for i in range(13):
        t = i * math.pi / 12
        front_arc.append((-c - r * math.sin(t), r * math.cos(t)))

    rear_arc = []
    for i in range(13):
        t = i * math.pi / 12
        rear_arc.append((c + r * math.sin(t), -r * math.cos(t)))

    points = front_arc + rear_arc  # 26 points forming the closed stadium shape

    # Extrude the profile along X to form the track belt
    belt = K.profile("track_belt", points, depth=w - 0.05, axis="X")
    K.move(belt, x=-0.025)  # shift so outer face is at x = w/2 - 0.05

    # Road wheels on the outer (+X) face
    s = 2 * c / 4  # spacing between wheels
    wheel = K.cylinder("track_wheel", radius=0.3, depth=0.1, segments=16, axis="X")
    K.move(wheel, x=w / 2 - 0.05, y=-2 * s, z=-0.1)
    wheel = K.array(wheel, 5, (0, s, 0))  # 5 wheels from y=-c to y=+c

    # Union wheels into the belt
    K.boolean(belt, wheel, op="UNION")

    return belt
