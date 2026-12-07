# Development updates

Use this guide when creating, updating, or adopting a reusable asset pack. Start with the editable source, the rights record for every component, and the version currently pinned by each consuming game. For a source branch handoff, follow the [patch guide](PATCH_GUIDE.md).

## Decide where the asset belongs

| Asset | Where to keep it |
| --- | --- |
| Original standalone model with approved sharing terms, or third-party model whose license permits redistribution of the intended files | Consider it for GameDevAssets. Record the rights for its meshes, textures, fonts, audio, and other dependencies. |
| Scene assemblies, named characters and locations, branding, gameplay placement, or engine-specific integration for one game | Keep it with the owning game. |
| License-bound Fab or other vendor package | Keep the vendor download and licensed project files in the owning game's approved private storage. Have entitled users retrieve the pinned version through the authorized vendor channel. Promote only a file whose applicable terms permit the standalone distribution you intend. |

Keep screenshots, account credentials, tokens, purchase receipts, and original vendor archives or installers out of the shared repo and its patch ZIPs. Use an owned private location for any acquisition evidence you need to retain. Preserve the distinction between permission to edit the source, permission to ship it as part of a game, and permission to share a standalone model.

## Acquire and inspect a source asset

1. Get the exact model or material version from its original publisher or approved source. For Fab or another account-based source, use the authorized download for that entitlement and record the product ID and version in the owning game's private record.
2. Record the original item page, creator, publisher, source version or variant, SHA-256 of the received file when available, license terms, required credits, and any edits. Check the terms for each included mesh, texture, font, and audio file before copying anything into the library. Keep candidates with unresolved rights in the owning project's private working area.
3. In an isolated import, check units, axes, pivot, bounds, geometry, UVs, textures, material channels, and any needed rigging, animation, collision, or levels of detail. Confirm that the export contains its expected files and dependencies. Keep the editable master and reproducible export steps where their rights allow.

## Prepare and verify a pack

1. Use a stable pack ID and a new exact version whenever packaged bytes change. Preserve previous versions and their checksums so games can roll back.
2. Place approved runtime files in `packs/<id>/runtime/` and update `asset.json`, `LICENSE`, `NOTICE.md`, and `README.md` under the pack. The current builder packages the manifest's directly listed GLBs in `runtime/` and those four documents. Record each runtime file's byte count and SHA-256 after final export. See the [pack format](pack-format.md) for the available geometry, texture, and provenance fields.
3. Run the builder from the library root with Python 3.10 or later. It writes the ZIP and its SHA-256 sidecar under `dist/` and prints the filename, byte count, and hash. Update the pack's [catalog entry](../catalog.json) with the corresponding version, manifest path, asset count, dependencies, and artifact receipt. Then run verification against the exact ZIP filename.

The tracked Urban Street Props pack shows the command syntax. Substitute the ID and version you are preparing.

```powershell
python tools/package_pack.py urban-street-cc0
python tools/package_pack.py urban-street-cc0 --verify dist/urban-street-cc0-v0.1.0.zip
```

4. Review the candidate branch diff and staged file list. Stage the intended asset, manifest, notices, license, and catalog paths explicitly. Confirm that the approved package is reproducible from the committed sources and the checkout is clean. Record the full library commit with `git rev-parse HEAD` after committing the reviewed release contents.

```powershell
git status --short
git diff --check
git diff --cached --name-status
git diff --cached --check
```

5. Keep the verified ZIP and checksum for that version. When the version is published, attach the pack ZIP and checksum to the release tied to its verified library commit. An internal handoff can use an approved artifact location with the same commit and SHA-256.

## Download and verify a pack

1. Open the catalog from the exact library commit approved for the update. Note the pack ID, version, archive filename, byte count, SHA-256, and dependencies. Keep the existing game pin until the candidate has passed import and gameplay validation.
2. Fetch the named archive from the release or approved artifact location for that commit. If the archive is unavailable there, build it locally from a clean checkout of that exact commit. Keep the original archive filename for the verifier.
3. From the matching library checkout, run verification against the downloaded or locally built file. The verifier checks the filename, archive size and SHA-256 against the catalog, then checks the ZIP members against the pack source. Keep `asset.json`, `LICENSE`, and `NOTICE.md` with its provenance record.

```powershell
python tools/package_pack.py urban-street-cc0 --verify 'C:/path/to/urban-street-cc0-v0.1.0.zip'
```

## Adopt or roll back in a game

1. Record the pack ID, exact version, full library commit, archive source, byte count, SHA-256, and dependencies in the consuming game's asset lock. Map every selected ZIP member to its game resource path and record its expected file SHA-256. Check the member bytes against `asset.json` before staging.
2. Stage the verified files under the existing resource paths in the game's checkout. Run a clean import and exercise the affected gameplay entry point on the intended build target. Check scale, pivot, materials, and the asset's relevant collision, rigging, animation, or performance behavior.
3. Record the verification result beside the game's lock update and promote it through that game's normal branch and build workflow. If the update fails, restore the previous lock and staging map, verify and reimport the previous pack, and repeat the same gameplay check.

Record every change with the rights evidence, exact pack version and checksum, consuming game locks, validation result, and rollback version. Share repeatable methods with GameDevWorkflow. Keep placement decisions and game-specific fixes with the owning game.
