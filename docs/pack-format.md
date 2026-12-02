# Pack format

A pack lives at `packs/<id>/`. Its stable ID and semantic version identify a specific set of contents. Increase the version whenever packaged bytes change.

- `asset.json` declares schema version, pack ID, version, license identifier, dependencies and coordinate system. Each runtime asset gives its path, exact byte count, SHA-256, source and changes. For meshes, record bounds, origin, triangle and material counts and any extension dependencies. For embedded textures, record dimensions, hashes and channel conventions.
- `LICENSE` contains the license text for the described assets. `NOTICE.md` holds author, publisher, source URL, original version or hash, and documented changes.
- `runtime/` contains the portable delivery files. This release uses self-contained static glTF 2.0 GLBs with embedded textures. Future packs can carry separately declared source masters and optional previews where their licenses allow redistribution.
- `README.md` explains import, scale, material conventions and use. Engine-specific adapters can be offered as separate packs with their engine version and source-pack dependency.

The root catalog records the artifact filename, byte count and SHA-256. For repeatable builds, pin the catalog commit and record the pack ID and version, archive source, exact archive hash and per-file staging paths in the consuming project. Validate the archive and every selected payload before import. Keep the pins and staging rules with the game, so both engines can resolve their existing resource paths from verified local files.

For an update, change the source asset and its metadata together, build the new version, add its receipt to the catalog, and verify the new ZIP before release. A pack license covers its named files and sources. Record standalone redistribution rights as well as in-game use rights when admitting a new asset.
