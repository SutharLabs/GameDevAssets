"""Build or verify a versioned portable pack with standard-library Python."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, BadZipFile, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "packs"
DOCUMENTS = ("asset.json", "LICENSE", "NOTICE.md", "README.md")
PACK_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
GLB_PATH = re.compile(r"runtime/[a-z0-9_-]+\.glb")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_pack(pack_id: str) -> tuple[str, dict[str, bytes]]:
    if not PACK_ID.fullmatch(pack_id):
        raise ValueError("Invalid pack ID")
    directory = PACKS / pack_id
    if directory.is_symlink():
        raise ValueError("Pack directory must be in the library")
    manifest = json.loads((directory / "asset.json").read_bytes())
    version = manifest["version"]
    if manifest["id"] != pack_id or not VERSION.fullmatch(version):
        raise ValueError("Manifest pack ID or version is invalid")

    asset_paths = [asset["path"] for asset in manifest["assets"]]
    if len(asset_paths) != len(set(asset_paths)):
        raise ValueError("Duplicate runtime path")
    if any(not GLB_PATH.fullmatch(path) for path in asset_paths):
        raise ValueError("Runtime paths must name GLBs directly under runtime/")

    files = {}
    for name in (*DOCUMENTS, *asset_paths):
        source = directory / name
        if source.is_symlink() or not source.resolve().is_relative_to(directory.resolve()):
            raise ValueError(f"Unsafe pack file {name}")
        files[name] = source.read_bytes()

    for asset in manifest["assets"]:
        name = asset["path"]
        data = files[name]
        if data[:4] != b"glTF" or len(data) != asset["bytes"] or sha256(data) != asset["sha256"]:
            raise ValueError(f"Runtime file differs from manifest: {name}")
    return f"{pack_id}-v{version}.zip", files


def check_members(package: Path, files: dict[str, bytes]) -> None:
    with ZipFile(package) as archive:
        members = archive.infolist()
        if [member.filename for member in members] != sorted(files):
            raise ValueError("Unexpected, duplicate or reordered archive members")
        for member in members:
            expected = files[member.filename]
            if member.file_size != len(expected) or sha256(archive.read(member)) != sha256(expected):
                raise ValueError(f"Archive payload differs: {member.filename}")


def artifact(package: Path) -> dict:
    digest = hashlib.sha256()
    size = 0
    with package.open("rb") as source:
        while block := source.read(1024 * 1024):
            digest.update(block)
            size += len(block)
    return {"filename": package.name, "bytes": size, "sha256": digest.hexdigest()}


def build(output: Path, filename: str, files: dict[str, bytes]) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temporary:
        package = Path(temporary) / filename
        with ZipFile(package, "w") as archive:
            for name, data in sorted(files.items()):
                member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, data, compress_type=ZIP_STORED)
        check_members(package, files)

        receipt = artifact(package)
        destination = output / filename
        if destination.exists() and artifact(destination) != receipt:
            raise ValueError("A different archive already exists for this version")
        package.replace(destination)

        checksum = Path(temporary) / f"{filename}.sha256"
        checksum.write_bytes(f"{receipt['sha256']}  {filename}\n".encode("ascii"))
        checksum.replace(output / checksum.name)
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack_id")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--verify", type=Path, help="Verify an archive against the catalog and source")
    args = parser.parse_args()

    try:
        filename, files = load_pack(args.pack_id)
        if args.verify:
            catalog = json.loads((ROOT / "catalog.json").read_bytes())
            expected = next(pack["artifact"] for pack in catalog["packs"] if pack["id"] == args.pack_id)
            receipt = artifact(args.verify)
            if args.verify.name != filename or receipt != expected:
                raise ValueError("Archive checksum, size or filename differs from catalog")
            check_members(args.verify, files)
        else:
            receipt = build(args.output, filename, files)
    except (OSError, ValueError, KeyError, StopIteration, BadZipFile) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
