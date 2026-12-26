"""Build the editable Blender scene and runtime GLBs from the common dimensions."""

import argparse
from array import array
import hashlib
from math import cos, exp, pi, sin
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from timber_stairs_geometry import (StairSpec, flight_parts, landing_parts, level_railing_parts,
                                    sloped_railing_parts, stringer_part, tread_part)


def _image(name, size, samples, *, data=False):
    image = bpy.data.images.new(name, width=size, height=size, alpha=False, is_data=data)
    image.pixels.foreach_set(samples)
    image.pack()
    return image


def _wood_maps():
    # Original periodic fibres, dark checks, knots, and faded varnish. The narrow
    # texture axis crosses the grain, and the broad axis follows the beam length.
    n = 384
    rng = Random(3685)
    fibre = [rng.uniform(-0.12, 0.08) for _ in range(n)]
    rough, board, frame, rail = (array("f") for _ in range(4))
    results = ((board, (0.43, 0.27, 0.15)), (frame, (0.27, 0.16, 0.089)), (rail, (0.37, 0.219, 0.113)))
    for y in range(n):
        v = y / n
        for x in range(n):
            u = x / n
            knot = 0.0
            for ux, vy, strength in ((0.32, 0.30, 1.0), (0.75, 0.68, 0.7)):
                du = (u - ux + .5) % 1.0 - .5
                dv = (v - vy + .5) % 1.0 - .5
                knot += strength * exp(-115 * du*du - 340 * dv*dv)
            grain = v + .009*sin(2*pi*(2*u + 4*v)) + .005*sin(2*pi*(5*u - 7*v)) + knot*.028
            ridges = .042*sin(2*pi*22*grain) + .033*cos(2*pi*58*grain) + .021*cos(2*pi*113*grain)
            check = max(0.0, cos(2*pi*19*grain))**16 * max(0.0, cos(2*pi*(2*u + v)))**6
            patina = .065*sin(2*pi*(2*u + 9*v)) + .026*cos(2*pi*(3*u - 17*v))
            shade = ridges + .49*fibre[int(grain*n) % n] + patina - .14*check - .115*knot
            for target, colour in results:
                target.extend((*tuple(max(0.016, min(0.92, c*(1.0 + 2.1*shade))) for c in colour), 1.0))
            r = max(0.50, min(0.96, .79 - .6*patina + .36*max(0.0, shade)))
            rough.extend((r, r, r, 1.0))
    return {"tread": _image("Worn_Timber_Treads_BaseColor", n, board),
            "frame": _image("Weathered_Timber_Frame_BaseColor", n, frame),
            "rail": _image("Aged_Varnish_Rails_BaseColor", n, rail)}, _image("Timber_Roughness", n, rough, data=True)


def _materials():
    images, roughness = _wood_maps()
    materials = {}
    for finish, colour in images.items():
        material = bpy.data.materials.new(f"Mumbai_Timber_{finish.title()}")
        material.use_nodes = True
        nodes, links = material.node_tree.nodes, material.node_tree.links
        shader = nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value = 0.0
        shader.inputs["Roughness"].default_value = .78
        for image, target, xy in ((colour, "Base Color", (-420, 100)), (roughness, "Roughness", (-420, -170))):
            texture = nodes.new("ShaderNodeTexImage")
            texture.image = image
            texture.location = xy
            texture.label = image.name
            links.new(texture.outputs["Color"], shader.inputs[target])
        materials[finish] = material
    return materials


def _mesh(name, parts, collection, materials):
    positions, faces, source = [], [], []
    for part in parts:
        start = len(positions)
        positions.extend(part.vertices)
        faces.extend(tuple(start + i for i in face) for face in part.faces)
        source.extend([part] * len(part.faces))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(positions, [], faces)
    mesh.update()
    finishes = list(dict.fromkeys(part.finish for part in parts))
    for finish in finishes:
        mesh.materials.append(materials[finish])
    uv = mesh.uv_layers.new(name="Timber Grain")
    for polygon, part in zip(mesh.polygons, source):
        polygon.material_index = finishes.index(part.finish)
        normal = polygon.normal
        grain = Vector(part.grain_axis)
        along = grain - grain.dot(normal) * normal
        if along.length < 0.01:
            tangent = Vector((0, 0, 1)) if abs(normal.z) < .95 else Vector((1, 0, 0))
            along = tangent - tangent.dot(normal) * normal
        along.normalize()
        across = normal.cross(along).normalized()
        offset = hashlib.sha256(part.name.encode("utf-8")).digest()
        for index in polygon.loop_indices:
            p = mesh.vertices[mesh.loops[index].vertex_index].co
            uv.data[index].uv = (along.dot(p) / 1.55 + offset[0] / 255,
                                 across.dot(p) / .32 + offset[1] / 255)
        polygon.use_smooth = part.name.startswith("Baluster_") and abs(normal.z) < .92
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def _collection(label):
    collection = bpy.data.collections.new(label)
    bpy.context.scene.collection.children.link(collection)
    return collection


def _export(name, parts, materials, output):
    staging = _collection("Runtime Export")
    obj = _mesh(name, parts, staging, materials)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(output / f"{name}.glb"), export_format="GLB", export_yup=True,
                              use_selection=True, export_apply=True, export_animations=False)
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.data.collections.remove(staging)


def _editable(label, parts, materials, origin=(0, 0, 0)):
    collection = _collection(label)
    for part in parts:
        obj = _mesh(part.name, (part,), collection, materials)
        obj.location = origin
    return collection


def _light(name, position, brightness, size, aim):
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.shape, light.size = brightness, "DISK", size
    obj = bpy.data.objects.new(name, light)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()


def _preview(path):
    scene = bpy.context.scene
    aim = (1.40, 0.03, 1.12)
    camera = bpy.data.objects.new("Timber Kit Review", bpy.data.cameras.new("Timber Kit Review"))
    scene.collection.objects.link(camera)
    camera.location = (-3.65, -5.85, 4.15)
    camera.rotation_euler = (Vector(aim) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 5.7
    scene.camera = camera
    _light("Soft Key", (-2.5, -3.0, 5.0), 590, 5.2, aim)
    _light("Veranda Fill", (3.2, 1.3, 3.4), 280, 4.0, aim)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.004))
    ground = bpy.context.object
    ground.name = "Preview Floor"
    material = bpy.data.materials.new("Preview Lime Plaster")
    material.diffuse_color = (.33, .31, .28, 1.0)
    ground.data.materials.append(material)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_x, scene.render.resolution_y = 1000, 750
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    bpy.context.preferences.filepaths.save_version = 0
    materials = _materials()
    spec = StairSpec()
    flight, landing = flight_parts(spec), landing_parts(spec.clear_width)
    right, left = sloped_railing_parts(spec, 1), sloped_railing_parts(spec, -1)
    level = level_railing_parts()
    runtime = HERE.parent / "runtime"
    runtime.mkdir(exist_ok=True)
    modules = {
        "stair-flight": flight, "stair-tread": (tread_part(),), "stair-stringer": (stringer_part(spec),),
        "stair-landing": landing, "stair-rail-right": right, "stair-rail-left": left, "veranda-rail": level,
    }
    for name, parts in modules.items():
        _export(name, parts, materials, runtime)
    _editable("01 Open timber flight", flight, materials)
    _editable("02 Right rake railing", right, materials)
    _editable("03 Left rake railing", left, materials)
    _editable("04 Landing", landing, materials, (spec.run, 0, spec.total_rise))
    _editable("05 Right veranda railing", level, materials, (spec.run, spec.rail_center, spec.total_rise))
    _editable("06 Left veranda railing", level, materials, (spec.run, -spec.rail_center, spec.total_rise))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "mumbai-timber-stairs.blend"), compress=True)
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        _preview(args.preview)


if __name__ == "__main__":
    main()
