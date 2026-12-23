"""Select a complete disk image for an mkosi profile from the build manifests."""
import argparse
import json
from pathlib import Path


def select_disk(directory, image_id):
    """Run `select_disk`."""
    disks = []
    for manifest in directory.glob("*.manifest"):
        config = json.loads(manifest.read_text())["config"]
        if config["name"] != image_id or config["output_format"] != "disk":
            continue
        disk = manifest.with_suffix(".raw.zst")
        if disk.is_file():
            disks.append(disk)
    if not disks:
        raise ValueError(f"No full disk and matching manifest for {image_id} in {directory}")
    return max(disks, key=lambda disk: (disk.stat().st_mtime_ns, disk.name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("image_id")
    args = parser.parse_args()
    try:
        print(select_disk(args.output, args.image_id))
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"{error}\n")
