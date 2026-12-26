"""Verify the modular timber exports and write the pack manifest."""

import hashlib
import json
from collections import Counter, defaultdict
from itertools import pairwise
from math import atan, degrees, isclose
from pathlib import Path
import struct
import sys


sys.dont_write_bytecode = True
from timber_stairs_geometry import (NEWEL_WIDTH, RAIL_HEIGHT, RAIL_WIDTH, StairSpec, TREAD_THICKNESS,
                                    flight_parts, landing_parts, level_railing_parts, ramp_walk_surface,
                                    sloped_railing_parts, stringer_part, tread_part, walking_surfaces)


PACK = Path(__file__).resolve().parent.parent
ID = PACK.name
VERSION = "0.1.0"
TITLE = "Mumbai Timber Stairs and Veranda Railings"
LICENSE = "LicenseRef-SutharLabs-Internal"


def _glb(path):
    content = path.read_bytes()
    magic, version, total, json_bytes, kind = struct.unpack_from("<4sIII4s", content)
    if (magic, version, total, kind) != (b"glTF", 2, len(content), b"JSON"):
        raise ValueError(f"Invalid glTF container {path.name}.")
    return content, json.loads(content[20:20 + json_bytes]), 28 + json_bytes


def _materials(doc, data, payload):
    roles = defaultdict(set)
    for material in doc["materials"]:
        pbr = material["pbrMetallicRoughness"]
        for key, channel in (("baseColorTexture", "sRGB base color"),
                             ("metallicRoughnessTexture", "Linear G roughness, B metallic")):
            texture = doc["textures"][pbr[key]["index"]]
            roles[texture["source"]].add(channel)
        if abs(pbr.get("metallicFactor", 1)) > 1e-6:
            raise ValueError(f"Wood cannot use metallic shading: {material['name']}.")
    textures = []
    for index, image in enumerate(doc["images"]):
        view = doc["bufferViews"][image["bufferView"]]
        start = payload + view.get("byteOffset", 0)
        raw = data[start:start + view["byteLength"]]
        if not raw.startswith(b"\x89PNG\r\n\x1a\n") or not roles[index]:
            raise ValueError(f"Expected an embedded, referenced PNG for {image['name']}.")
        textures.append({"name": image["name"], "dimensions_px": list(struct.unpack_from(">II", raw, 16)),
                         "channels": ", ".join(sorted(roles[index])), "sha256": hashlib.sha256(raw).hexdigest()})
    return textures


def _verify_parts(parts):
    for part in parts:
        edges = Counter()
        for face in part.faces:
            if len(set(face)) != len(face) or any(not 0 <= i < len(part.vertices) for i in face):
                raise ValueError(f"Invalid polygon in {part.name}.")
            for a, b in pairwise((*face, face[0])):
                edges[tuple(sorted((a, b)))] += 1
        if set(edges.values()) != {2}:
            raise ValueError(f"Non-closed mesh part {part.name}.")


def _inspect(name, parts, pivot):
    _verify_parts(parts)
    path = PACK / "runtime" / f"{name}.glb"
    content, doc, payload = _glb(path)
    if len(doc["meshes"]) != 1 or len(doc["nodes"]) != 1 or doc.get("skins") or doc.get("animations"):
        raise ValueError(f"{name} must contain one static mesh at the kit anchor.")
    node = doc["nodes"][0]
    if (node.get("translation", [0, 0, 0]) != [0, 0, 0] or node.get("scale", [1, 1, 1]) != [1, 1, 1]
            or node.get("rotation", [0, 0, 0, 1]) != [0, 0, 0, 1] or "matrix" in node):
        raise ValueError(f"Unexpected node transform on {name}.")
    primitives = doc["meshes"][0]["primitives"]
    if len(primitives) != len(set(part.finish for part in parts)):
        raise ValueError(f"Expected one material draw section per finish on {name}.")
    bounds = [doc["accessors"][p["attributes"]["POSITION"]] for p in primitives]
    low = [min(box["min"][axis] for box in bounds) for axis in range(3)]
    high = [max(box["max"][axis] for box in bounds) for axis in range(3)]
    positions = [(x, z, -y) for part in parts for x, y, z in part.vertices]
    expected = [min(coords) for coords in zip(*positions)] + [max(coords) for coords in zip(*positions)]
    if any(not isclose(a, b, abs_tol=1e-5) for a, b in zip(low+high, expected)):
        raise ValueError(f"Scale, pivot or axis conversion changed on {name}.")
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in primitives)
    if count != sum(len(face)-2 for part in parts for face in part.faces) or not 0 < count <= 2600:
        raise ValueError(f"Unexpected or excessive triangle count on {name}: {count}.")
    return {"id": name, "path": f"runtime/{name}.glb", "bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(), "triangles": count, "materials": len(doc["materials"]),
            "bounds_m": {"min": [round(v, 6) for v in low], "max": [round(v, 6) for v in high]},
            "origin_m": [0, 0, 0], "pivot": pivot, "textures": _materials(doc, content, payload),
            "optional_gltf_extensions": doc.get("extensionsUsed", []),
            "provenance": {"author": "SutharLabs", "source": "source/timber_stairs_geometry.py",
                           "material_source": "source/build_timber_stairs.py", "license": LICENSE}}


def main():
    spec = StairSpec()
    left, right = sloped_railing_parts(spec, -1), sloped_railing_parts(spec, 1)
    deck = landing_parts(spec.clear_width)
    floor, ramp = walking_surfaces(spec), ramp_walk_surface(spec)
    clearance = min(y for part in right for _, y, _ in part.vertices) - max(y for part in left for _, y, _ in part.vertices)
    if (not isclose(clearance, spec.clear_width) or not all(isclose(a[1][0], b[0][0]) for a, b in pairwise(floor))
            or not isclose(floor[-1][1][2], spec.total_rise) or max(z for part in deck for _, _, z in part.vertices) > 1e-7):
        raise ValueError("Timber kit opening, top landing, or walk collision did not align.")
    modules = (
        ("stair-flight", flight_parts(spec), "First tread centre at approach grade."),
        ("stair-tread", (tread_part(),), "Leading edge centre at tread top."),
        ("stair-stringer", (stringer_part(spec),), "Flight toe datum on the stringer centre plane."),
        ("stair-landing", deck, "Near edge centre at deck top."),
        ("stair-rail-left", left, "Flight toe datum with the left offset built in."),
        ("stair-rail-right", right, "Flight toe datum with the right offset built in."),
        ("veranda-rail", level_railing_parts(), "First end on the rail centre plane at deck height."),
    )
    assets = [_inspect(name, parts, pivot) for name, parts, pivot in modules]
    manifest = {
        "schema_version": 1, "id": ID, "version": VERSION, "title": TITLE,
        "description": "Separate timber stair, landing and railing GLBs with embedded, original weathered PBR maps.",
        "license": LICENSE, "dependencies": [],
        "coordinate_system": {"handedness": "right", "units": "metres", "up": "+Y", "ascent": "+X"},
        "assembly": {
            "steps": spec.steps, "rise_m": spec.rise, "going_m": spec.going, "run_m": spec.run,
            "total_rise_m": spec.total_rise, "slope_degrees": round(degrees(atan(spec.rise/spec.going)), 3),
            "clear_width_m": spec.clear_width, "landing_depth_m": 1.20, "board_thickness_m": TREAD_THICKNESS,
            "handrail_centre_height_m": RAIL_HEIGHT, "handrail_width_m": RAIL_WIDTH,
            "newel_width_m": NEWEL_WIDTH, "side_rail_centres_glb_z_m": [spec.rail_center, -spec.rail_center],
            "upper_landing_anchor_m": [spec.run, spec.total_rise, 0],
            "flight_ramp_glb_corners_m": [[x, z, -y] for x, y, z in ramp],
            "collision_policy": "Use the ramp or per-tread walk surfaces plus landing and side-guard primitives in the game.",
        },
        "assets": assets,
    }
    (PACK / "asset.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    for asset in assets:
        print(f"{asset['id']}: {asset['triangles']} triangles, {asset['materials']} materials, {asset['bytes']} bytes")
    print(f"Verified {len(assets)} modules and {clearance:.3f} m clear width.")


if __name__ == "__main__":
    main()
