"""Shared Beonux type proportions and an idempotent migration for the original Display cuts."""
from math import isqrt
from pathlib import Path

from fontTools.ttLib import TTFont


def golden_minor(whole):
    """Round whole / phi to the nearest integer using the positive root of x²+x−1."""
    return (isqrt(5 * whole * whole) - whole + 1) // 2


def script_metrics(font):
    """Set the recommended synthetic script em square while retaining optical baseline offsets."""
    metrics = font["OS/2"]
    em = font["head"].unitsPerEm
    side = golden_minor(em)
    for prefix in ("ySubscript", "ySuperscript"):
        setattr(metrics, prefix + "XSize", side)
        setattr(metrics, prefix + "YSize", side)
    if not metrics.ySuperscriptYOffset:
        metrics.ySuperscriptYOffset = em - side
    if not metrics.ySubscriptYOffset:
        metrics.ySubscriptYOffset = (em - side) // 2


if __name__ == "__main__":
    display = Path(__file__).resolve().parents[1] / "mkosi.extra/usr/share/fonts/beonux-display"
    for path in sorted(display.iterdir()):
        if path.suffix in {".otf", ".ttf"}:
            font = TTFont(path, recalcTimestamp=False)
            script_metrics(font)
            font.save(path)
