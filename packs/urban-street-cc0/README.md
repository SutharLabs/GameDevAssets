# Urban Street Props

Three portable static GLBs for a shopfront or rooftop.

| Prop | Triangles | Width × height × depth |
| --- | ---: | --- |
| Roller shutter door | 552 | 1.08 × 2.40 × 0.30 m |
| Rooftop water tank | 368 | 1.66 × 2.81 × 1.72 m |
| Rooftop condenser pair | 316 | 2.80 × 1.20 × 1.80 m |

Import a file from `runtime/` using glTF 2.0. The model data is right-handed and uses metres and +Y up. Use the engine's normal glTF axis conversion. Each GLB embeds its textures and has a floor or threshold pivot. For collision, animation or gameplay placement, add the appropriate components in the consuming project.

The [asset manifest](asset.json) records exact dimensions, pivots, file and texture checksums, texture channels and sources. Keep base color in sRGB. Read normal and packed occlusion/roughness/metallic textures as data. The condenser declares the optional glTF specular extension.

The assets inherit their [CC0 1.0 terms](LICENSE). [Source and change notices](NOTICE.md) identify each publisher and original download.
