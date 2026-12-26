#!/usr/bin/env python3
"""Build the Beonux Sans fonts for other writing systems and emoji from pinned Noto designs.

    build-script-fonts.py fetch SOURCES           download each design and check its digest
    build-script-fonts.py build SOURCES OUTPUT    adapt every design to Beonux Sans

script-fonts.tsv lists family, address and SHA-256. Characters that Beonux Sans draws are
left out, so Latin, Greek, Cyrillic and figures always come from Beonux Sans itself.
"""
import csv
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote, urlsplit

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import AxisTriple, instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
SANS = ROOT / "mkosi.extra/usr/share/fonts/beonux-sans/beonux-sans.ttf"
TABLE = Path(__file__).with_name("script-fonts.tsv")
# Noto is drawn to an x-height of 536 in 1000. Beonux Sans has 1118 in 2048.
SIZE = (1118 / 2048) / .536
# Shapers need these beside the letters they join, space or stand in for.
SHARED = {0x20, 0xA0, 0x2010, 0x2011, 0x25CC, *range(0x2000, 0x2010), 0x202F, 0x205F, 0x2060}
# East Asian text sets these to the full width of a character.
FULL_WIDTH = {0xB7, 0x2013, 0x2014, 0x2015, 0x2018, 0x2019, 0x201C, 0x201D, 0x2025, 0x2026, 0x2027}
# Noto Sans also carries Devanagari, which has a font of its own.
DEVANAGARI = {*range(0x900, 0x980), *range(0x1CD0, 0x1D00), *range(0xA8E0, 0xA900), *range(0x11B00, 0x11B60)}
EAST_ASIAN = {"JP", "KR", "SC", "TC", "HK"}


def rows():
    """Read the family, address and digest of every design."""
    with TABLE.open(encoding="utf-8", newline="") as table:
        return [tuple(row) for row in csv.reader(table, delimiter="\t")]


def source_name(family):
    """Name the downloaded file after the family it becomes."""
    return family.replace(" ", "") + ".ttf"


def checkout(repository, commit, paths, folder):
    """Bring the listed files of one commit into a folder with a single request."""
    git = ["git", "-C", str(folder)]
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "--quiet", str(folder)], check=True)
    subprocess.run([*git, "config", "remote.origin.url", f"https://github.com/{repository}.git"], check=True)
    subprocess.run([*git, "config", "remote.origin.promisor", "true"], check=True)
    subprocess.run([*git, "fetch", "--quiet", "--depth=1", "--filter=blob:none", "origin", commit], check=True)
    # Git would fetch the files one at a time during checkout, so ask for all of them first.
    names = subprocess.run([*git, "rev-parse", *(f"{commit}:{path}" for path in paths)],
                           check=True, capture_output=True, text=True).stdout
    subprocess.run([*git, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "--quiet", "--no-tags",
                    "--no-write-fetch-head", "--filter=blob:none", "--stdin", "origin"], input=names, text=True, check=True)
    subprocess.run([*git, "--literal-pathspecs", "checkout", "--quiet", commit, "--", *paths], check=True)


def fetch(folder):
    """Collect every design and refuse any that differs from its digest."""
    folder.mkdir(parents=True, exist_ok=True)
    wanted = {}
    for family, address, digest in rows():
        owner, name, commit, path = unquote(urlsplit(address).path).strip("/").split("/", 3)
        wanted.setdefault((f"{owner}/{name}", commit), []).append((family, path, digest))
    for (repository, commit), designs in wanted.items():
        with tempfile.TemporaryDirectory() as tree:
            checkout(repository, commit, [path for _, path, _ in designs], Path(tree))
            for family, path, digest in designs:
                data = (Path(tree) / path).read_bytes()
                if sha256(data).hexdigest() != digest:
                    raise ValueError(f"{family}: unexpected content in {repository} at {path}")
                (folder / source_name(family)).write_bytes(data)


def keep_own_characters(font, family):
    """Drop what Beonux Sans already draws."""
    drawn = set(TTFont(SANS, lazy=True).getBestCmap()) - SHARED
    if family.split()[-1] in EAST_ASIAN:
        drawn -= FULL_WIDTH
    if family.endswith(" Extended"):
        drawn |= DEVANAGARI
    options = subset.Options(layout_features=["*"], name_IDs=["*"], name_languages=["*"], notdef_outline=True,
                             glyph_names=False, hinting=False, recalc_timestamp=False, drop_tables=["DSIG"])
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=set(font.getBestCmap()) - drawn)
    subsetter.subset(font)


def normal_width(font):
    """Keep the weight axis and settle a width axis at its normal width."""
    axes = {axis.axisTag: axis for axis in font["fvar"].axes} if "fvar" in font else {}
    if "wdth" not in axes:
        return font
    weight = AxisTriple(axes["wght"].minValue, 400, axes["wght"].maxValue)
    return instantiateVariableFont(font, {"wdth": 100, "wght": weight})


def match_size(font, family):
    """Enlarge the design to the size of Beonux Sans by shrinking its em, which moves no outline.

    East Asian characters keep their full square.
    """
    if family.split()[-1] not in EAST_ASIAN:
        font["head"].unitsPerEm = round(font["head"].unitsPerEm / SIZE)


def rename(font, family):
    """Give the font its Beonux name and keep the original authorship, licence and source name."""
    table = font["name"]
    original = table.getDebugName(16) or table.getDebugName(1)
    credit = table.getDebugName(0)
    postscript = family.replace(" ", "")
    table.names = [r for r in table.names if r.platformID == 3 and r.nameID not in (7, 16, 17, 21, 22)]
    for number, text in {0: f"{credit}. Beonux Sans modifications copyright 2026 The beonux Project Authors.",
                         1: family, 2: "Regular", 3: f"{postscript}-0.0.1", 4: family, 5: "Version 0.0.1",
                         6: f"{postscript}-Regular", 10: f"Adapted from {original} for Beonux Sans.",
                         25: postscript}.items():
        table.setName(text, number, 3, 1, 0x409)
    font["OS/2"].achVendID = "BNUX"


def adapt(job):
    """Turn one design into one Beonux Sans family member."""
    family, source, target = job
    font = TTFont(source, recalcTimestamp=False)
    if "CBDT" not in font:
        keep_own_characters(font, family)
        font = normal_width(font)
        match_size(font, family)
    rename(font, family)
    font.save(target)
    return target.stat().st_size


def build(sources, output):
    """Adapt every design, several at a time."""
    output.mkdir(parents=True, exist_ok=True)
    jobs = [(family, sources / source_name(family), output / source_name(family)) for family, _, _ in rows()]
    jobs.sort(key=lambda job: -job[1].stat().st_size)
    with ProcessPoolExecutor(6) as pool:
        total = sum(pool.map(adapt, jobs))
    print(f"{len(jobs)} fonts, {total / 1e6:.0f} MB")


def main(arguments):
    """Run one command."""
    match arguments:
        case ["fetch", sources]:
            fetch(Path(sources))
        case ["build", sources, output]:
            build(Path(sources), Path(output))
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
