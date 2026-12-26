# Mumbai Metal Terrace Covers and Grilles

Place the eight static GLBs individually to build a shallow sheet-metal terrace cover or fit a flat grille to a window. The editable Blender master retains the parts as separate objects. The geometry source accepts the site dimensions and can produce exact lengths without stretching the sheet ribs or grille spacing.

| Runtime GLB | Placement datum |
| --- | --- |
| `corrugated-roof-panel.glb` | Rear-left corner of the sheet underside |
| `post-with-plates.glb` | Centre of the bearing plate on the floor |
| `bearing-beam.glb` | Left end of the lower centreline |
| `purlin.glb` | Left end of the lower centreline |
| `sloped-rafter.glb` | Rear end of the upper centreline |
| `wall-flashing.glb` | Left end on the rear sheet datum |
| `front-drip-edge.glb` | Left end on the front sheet datum |
| `flat-window-grille.glb` | Lower-left corner on the grille centre plane |

Geometry is in metres. +X runs along the frontage and Blender +Y points toward the street. In the GLBs, +Y is up and −Z points toward the street. The default roofing panel spans 1.20 m, runs 2.40 m toward the street and falls 0.20 m. The default grille has a 1.45 × 1.60 m frame with jamb tabs beyond the nominal width. All finishes are self-contained rough metal materials with UVs for site-specific paint. The consuming game handles collision and fit to its building walls and slab.

From the asset library root, rebuild the editable master and GLBs with Blender, then package the new content version.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --python-exit-code 1 --python packs/mumbai-metal-terrace-v001/source/build_metal_terrace.py
python tools/package_pack.py mumbai-metal-terrace-v001
```

The [geometry source](source/metal_terrace_geometry.py), [editable master](source/mumbai-metal-terrace.blend) and [runtime manifest](asset.json) share the same dimensions and pivots.
