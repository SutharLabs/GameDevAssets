"""Rebuild the editable Blender master, eight portable GLBs and pack receipt."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy


HERE = Path(__file__).resolve().parent
PACK = HERE.parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from metal_terrace_geometry import FINISHES, standard_modules


def make_materials():
    materials = {}
    for finish, (color, roughness, metallic) in FINISHES.items():
        material = bpy.data.materials.new(f"Terrace {finish.title()}")
        material.diffuse_color = (*color, 1.0)
        material.use_nodes = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metallic
        materials[finish] = material
    return materials


def ensure_closed(part):
    edges = Counter(
        tuple(sorted((a, b))) for face in part.faces for a, b in zip(face, (*face[1:], face[0]))
    )
    if any(count != 2 for count in edges.values()):
        raise ValueError(f"Part is not a closed shell {part.name}")


def make_mesh(name, parts, materials, collection):
    vertices, faces, finishes = [], [], []
    for part in parts:
        ensure_closed(part)
        start = len(vertices)
        vertices.extend(part.vertices)
        faces.extend(tuple(start + index for index in face) for face in part.faces)
        finishes.extend([part.finish] * len(part.faces))

    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    slots = list(dict.fromkeys(finishes))
    for finish in slots:
        data.materials.append(materials[finish])
    uv = data.uv_layers.new(name="Metric UV")
    for face, finish in zip(data.polygons, finishes, strict=True):
        if face.area <= 1e-8:
            raise ValueError(f"Degenerate face on {name}")
        face.material_index = slots.index(finish)
        normal_axis = max(range(3), key=lambda axis: abs(face.normal[axis]))
        uv_axes = tuple(axis for axis in range(3) if axis != normal_axis)
        for loop_index in face.loop_indices:
            point = data.vertices[data.loops[loop_index].vertex_index].co
            uv.data[loop_index].uv = tuple(point[axis] for axis in uv_axes)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj


def describe(name, path, parts, pivot):
    package = path.read_bytes()
    magic, version, length, json_length, kind = struct.unpack_from("<4s4I", package)
    if (magic, version, length, kind) != (b"glTF", 2, len(package), 0x4E4F534A):
        raise ValueError(f"Invalid standalone GLB {path.name}")
    document = json.loads(package[20:20 + json_length])
    if any("uri" in buffer for buffer in document["buffers"]):
        raise ValueError(f"External buffer in {path.name}")
    primitives = document["meshes"][0]["primitives"]
    positions = [(x, z, -y) for part in parts for x, y, z in part.vertices]
    return {
        "id": name,
        "path": path.relative_to(PACK).as_posix(),
        "bytes": len(package),
        "sha256": hashlib.sha256(package).hexdigest(),
        "triangles": sum(document["accessors"][primitive["indices"]]["count"] // 3 for primitive in primitives),
        "materials": len({primitive["material"] for primitive in primitives}),
        "bounds_m": {key: [round(selector(axis), 6) for axis in zip(*positions)]
                     for key, selector in (("min", min), ("max", max))},
        "origin_m": [0, 0, 0],
        "pivot": pivot,
        "textures": [],
        "optional_gltf_extensions": document.get("extensionsUsed", []),
        "provenance": {
            "author": "SutharLabs",
            "source": "source/metal_terrace_geometry.py",
            "license": "LicenseRef-SutharLabs-Internal",
        },
    }


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    bpy.context.preferences.filepaths.save_version = 0
    materials = make_materials()
    output = PACK / "runtime"
    output.mkdir(exist_ok=True)
    assets = []

    modules = standard_modules()
    temporary = bpy.data.collections.new("Runtime Export")
    scene.collection.children.link(temporary)
    for name, (parts, pivot) in modules.items():
        obj = make_mesh(name, parts, materials, temporary)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = output / f"{name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", use_selection=True,
                                  export_animations=False)
        assets.append(describe(name, target, parts, pivot))
        geometry = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(geometry)
    bpy.data.collections.remove(temporary)

    for index, (name, (parts, _)) in enumerate(modules.items()):
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        for part in parts:
            obj = make_mesh(part.name, (part,), materials, collection)
            obj.location = (0, -3.1 * index, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "mumbai-metal-terrace.blend"))
    manifest = {
        "schema_version": 1,
        "id": "mumbai-metal-terrace-v001",
        "version": "0.1.0",
        "title": "Mumbai Metal Terrace Covers and Grilles",
        "description": "Individual fit-ready covering, bearing and straight metal grille GLBs.",
        "license": "LicenseRef-SutharLabs-Internal",
        "dependencies": [],
        "coordinate_system": {"handedness": "right", "units": "metres", "up": "+Y", "streetward": "-Z"},
        "default_sheet": {"width_m": 1.20, "depth_m": 2.40, "rise_to_rear_m": 0.20, "ribs": 8},
        "assets": assets,
    }
    (PACK / "asset.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Exported {len(assets)} individually verified modules", flush=True)


if __name__ == "__main__":
    main()
