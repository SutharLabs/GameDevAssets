# Mumbai cargo rickshaw

The green, driver-only cargo rickshaw follows the Bajaj Maxima C proportions. The split cab windows, broad curved windshield and black twin-headlamp surround are visible in the manufacturer’s green vehicle photograph. The February 2026 Hill Road reference informed the yellow drop-side stripes, open steel rack, cab-top air deflector and tied cardboard load. The exact trim of the photographed vehicle is uncertain. The geometry, colors and fictional registration are original. [Bajaj Maxima C](https://www.bajajauto.com/three-wheelers/maxima/maxima-c) · [Bajaj cargo dimensions](https://www.bajajauto.com/en-np/three-wheelers/maxima-cargo) · [Bajaj Auto 2021–22 report, Maxima C photograph](https://investors.bajajauto.com/ar22/wp-content/uploads/2022/07/BAL_AR_2022_for-Web_IndiDesign.pdf)

The manufacturer lists a length of 3.230 m, a width of 1.493 m, a cab height of 1.818 m and a wheelbase of 2.125 m. The loaded game model measures about 3.25 m long, 1.55 m wide and 2.87 m high with the rack and ties.

The cab uses a tall rectangular rear door sash and a partly open, raked forward opening with a lowered sill. A single molded vinyl seat faces the centered speedometer and handlebar. The dashboard has an ignition barrel, reverse pull knob, switches, and cable detail. The left twist grip and clutch lever, right twist throttle, and right foot brake follow the factory layout. The exact trim and upholstery are visual estimates. [Bajaj Maxima C owner’s manual](https://cdn.globalbajaj.com/-/media/Demo/Documents/RE-Maxima/MaximaCargoPetrol-OM.pdf?rev=c03c402311bc454d9e8e2334e4d9f280#page=7) · [Bajaj Maxima Cargo control specifications](https://www.bajajauto.com/en-kh/-/media/globalbajajauto/common-media/brochure/3wheelers/maxima-cargo-petrol.pdf)

| File | Use |
| --- | --- |
| `CargoRickshaw.blend` | Editable modeling source with named components |
| `CargoRickshaw.glb` | Complete prop with a closed tailgate and a tied cargo load |
| `CargoRickshawBody.glb` | Body, seat, tray, rack, load and fixed fixtures |
| `CargoRickshawFork.glb` | Green fender, fork and handlebar on the steering pivot |
| `CargoRickshawWheelFL.glb` | Single center front wheel |
| `CargoRickshawRearWheel.glb` | Both rear wheels on the common axle |
| `CargoRickshawWiperFront.glb` | Offset windshield arm at its spindle |
| `CargoRickshawTailgate.glb` | Drop gate on its lateral hinge, including moving straps and latches |
| `CargoRickshawLoad.glb` | Removable stacked cartons, rope and cloth ties |
| `CargoRickshaw-meshes.json` | Part hashes, triangle counts, axis conventions and pivot/driver anchors |

The assembled GLB uses +X forward, +Y up and +Z right, with the origin on the floor plane between the axles. The rear rack has a top header and unobstructed loading opening above the drop gate. The gate rotates outward to horizontal about its local lateral axis, while the fixed bumper and lights stay below it. Rebuild by running `tools/modeling/mumbai_cargo_rickshaw.py` in Blender 5.3 using `-b --factory-startup --disable-autoexec --python-exit-code 1 --python`. Add `-- --render <directory>` to reimport the result and render the exterior, cab and open rear.

