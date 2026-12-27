"""Generate static font instances once for both ReportLab and Pillow."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "build" / "type"
FONTS = {
    "Text": ("sourcesans3", 410),
    "Medium": ("sourcesans3", 600),
    "Display": ("spacegrotesk", 600),
    "Light": ("spacegrotesk", 400),
    "Title": ("spacegrotesk", 700),
    "Math": ("stixtwotext", 450),
    "Symbols": ("stixtwomath", None),
    "Mono": ("ibmplexmono", None),
}


def faces():
    CACHE.mkdir(exist_ok=True, parents=True)
    paths = {}
    for name, (source, weight) in FONTS.items():
        path = ROOT / "fonts" / f"{source}.ttf"
        if weight is not None:
            target = CACHE / f"{name}-{weight}.ttf"
            if not target.exists() or target.stat().st_mtime < path.stat().st_mtime:
                font = TTFont(path, recalcTimestamp=False)
                instantiateVariableFont(font, {"wght": weight}, inplace=True)
                # Unique internal names prevent collisions in ReportLab's subset cache.
                for nid in (1, 4, 6):
                    font["name"].setName("Limen" + name, nid, 3, 1, 1033)
                    font["name"].setName("Limen" + name, nid, 1, 0, 0)
                font.save(target)
            path = target
        paths[name] = str(path)
    return paths


if __name__ == "__main__":
    for label, path in faces().items():
        glyphs = TTFont(path).getBestCmap()
        print(label, "missing:", "".join(ch for ch in "Σπθτχ∏∈∅≤≥→∞∇ℝ±²³·−∂√∫Δλ" if ord(ch) not in glyphs))
