def build_canopy(bp: PartSpec) -> Object:
    """Faceted canopy: intersection of a side profile (sloped windscreen, flat top, sloped rear) and a front arch profile.

    Input:  bp["size"] = [0.9, 2.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy + 0.9, hz), (hy - 0.6, hz), (hy, -hz) -> side = K.profile(name, points, depth=w * 1.2, axis="X")
      - front arch (x, z): (-hx, -hz), (hx, -hz), (0.8 * hx, 0.0), (0.45 * hx, hz), (-0.45 * hx, hz), (-0.8 * hx, 0.0)
        -> arch = K.profile(name, points, depth=l * 1.2, axis="Y")
      - K.boolean(side, arch, op="INTERSECT")   (faceted glass canopy)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Side profile: (y, z) points, extruded along X axis
    # Creates the characteristic canopy side view with sloped windscreen, flat top, sloped rear
    side_points = [
        (-hy, -hz),           # rear bottom
        (-hy + 0.9, hz),      # front top (windscreen peak)
        (hy - 0.6, hz),       # rear top
        (hy, -hz),            # front bottom
    ]
    side = K.profile("canopy_side", side_points, depth=w * 1.2, axis="X")

    # Front arch: (x, z) points, extruded along Y axis
    # Creates the arched cross-section of the canopy
    arch_points = [
        (-hx, -hz),           # left bottom
        (hx, -hz),            # right bottom
        (0.8 * hx, 0.0),      # right center (arch curve)
        (0.45 * hx, hz),      # right top
        (-0.45 * hx, hz),     # left top
        (-0.8 * hx, 0.0),     # left center (arch curve)
    ]
    arch = K.profile("canopy_arch", arch_points, depth=l * 1.2, axis="Y")

    # Intersect the two profiles to get the faceted canopy shape
    canopy = K.boolean(side, arch, op="INTERSECT")

    return canopy
