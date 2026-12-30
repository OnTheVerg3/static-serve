#!/usr/bin/env python3
"""Rebuild catalog.json and per-project manifest digests deterministically."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSET_SUFFIXES = {".zip", ".mcpack", ".jar", ".png", ".jpg", ".jpeg", ".webp", ".json", ".toml", ".txt"}
EXCLUDED_TOP = {".git", ".github", "scripts", "__pycache__"}
EXCLUDED_FILES = {"catalog.json", "manifest.json", "README.md", ".gitignore", ".nojekyll"}


def hash_file(path: Path) -> dict[str, Any]:
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            sha1.update(chunk)
            sha256.update(chunk)
    return {
        "size_bytes": path.stat().st_size,
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest(),
    }


def main() -> int:
    assets: list[dict[str, Any]] = []
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT)
        if any(part in EXCLUDED_TOP for part in rel.parts):
            continue
        if rel.name in EXCLUDED_FILES:
            continue
        if path.suffix.lower() not in ASSET_SUFFIXES:
            continue
        rel_posix = rel.as_posix()
        info = hash_file(path)
        assets.append({"path": rel_posix, **info})

    catalog = {
        "schema_version": 1,
        "repository": "OnTheVerg3/static-serve",
        "asset_count": len(assets),
        "assets": assets,
    }
    (REPO_ROOT / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")

    # Update minecraft/newron4/manifest.json if NewRON4 packs exist
    nr4_dir = REPO_ROOT / "minecraft" / "newron4"
    java_pack = nr4_dir / "packs" / "newron4-java-1.21.11.zip"
    bedrock_pack = nr4_dir / "packs" / "newron4-bedrock.mcpack"
    if java_pack.is_file() or bedrock_pack.is_file():
        nr4_manifest: dict[str, Any] = {
            "schema_version": 1,
            "server": "newron4",
            "minecraft_java_version": "1.21.11",
            "resource_pack_format": [75, 0],
            "packs": {},
        }
        if java_pack.is_file():
            nr4_manifest["packs"]["java"] = {
                "path": "minecraft/newron4/packs/newron4-java-1.21.11.zip",
                **hash_file(java_pack),
            }
        if bedrock_pack.is_file():
            nr4_manifest["packs"]["bedrock"] = {
                "path": "minecraft/newron4/packs/newron4-bedrock.mcpack",
                "format_version": 2,
                **hash_file(bedrock_pack),
            }
        mods_dir = nr4_dir / "mods"
        if mods_dir.is_dir():
            mod_jars = sorted(p for p in mods_dir.glob("*.jar") if p.is_file())
            if mod_jars:
                nr4_manifest["mods"] = [
                    {
                        "name": jar.name,
                        "loader": "fabric",
                        "minecraft_version": "1.21.11",
                        "path": jar.relative_to(REPO_ROOT).as_posix(),
                        **hash_file(jar),
                    }
                    for jar in mod_jars
                ]
        (nr4_dir / "manifest.json").write_text(json.dumps(nr4_manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"ok": True, "asset_count": len(assets), "assets": assets}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
