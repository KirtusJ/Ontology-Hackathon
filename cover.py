"""Repository masthead. Render the midpoint directly, without decoding video."""
from pathlib import Path
from geometry import GATES, MID
from labels import TypeLayer, CYAN, WHITE, GREY, RULE
from render import Screen


def draw(target):
    surface = Screen(2304, 84, 4).image(MID)
    b = TypeLayer((2560, 768))
    b.canvas(768, 0)
    b.img.paste((0, 0, 0, 255), (0, 0, b.w, b.h))
    b.img.paste(surface, (700, -264))
    b.mark(111, 103, 31, 1.)
    b.text(169, 104, "MATHEMATICAL FICTION", "Mono", 20, CYAN, tracking=3.2)
    b.text(72, 248, "LIMEN", "Title", 176, WHITE, tracking=29)
    b.text(85, 365, "A universe in eight events", "Light", 45, WHITE)
    b.line([(87, 464), (731, 464)], RULE, weight=1.25)
    for gate in GATES:
        x = 87 + 644 * gate / 12
        b.disc(x, 464, 4.8, CYAN, 1)
        b.text(x, 495, str(gate), "Mono", 18, GREY, anchor="mm")
    target.parent.mkdir(exist_ok=True, parents=True)
    b.img.convert("RGB").save(target, quality=96, subsampling=0, optimize=True)


if __name__ == "__main__":
    draw(Path(__file__).resolve().parent / "release" / "cover.jpg")
