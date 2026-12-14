def build_sensor_eye(bp: PartSpec) -> Object:
    """Red optical lens sitting in the sensor socket: short cylinder along Y with a flattened dome on its front (-Y).

    Input:  bp["size"] = [0.1, 0.06, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - barrel = K.cylinder(name, radius=r, depth=l * 0.6, segments=16, axis="Y"); K.move(barrel, y=l * 0.2)   (back at +l/2)
      - dome = K.sphere(name, radius=r * 0.8, segments=16, rings=8); K.scale(dome, y=0.5); K.move(dome, y=-l / 2 + r * 0.4)   (front at -l/2)
      - return K.join(name, [barrel, dome])
    """
    w, l, h = bp["size"]
    r = w / 2
    name = bp["id"]

    # Barrel: cylindrical body along Y, positioned at the back (+Y side)
    barrel = K.cylinder(f"{name}_barrel", radius=r, depth=l * 0.6, segments=16, axis="Y")
    K.move(barrel, y=l * 0.2)

    # Dome: flattened sphere on the front (-Y side)
    dome = K.sphere(f"{name}_dome", radius=r * 0.8, segments=16, rings=8)
    K.scale(dome, y=0.5)
    K.move(dome, y=-l / 2 + r * 0.4)

    # Join into single object and assign red sensor material
    result = K.join(name, [barrel, dome])
    K.assign(result, K.material("sensor_red", color=(0.8, 0.05, 0.05), metallic=0.3, roughness=0.2))
    return result
