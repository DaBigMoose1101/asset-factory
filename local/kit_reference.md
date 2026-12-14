# afkit reference (generated)

```
K.box(name, size, bevel=0.0, bevel_segments=2)  - Box centred on the origin. size=(x, y, z) in metres. Optional edge bevel width.
K.cylinder(name, radius, depth, segments=24, axis='Z')  - Closed cylinder centred on the origin, running along axis ('X', 'Y' or 'Z').
K.cone(name, radius_bottom, radius_top, depth, segments=24, axis='Z')  - Cone or frustum centred on the origin. radius_top may be 0. Bottom is at -axis.
K.tube(name, radius_outer, radius_inner, depth, segments=24, axis='Z')  - Hollow tube (gun barrel, pipe, ring) centred on the origin along axis.
K.sphere(name, radius, segments=24, rings=12)  - UV sphere centred on the origin.
K.profile(name, points, depth, axis='Y')  - Extrude a closed 2D outline (list of (u, v) in metres) by depth, centred on the origin.
      axis='Y': points are (x, z), extruded along Y  -> side profiles (hull, wedge, ramp)
      axis='X': points are (y, z), extruded along X  -> front profiles
      axis='Z': points are (x, y), extruded along Z  -> plan shapes (deck plates)
      The outline must not cross itself. Winding order does not matter.
K.outline_ellipse(width, height, segments=24, cx=0.0, cy=0.0)  - Ellipse outline width x height centred on (cx, cy). Starts at +u, counter-clockwise.
K.outline_superellipse(width, height, n=3.0, segments=32, cx=0.0, cy=0.0, n_bottom=None)  - Soft-box outline: n=2 is an ellipse, 3-4 a rounded hull section, 6+ nearly a box with round corners.
      n_bottom: a different n for the lower half (v < cy), e.g. n=2.5 round top, n_bottom=5 flat belly.
      Starts at +u, counter-clockwise; same segments -> same point count, ready for loft().
K.outline_rounded_rect(width, height, radius, corner_segments=4, cx=0.0, cy=0.0)  - Rectangle width x height with rounded corners (radius > 0, clamped to fit). 4 * (corner_segments + 1) points.
K.outline_arc(cx, cy, radius, start_deg, end_deg, segments=8)  - Points along a circular arc, both ends included. Concatenate with other points to build curved outlines.
K.outline_smooth(points, subdivisions=4, closed=True)  - Turn a coarse polygon into a smooth curve through every point (Catmull-Rom spline).
      Give a point a third value True, e.g. (0.4, 0.0, True), to keep it a sharp corner (tips, trailing edges).
      Each edge becomes `subdivisions` segments. The result is clamped to the input's bounding box, so a
      side profile drawn to bp["size"] still measures bp["size"].
K.loft(name, sections, axis='Y', smooth=3)  - Skin one smooth solid through cross-sections along axis (fuselages, hulls, carapaces, limbs, pods).
      sections: [(t, outline), ...] in order along the axis; t = position on the axis (metres),
      outline = [(u, v), ...] in the cross-section plane. Every full outline needs the SAME point count and
      the same start side: build them with the same outline_* helper and segments.
      axis='Y': (u, v) = (x, z)    axis='X': (u, v) = (y, z)    axis='Z': (u, v) = (x, y)
      Offset an outline (cx/cy) to move that station up/down or sideways (e.g. a nose lower than the cockpit).
      The first or last outline may be one point [(u, v)]: the skin closes to a tip there. Other ends are capped.
      smooth: rings per gap between stations; the skin follows a spline through the stations (1 = straight
      segments with a kink at each station). 5-8 stations are plenty.
      tris ~= 2 * points * (stations - 1) * smooth. Shaded smooth, hard edges > 40 deg.
K.revolve(name, points, segments=24, axis='Z')  - Lathe: spin a side profile around axis (domes, turret bodies, nozzles, pads, stepped barrels, knobs).
      points: [(r, h), ...] from one end to the other; r >= 0 is the distance from the axis, h the position
      along it. An end point with r == 0 closes that end on the axis (a dome or point); an end off the axis
      is capped flat. Use outline_arc / outline_smooth to round the profile. Hard edges > 40 deg stay crisp.
K.move(ob, x=0.0, y=0.0, z=0.0)  - Translate the object's mesh in place by (x, y, z) metres. Returns ob.
K.rotate(ob, x_deg=0.0, y_deg=0.0, z_deg=0.0)  - Rotate the object's mesh about the origin (XYZ euler, degrees). Returns ob.
K.scale(ob, x=1.0, y=1.0, z=1.0)  - Scale the object's mesh about the origin. Negative values are rejected.
K.bake_transform(ob)  - Bake ob.location/rotation/scale into the mesh and reset the object transform.
K.copy(ob, name)  - Duplicate an object with its own mesh data.
K.delete(ob)  - Remove an object and its mesh if nothing else uses it.
K.join(name, objs)  - Merge objects (baking their transforms) into one new object. Inputs are deleted.
K.boolean(target, cutter, op='DIFFERENCE', solver='EXACT')  - Boolean the cutter into target (op: DIFFERENCE, UNION, INTERSECT). Cutter is deleted.
      Position the cutter with move()/rotate() first. Both meshes should be closed.
      solver: 'EXACT' (default, robust), 'FLOAT' (fast), 'MANIFOLD' (fast, needs manifold input).
K.mirror(ob, axis='X', merge=True)  - Mirror the mesh across the object's origin on axis, keeping both halves.
K.array(ob, count, offset)  - Repeat the mesh count times, each copy shifted by offset=(x, y, z) metres. Returns ob.
K.ring_array(ob, count, radius, axis='Z', name=None)  - Place count copies of ob evenly on a circle of radius around the origin; returns one object.
      The source object is consumed. Useful for bolts, wheels on a hub, vents.
K.bevel_edges(ob, width, segments=2, angle_deg=30)  - Bevel edges sharper than angle_deg. width in metres (try 0.01-0.03 for armour).
K.solidify(ob, thickness, offset=-1.0)  - Give a thin/open surface real thickness (metres).
K.subdivide(ob, levels=1, crease_angle_deg=None)  - Catmull-Clark smoothing: turn a coarse cage (box, profile, loft) into a smooth form. Tris x 4**levels.
      crease_angle_deg: edges sharper than this stay crisp (e.g. 50 keeps panel edges and rounds gentle bends).
      Corners and edges pull inward, so finish with K.fit(ob, bp["size"]) to restore the exact size.
K.taper(ob, axis='Y', factor=0.8)  - Linearly shrink the cross-section along axis: the +axis end ends up `factor` times as wide.
K.shade_auto(ob, angle_deg=30)  - Smooth shading with hard edges above angle_deg (replaces old auto-smooth).
K.material(name, color=(0.5, 0.5, 0.5), metallic=0.0, roughness=0.5)  - Get or create a Principled BSDF material. color is linear RGB 0-1.
K.assign(ob, mat)  - Give the whole object a single material (replaces existing slots).
K.dims(ob)  - Return the object's mesh bounding-box size (x, y, z) in metres, ignoring object transform.
K.center(ob)  - Move the mesh so its bounding box is centred on the origin. Returns ob.
K.fit(ob, size)  - Scale the mesh non-uniformly so its bounding box is exactly size=(x, y, z), centred.
```
