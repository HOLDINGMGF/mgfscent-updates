#!/usr/bin/env python3
"""Validate one existing GitHub draft, attach manifest, then publish as Latest.

Requires GitHub CLI already authenticated. Credentials stay with gh, never in
this script or the firmware. This command publishes remotely when invoked.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
from prepare_release import build_manifest, validate_repository, version_code


def gh(*arguments: str) -> str:
    result = subprocess.run(["gh", *arguments], capture_output=True, text=True, check=False)
    if result.returncode:
        raise ValueError("Échec GitHub CLI : " + result.stderr.strip())
    return result.stdout


def publish(repository: str, tag: str) -> dict:
    validate_repository(repository)
    if not tag.startswith("v"):
        raise ValueError("Tag attendu : v2.3.0, par exemple.")
    version_code(tag[1:])
    repo = json.loads(gh("repo", "view", repository, "--json", "nameWithOwner,isPrivate"))
    if repo["isPrivate"] or repo["nameWithOwner"].lower() != repository.lower():
        raise ValueError("Le dépôt doit être public et correspondre exactement au dépôt demandé.")
    release = json.loads(gh("release", "view", tag, "--repo", repository,
                            "--json", "isDraft,tagName,assets"))
    if not release["isDraft"]:
        raise ValueError("La publication attend un BROUILLON. Une version publiée ne sera pas remplacée.")
    assets = [x for x in release["assets"] if x["name"].endswith("_upgrade_app.bin")]
    if len(assets) != 1:
        raise ValueError("Joindre exactement un fichier *_upgrade_app.bin au brouillon GitHub.")
    asset_name = assets[0]["name"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*_upgrade_app\.bin", asset_name):
        raise ValueError("Nom de fichier de publication invalide.")
    with tempfile.TemporaryDirectory(prefix="mgf-release-") as temp:
        root = Path(temp)
        gh("release", "download", tag, "--repo", repository,
           "--pattern", asset_name, "--dir", str(root))
        binaries = list(root.glob("*_upgrade_app.bin"))
        if len(binaries) != 1:
            raise ValueError("Téléchargement de l'application incomplet ou ambigu.")
        manifest = build_manifest(binaries[0], repository, tag, tag[1:])
        path = root / "manifest.json"
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        # Clobber is limited to the manifest of this explicitly validated draft.
        gh("release", "upload", tag, str(path), "--repo", repository, "--clobber")
        gh("release", "edit", tag, "--repo", repository,
           "--draft=false", "--prerelease=false", "--latest=true")
    return {"repository": repository, "tag": tag, "manifest": manifest,
            "release_url": f"https://github.com/{repository}/releases/tag/{tag}"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--tag", required=True)
    args = parser.parse_args()
    try:
        result = publish(args.repository, args.tag)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Publication interrompue : {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
