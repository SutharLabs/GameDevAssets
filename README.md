# GameDevAssets

A catalog of reusable game assets from SutharLabs. Packs include portable files, a manifest, and the applicable licenses and source notices.

Follow the [development update workflow](docs/DEVELOPMENT_UPDATES.md) when adding, revising, or adopting an asset. Use the [patch guide](docs/PATCH_GUIDE.md) to apply or prepare a branch patch ZIP.

| Pack | Version | Contents | Asset license |
| --- | --- | --- | --- |
| [Urban Street Props](packs/urban-street-cc0/README.md) | 0.1.0 | Roller shutter door, framed water tank, rooftop condenser pair | CC0 1.0 |
| [Mumbai Timber Stairs and Veranda Railings](packs/mumbai-timber-stairs-v001/README.md) | 0.1.0 | Open timber flight, tread, stringer, landing and three railing modules | SutharLabs internal |
| [Mumbai Metal Terrace Covers and Grilles](packs/mumbai-metal-terrace-v001/README.md) | 0.1.0 | Corrugated sheet, plated post, beam, purlin, rafter, flashing, drip edge and flat grille | SutharLabs internal |

## Use a pack

1. Choose a version from [catalog.json](catalog.json). Use its artifact size and SHA-256 to verify the ZIP.
2. Open the ZIP and keep `asset.json`, `LICENSE` and `NOTICE.md` with the models in `runtime/`.
3. Import the GLBs with the engine's glTF 2.0 importer. The manifest supplies exact bounds, pivot, axes, texture channels and provenance.
4. Pin the pack ID, version, artifact SHA-256 and library commit in the game project. Stage the required files into the game's resource paths before its import or build step.

Build and verify a local copy with Python 3.10 or later.

```powershell
python tools/package_pack.py urban-street-cc0
python tools/package_pack.py urban-street-cc0 --verify dist/urban-street-cc0-v0.1.0.zip
```

The builder writes the ZIP and its SHA-256 sidecar under `dist/`. Pack sources and license records live in `packs/`. The release archive can be attached to a tag when that version is published. [Pack conventions](docs/pack-format.md) · [Original snapshot](docs/legacy-snapshot.md)
