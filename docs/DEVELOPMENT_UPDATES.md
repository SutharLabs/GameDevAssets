# Development updates

Use this checklist in any session that creates, revises, or adopts an asset. Start with the current editable source, the asset's rights record, and the pack version pinned by any game using it. Use the [patch guide](PATCH_GUIDE.md) when restoring or preparing a branch patch ZIP.

## Decide where the asset belongs

- Keep scene assemblies, named characters and locations, branding, gameplay placement, and engine-specific integration with the game that owns them. Keep reference imagery and vendor source files within their permitted scope.
- Consider promoting an original model when another game could use it as a standalone asset, its dependencies can travel with it, and the owner has chosen terms for standalone redistribution. A third-party model can qualify when its actual license covers the proposed files and use.
- Record each candidate's creator, source version or URL, file checksums, license, required credits, and changes. Include any external meshes, textures, fonts, and audio. Track editable source rights, standalone redistribution rights, and permission to ship inside a game as separate facts. Leave unresolved candidates in the owning project's working area.

## Prepare and verify a pack

1. Preserve the editable master and the steps needed to reproduce the runtime export. Include the master in the pack when its redistribution terms allow it. Keep the runtime asset self-contained or declare its dependencies. Record units, axes, origin, bounds, texture conventions, and relevant geometry, rig, or collision details in [the pack manifest](pack-format.md).
2. Treat released versions as immutable. When packaged bytes change, assign a new exact version and update the asset and its manifest together. Retain the prior artifact, checksums, and source revision for rollback.
3. Run the build from the library root with Python 3.10 or later. Set the pack's [catalog](../catalog.json) entry to the new exact version, archive filename, byte count, and SHA-256, then verify the archive against it. The builder also writes a SHA-256 sidecar under `dist/`. Record the exact library commit containing the verified pack and catalog when recording the release.

The current Urban Street Props pack shows the command syntax. Use the ID and exact archive filename of the pack being updated.

```powershell
python tools/package_pack.py urban-street-cc0
python tools/package_pack.py urban-street-cc0 --verify dist/urban-street-cc0-v0.1.0.zip
```

## Adopt or roll back in a game

- Update the game's asset lock with the pack ID, exact version, library commit, artifact source, byte count and SHA-256, dependencies, and per-file staging destinations. Verify the archive and selected payloads before staging.
- Stage only the files the game uses at its existing resource paths before engine import or build. Exercise a clean import and the affected gameplay entry point on the intended target. Check scale, pivots, materials, and any relevant collision, rigging, or animation. Record which game build and tests used the new lock.
- If the update fails, restore the previous lock and staging map, verify the previous artifact, and reimport the affected assets. Repeat the same gameplay check to verify recovery.

## Record the session and share reusable lessons

Record the asset, intake decision, source and rights evidence, exact version and SHA-256 when a pack changed, affected game locks, and verification results. Capture any earlier version needed for rollback.

When a session establishes a repeatable method that applies across games, send the method to the sibling GameDevWorkflow project. Include the problem, tested tool or engine version, repeatable steps, and evidence of what worked. Keep asset rights and pack details here. Keep game-specific observations and fixes with the consuming game.
