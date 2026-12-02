# Classic BEST double-decker

The classic red BEST coach has a silver roof, pale green window bands, two furnished passenger decks, a right-hand driver’s cab, and an open rear boarding platform. The rear stair runs forward to the upper deck and turns into the aisle at the landing. Its tread run and clearances are sized for the player’s walking capsule. The `310 BANDRA` board refers to the historical route between Kurla and Bandra Terminus. [Route 310 ride and photographs](https://www.rediff.com/news/slide-show/slide-show-1-photos-mumbai-from-the-upper-deck-of-a-best-bus/20130829.htm) · [BEST Museum rear-platform photograph](https://commons.wikimedia.org/wiki/File:Bus_titled_%27Sangrahika%27_-_BEST_Museum,_Mumbai.jpg)

- `BestDoubleDecker.glb` contains the complete parked coach with embedded materials and textures.
- `BestDoubleDeckerBody.glb` contains the shell, stair and interior. Four wheel assemblies and two windshield wipers are available as separate meshes.
- `BestDoubleDecker-pivots.json` gives attachment positions in Unreal centimeters and the parked wipers’ sweep limits. Place the body at actor origin. The wheels roll about local Y, the front wheels steer about local Z, and the wipers pivot about local X.

The rear window trim has solid cabin-facing surfaces on both decks. Cabin liners meet the window edges, and fitted metal returns close the corners below the rounded rear roof.

The Unreal assets live in `/Game/ModelLibrary/BestDoubleDecker`. Use `unreal/Tools/import_model_library.py` to regenerate the meshes and finishes. The `ARanwarDoubleDecker` actor supplies the stair and cabin collision, driving controls and moving parts in Unreal. The vehicle is parked on Hill Road at St Peter’s. Walk in through the rear curb-side platform and press `E` or controller `B` at the driver’s position. Press `V` or D-pad Down to toggle the wipers from the seat.
