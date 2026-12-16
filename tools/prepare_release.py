#!/usr/bin/env python3
"""Validate an MGF C5 application and build its OTA manifest. Python 3, stdlib only.

This program does not upload anything. A manifest is a checksum and metadata,
not a digital signature. GitHub TLS and repository ownership provide the
transport/source trust used by V2.3.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import operator
from pathlib import Path
import re
import struct

PRODUCT = "MGF-SCENT-C5-R3"
CHIP = "esp32c5"
MAX_APP_BYTES = 0x330000
MARKER = re.compile(rb"MGF-SCENT-C5-R3\|OTA1\|([0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,2})\|([0-9]{1,6})\|END")


def version_code(version: str) -> int:
    if not re.fullmatch(r"(?:0|[1-9][0-9]?)\.(?:0|[1-9][0-9]?)\.(?:0|[1-9][0-9]?)", version):
        raise ValueError("Version attendue : MAJEURE.MINEURE.CORRECTIF (0 à 99 par partie).")
    major, minor, patch = (int(x) for x in version.split("."))
    return major * 10000 + minor * 100 + patch


def validate_repository(repository: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9][A-Za-z0-9._-]{0,99}", repository):
        raise ValueError("Dépôt attendu sous la forme propriétaire/mgfscent-updates, sans URL.")
    if repository.split("/", 1)[1] != "mgfscent-updates":
        raise ValueError("Le dépôt de publication doit se nommer mgfscent-updates.")
    return repository


def inspect_image(data: bytes, expected_version: str | None = None) -> dict:
    if not 512 <= len(data) <= MAX_APP_BYTES:
        raise ValueError("Taille incompatible avec une application C5 (maximum 0x330000 octets).")
    if data[0] != 0xE9 or not 1 <= data[1] <= 16:
        raise ValueError("Ce fichier n'est pas une image d'application ESP valide. Ne pas utiliser merged.bin.")
    if struct.unpack_from("<H", data, 12)[0] != 23:
        raise ValueError("La puce cible n'est pas ESP32-C5.")
    if struct.unpack_from("<I", data, 32)[0] != 0xABCD5432:
        raise ValueError("Descripteur d'application absent : bootloader ou autre image refusé.")
    offset, checksum = 24, 0xEF
    ranges = []
    for _ in range(data[1]):
        if offset + 8 > len(data):
            raise ValueError("En-tête de segment tronqué.")
        address, size = struct.unpack_from("<II", data, offset)
        offset += 8
        if size > MAX_APP_BYTES or offset + size > len(data):
            raise ValueError("Segment tronqué ou de taille invalide.")
        ranges.append((offset, offset + size))
        checksum = functools.reduce(operator.xor, data[offset:offset + size], checksum)
        offset += size
    checksum_offset = offset // 16 * 16 + 15
    if checksum_offset >= len(data) or data[checksum_offset] != checksum:
        raise ValueError("Checksum interne ESP incorrect.")
    if data[23] != 1:
        raise ValueError("L'image doit contenir son empreinte SHA-256 interne ESP.")
    image_end = checksum_offset + 1
    if len(data) != image_end + 32:
        raise ValueError("Taille exacte de l'image incorrecte (données manquantes ou ajoutées).")
    if hashlib.sha256(data[:image_end]).digest() != data[image_end:]:
        raise ValueError("Empreinte SHA-256 interne incorrecte : fichier altéré.")
    found = set()
    for start, end in ranges:
        found.update((m[0].decode("ascii"), int(m[1])) for m in MARKER.findall(data[start:end]))
    if len(found) != 1:
        raise ValueError("Marqueur MGF SCENT V2.3+ absent, ambigu ou invalide.")
    version, code = found.pop()
    if version_code(version) != code or code < 20300:
        raise ValueError("Version du marqueur MGF incohérente ou antérieure à V2.3.")
    if expected_version is not None and version != expected_version:
        raise ValueError(f"Le fichier contient {version}, mais la publication demande {expected_version}.")
    return {"product": PRODUCT, "chip": CHIP, "version": version,
            "version_code": code, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def build_manifest(binary: Path, repository: str, tag: str, expected_version: str | None = None) -> dict:
    repository = validate_repository(repository)
    info = inspect_image(binary.read_bytes(), expected_version)
    if tag != "v" + info["version"]:
        raise ValueError("Le tag doit être v suivi de la version contenue dans le fichier, par exemple v2.3.0.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*_upgrade_app\.bin", binary.name):
        raise ValueError("Nom de fichier simple attendu, se terminant par _upgrade_app.bin.")
    return {"schema": 1, **info,
            "url": f"https://github.com/{repository}/releases/download/{tag}/{binary.name}"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--version")
    parser.add_argument("--output", type=Path, default=Path("manifest.json"))
    args = parser.parse_args()
    try:
        manifest = build_manifest(args.binary, args.repository, args.tag, args.version)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Publication refusée : {exc}\n")
    print(json.dumps({"manifest": str(args.output), **manifest}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
