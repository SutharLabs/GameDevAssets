# Apply and prepare an asset library patch ZIP

A GameDevAssets branch patch restores source changes from a recorded Git base to a packaged snapshot. Its Git bundle carries the local commits, including a snapshot commit for working edits when present. The asset packs built from that source have their own versions and checksums. [Pack format](pack-format.md)

## Apply the patch

1. Keep the patch ZIP outside the receiving checkout. Compare its SHA-256 with the entry for that exact filename in the accompanying `SHA256SUMS.txt` before extracting the helper.
2. Read `PATCH-INSTRUCTIONS.md` or `PATCH_MANIFEST.json` inside the ZIP for the full base and snapshot commit IDs. Use a clean GameDevAssets checkout at that base. If you are restoring from a legacy Git LFS base, install Git LFS and set `$env:GIT_LFS_SKIP_SMUDGE = '1'` before checking out that base to avoid downloading historical binaries.
3. Run the commands below from the ZIP directory with Git, `tar`, and Python 3.10 or later. Replace both example paths. Check that `git status --short` is empty and that `git rev-parse HEAD` matches the full base commit before applying.

```powershell
$patchZip = 'GameDevAssets-BASE-patch.zip'
$targetRepo = 'C:/path/to/GameDevAssets'

Get-FileHash -LiteralPath $patchZip -Algorithm SHA256
git -C $targetRepo status --short
git -C $targetRepo rev-parse HEAD
```

Once the checksum and base checks match, extract the helper and run preflight before applying.

```powershell
tar -xf $patchZip apply_patch.py
if ($LASTEXITCODE -ne 0) { throw 'Could not extract the patch helper.' }
python apply_patch.py $patchZip --repo $targetRepo --check
if ($LASTEXITCODE -ne 0) { throw 'Patch preflight failed.' }
python apply_patch.py $patchZip --repo $targetRepo
```

The helper fast-forwards Git and applies tracked deletions. In `SOURCE-CHANGES.tsv`, `A` means added, `M` modified, and `D` deleted. A rename appears as a deletion and an addition. The optional working edits are recorded separately in `LOCAL-WORKTREE-EDITS.tsv`, where `?` identifies a previously untracked file. After applying, confirm that Git reports a clean checkout at the packaged snapshot.

## Verify the restored asset pack

From the restored GameDevAssets root, choose the pack ID and exact archive filename from [the catalog](../catalog.json). The Urban Street Props pack shows the command syntax.

```powershell
python tools/package_pack.py urban-street-cc0
python tools/package_pack.py urban-street-cc0 --verify dist/urban-street-cc0-v0.1.0.zip
```

Verification compares the rebuilt ZIP's filename, size, SHA-256, and members with the catalog and source files. Record the snapshot commit with the result. To stage the verified pack in a game, follow the [development update guide](DEVELOPMENT_UPDATES.md).

## Prepare the next patch

1. Record the intended receiving base, local branch, and local HEAD. Review both the committed diff from the base and the working tree, including untracked files. Capture approved working edits in a snapshot commit in a disposable checkout.
2. Bundle that snapshot against the exact base. Include the source change list, working edit list, manifest, application helper, and instructions. Keep any required Git LFS payloads in the ZIP only when the receiving checkout needs them and their license permits it. Build distributable pack ZIPs through the [pack release workflow](DEVELOPMENT_UPDATES.md#prepare-and-verify-a-pack).
3. Apply the ZIP to a fresh checkout at the recorded base. Verify the snapshot, its tracked deletions, and each changed pack. Record the ZIP SHA-256 beside the archive.
