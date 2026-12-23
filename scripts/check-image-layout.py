"""Check a built GPT against the disk profile and the split update payloads."""
import argparse
import json
from pathlib import Path
from uuid import UUID

USR = "8484680c-9521-48c6-9c11-b0720656f69e"
HASH = "77ff5f63-e7b6-4633-acf4-1565b864c0e6"
SIG = "e7bb33fb-06cf-4e81-8273-e543b413e2e2"
ESP = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
ROOT = "4f68bce3-e8cd-4db1-96e7-fbcaf984b709"


def check_layout(table, stem, version, suffix="raw.zst"):
    """Run `check_layout`."""
    if table["label"] != "gpt":
        raise ValueError("Expected a GPT disk")
    sector = table["sectorsize"]
    parts = table["partitions"]
    by_type = {}
    for part in parts:
        by_type.setdefault(part["type"].lower(), []).append(part)
    for kind, guid, label, size in (
        ("usr", USR, "usr", 4 * 1024**3),
        ("usr-verity", HASH, "hash", 40 * 1024**2),
        ("usr-verity-sig", SIG, "sig", 16 * 1024),
    ):
        slots = by_type[guid]
        if sorted(p["name"] for p in slots) != ["_empty", f"{label}_{version}"]:
            raise ValueError(f"Expected one populated and one empty {kind} partition")
        if any(p["size"] * sector != size for p in slots):
            raise ValueError(f"Unexpected {kind} slot size")
        active = next(p for p in slots if p["name"] != "_empty")
        uuid = UUID(active["uuid"]).hex
        payload = stem.parent / f"{stem.name}.{kind}.{uuid}.{suffix}"
        if not payload.is_file() or not payload.stat().st_size:
            raise ValueError(f"Missing update payload {payload.name}")
    if len(by_type[ESP]) != 1 or by_type[ESP][0]["size"] * sector != 1024**3:
        raise ValueError("Expected a 1 GiB EFI system partition")
    if len(by_type[ROOT]) != 1:
        raise ValueError("Expected one writable root partition")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("layout", type=Path)
    args = parser.parse_args()
    config = json.loads(args.manifest.read_text())["config"]
    table = json.loads(args.layout.read_text())["partitiontable"]
    check_layout(table, args.manifest.with_suffix(""), config["version"])
