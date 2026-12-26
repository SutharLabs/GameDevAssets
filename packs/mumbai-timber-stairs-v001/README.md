# Mumbai Timber Stairs and Veranda Railings

An original modular timber kit for older Mumbai houses and exterior walkways. The kit follows the Chapel Road references for exposed side stringers, independent tread boards, upright rake balusters and decorated level rails. Site layouts and doorway clearances belong to the consuming game.

| Portable GLB | Placement anchor |
| --- | --- |
| `stair-flight.glb` | Approach grade at the centre of the first tread's leading edge |
| `stair-tread.glb` | Centre of the leading edge at the board's top surface |
| `stair-stringer.glb` | Lower flight datum on the stringer's centre plane |
| `stair-landing.glb` | Centre of the near edge at the deck's top surface |
| `stair-rail-left.glb`, `stair-rail-right.glb` | The same anchor as the flight, with the side offsets built in |
| `veranda-rail.glb` | First end of the level rail on its centre plane at deck height |

Each runtime module has one static mesh with material sections batched by finish. The [editable Blender scene](source/mumbai-timber-stairs.blend) retains independent tread boards, stringers, joists, newels, spindle parts, and veranda decoration. The source scene includes one assembled flight, a landing and rails for review. The [geometry module](source/timber_stairs_geometry.py) regenerates individual components for custom dimensions without Blender.

## Set the anchors and collision

Geometry uses metres. In Blender, ascent is local +X, width is centred about Y=0, and Z is up. In GLB, ascent remains +X, +Y is up, and Blender +Y maps to glTF −Z. The default flight has eight 170 mm rises and 270 mm goings, a 2.16 m run, 1.36 m accumulated rise, and 1.10 m clear width between guards. It reaches an upper landing set at Blender `(2.16, 0, 1.36)` or glTF `(2.16, 1.36, 0)`. The first supported tread begins at X=0 with its top at 0.17 m. The standard landing has a 1.20 m usable depth.

Use `walking_surfaces(spec)` for separate tread blocks. For continuous capsule travel, `ramp_walk_surface(spec)` gives a collision quad from `(0, ±0.55, 0)` to `(2.16, ±0.55, 1.36)` in Blender coordinates. Use a top-aligned solid box for the landing and narrow guard prisms at both inside edges to keep the capsule within the flight. The 1.10 m opening has 0.48 m of nominal lateral clearance beyond a 0.62 m capsule diameter. Verify headroom, approach and doorway clearances, traversal, and nav paths after placement in the game.

The finish slots use generated weathered wood base color in sRGB and packed linear roughness. All images are embedded. Leave the model at 1 metre per metre when setting collision. The 170 mm default riser is suitable for validation against the game's 220 mm Godot floor snap, with actual up and down traversal tested in the consuming scene.

## Rebuild the master and runtime files

From the GameDevAssets root, use Blender's background Python mode and then regenerate the manifest after reviewing the export. Build a new pack version whenever released runtime bytes change.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --python-exit-code 1 --python packs/mumbai-timber-stairs-v001/source/build_timber_stairs.py
python packs/mumbai-timber-stairs-v001/source/inspect_runtime.py
python tools/package_pack.py mumbai-timber-stairs-v001
```

The GameDevAssets archive ships the portable GLBs and pack records. The library source checkout also contains the editable Blender master and generators. Use the kit within the SutharLabs internal asset license.
