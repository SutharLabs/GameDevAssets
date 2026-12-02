# Classic BEST single-decker

This snapshot contains the detailed cab and passenger interior, the rebuilt twin-window rear, and the top-mounted windshield wipers from the Ranwar Windows build verified on 29 November 2026. The model includes its materials and textures inside the GLBs.

- `BestBus.glb` is the complete parked coach with the curb entrance open and both wipers parked. Its SHA-256 is `b50a6aa39afacf1be1f2ebc91dbcbce43e1c6692de533f3e0d68dff647f3c93f`.
- `BestBusBody.glb` is the coach shell and interior with separate GLBs for four wheel assemblies, the two curb boarding-door leaves, and two wiper arms. `BestBusDoorRear.glb` is the aft leaf of the front boarding doorway.
- `BestBus-pivots.json` gives the part positions relative to the body origin in Unreal centimeters. Place the body at the actor origin and attach each part using its listed position. Zero rotation gives the closed doors and parked wipers. Apply the listed yaw to open each door leaf and roll about local X to sweep each wiper. The wheels roll about local Y, and the front wheels steer about local Z.

In Unreal, find the saved meshes and finishes under `/Game/ModelLibrary/BestBusClassic`. Run `unreal/Tools/import_model_library.py` in the editor to regenerate the library from these source files. Driving, boarding collision, and animated doors and wipers in Ranwar use the existing `ARanwarBus` and `ARanwarVehicle` C++ classes.
