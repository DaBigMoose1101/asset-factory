"""sentry - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

The planner (Claude) writes each stub's typed signature and contract docstring.
The local model implements the body in place, between the FACTORY markers.
Build around the origin; the runner centres the result and places it.
"""
from __future__ import annotations

import math
import random
from typing import TypedDict

import bpy  # noqa: F401
import bmesh  # noqa: F401
from bpy.types import Object
from mathutils import Matrix, Vector  # noqa: F401

import afkit as K

random.seed(7)


class PartSpec(TypedDict, total=False):
    """The part's blueprint entry, passed as bp."""
    id: str
    size: list[float]        # [x, y, z] metres: the part's bounding box
    desc: str
    features: list[str]
    material: str
    max_tris: int
    open: bool               # True if the mesh may have open edges


# FACTORY:BEGIN base_plate
def build_base_plate(bp: PartSpec) -> Object:
    """prototype base_plate

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    return K.cylinder("base_plate", sx / 2, sz, 12, "Z")
# FACTORY:END base_plate


# FACTORY:BEGIN base_plate@final
def build_base_plate_final(bp: PartSpec) -> Object:
    """final base_plate

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    r = sx / 2
    pts = [(0.0, -sz / 2), (r - 0.03, -sz / 2), (r, -sz / 2 + 0.03), (r, sz * 0.1), (r - 0.05, sz * 0.25),
           (r * 0.45, sz * 0.25), (r * 0.4, sz / 2), (0.0, sz / 2)]
    return K.revolve("base_plate", pts, 32, "Z")
# FACTORY:END base_plate@final


# FACTORY:BEGIN pedestal
def build_pedestal(bp: PartSpec) -> Object:
    """prototype pedestal

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    return K.cylinder("pedestal", sx / 2, sz, 12, "Z")
# FACTORY:END pedestal


# FACTORY:BEGIN pedestal@final
def build_pedestal_final(bp: PartSpec) -> Object:
    """final pedestal

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    col = K.cylinder("col", sx / 2 * 0.8, sz, 32, "Z")
    ring = K.cylinder("ring", sx / 2, sz * 0.12, 32, "Z")
    K.move(ring, 0, 0, sz / 2 - sz * 0.06)
    return K.join("pedestal", [col, ring])
# FACTORY:END pedestal@final


# FACTORY:BEGIN head_body
def build_head_body(bp: PartSpec) -> Object:
    """prototype head_body

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    return K.box("head_body", bp["size"], bevel=0.02)
# FACTORY:END head_body


# FACTORY:BEGIN head_body@final
def build_head_body_final(bp: PartSpec) -> Object:
    """final head_body

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    return K.box("head_body", bp["size"], bevel=0.05, bevel_segments=3)
# FACTORY:END head_body@final


# FACTORY:BEGIN barrel
def build_barrel(bp: PartSpec) -> Object:
    """prototype barrel

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    return K.cylinder("barrel", sx / 2, sy, 10, "Y")
# FACTORY:END barrel


# FACTORY:BEGIN barrel@final
def build_barrel_final(bp: PartSpec) -> Object:
    """final barrel

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    tube = K.tube("tube", sx / 2 * 0.75, sx / 2 * 0.45, sy, 32, "Y")
    ring = K.tube("ring", sx / 2, sx / 2 * 0.45, sy * 0.08, 32, "Y")
    K.move(ring, 0, -sy / 2 + sy * 0.04, 0)
    return K.join("barrel", [tube, ring])
# FACTORY:END barrel@final


# FACTORY:BEGIN sensor_lens
def build_sensor_lens(bp: PartSpec) -> Object:
    """prototype sensor_lens

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    ob = K.sphere("sensor_lens", 0.5, 10, 6)
    return K.fit(ob, bp["size"])
# FACTORY:END sensor_lens


# FACTORY:BEGIN sensor_lens@final
def build_sensor_lens_final(bp: PartSpec) -> Object:
    """final sensor_lens

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    ob = K.sphere("sensor_lens", 0.5, 24, 12)
    return K.fit(ob, bp["size"])
# FACTORY:END sensor_lens@final
