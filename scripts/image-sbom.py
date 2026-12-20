"""Write a CycloneDX inventory of OS packages recorded by mkosi."""
import argparse
import json
from pathlib import Path


def image_bom(manifest):
    """Run `image_bom`."""
    if manifest.get("manifest_version") != 1 or not manifest.get("packages"):
        raise ValueError("Expected mkosi manifest version 1 with installed packages")
    config = manifest["config"]
    components = []
    for package in manifest["packages"]:
        components.append({
            "type": "library",
            "name": package["name"],
            "version": package["version"],
            "properties": [
                {"name": "beonux:package:architecture", "value": package["architecture"]},
                {"name": "beonux:package:type", "value": package["type"]},
            ],
        })
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "version": 1,
        "metadata": {"component": {
            "type": "operating-system",
            "name": config["name"],
            "version": config["version"],
        }},
        "components": components,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = image_bom(json.loads(args.manifest.read_text()))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
