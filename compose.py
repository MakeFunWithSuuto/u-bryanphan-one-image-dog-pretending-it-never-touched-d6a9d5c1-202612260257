"""Build entry_image.jpg from source_art.jpg: a tighter crop and a whistled tune.

source_art.jpg was made with an image model. This script is a build tool; the
grader only runs main.py, which copies the built file.
"""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = 1024
# Square cut from the source art. Tighter than the original so the face and the
# torn cushion read larger. It keeps headroom for the fluff hat, a strip of
# floor under the sofa, and drops the stray plant leaf on the left edge.
CROP = (96, 64, 976, 944)
# Each note: (head centre x, head centre y, head radius) in SOURCE pixels, so the
# tune stays beside the nose whatever the crop is.
NOTES = [(660, 222, 11), (710, 180, 14), (750, 214, 9)]
# A warm sepia close to the artwork's own linework, not flat black.
INK = (86, 55, 36, 255)
SCALE = 4  # supersampling factor for smooth ink edges


def to_output(x: float, y: float) -> tuple[float, float]:
    """Map a source-art point to the cropped and resized output."""
    zoom = SIZE / (CROP[2] - CROP[0])
    return (x - CROP[0]) * zoom, (y - CROP[1]) * zoom


def draw_note(layer: Image.Image, cx: int, cy: int, r: int) -> None:
    """One hand-inked eighth note: tilted head, stem and a curled flag."""
    s = SCALE
    head = Image.new("RGBA", (r * 4 * s, r * 4 * s))
    ImageDraw.Draw(head).ellipse(
        (r * 0.7 * s, r * 1.1 * s, r * 3.3 * s, r * 2.9 * s), fill=INK
    )
    head = head.rotate(24, resample=Image.BICUBIC)
    layer.alpha_composite(head, ((cx - 2 * r) * s, (cy - 2 * r) * s))

    pen = ImageDraw.Draw(layer)
    stem_x = cx + r * 1.08
    top_y = cy - r * 3.6
    width = max(2, r // 4)
    pen.line(
        [(stem_x * s, (cy - r * 0.2) * s), (stem_x * s, top_y * s)],
        fill=INK,
        width=width * s,
    )
    flag = bezier(
        (stem_x, top_y),
        (stem_x + r * 0.3, top_y + r * 1.2),
        (stem_x + r * 2.0, top_y + r * 1.2),
        (stem_x + r * 1.3, top_y + r * 2.6),
    )
    for i, (x, y) in enumerate(flag):
        # The stroke thins toward the tip, like a brush lifting off the paper.
        w = width * (1.0 - 0.7 * i / len(flag))
        pen.ellipse(((x - w) * s, (y - w) * s, (x + w) * s, (y + w) * s), fill=INK)


def bezier(p0, p1, p2, p3, steps: int = 60):
    """Points along a cubic Bezier curve."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append(
            tuple(
                u**3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t**3 * p3[k]
                for k in (0, 1)
            )
        )
    return pts


def main() -> None:
    art = Image.open(HERE / "source_art.jpg").convert("RGB")
    art = art.crop(CROP).resize((SIZE, SIZE), Image.LANCZOS)

    ink = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))
    zoom = SIZE / (CROP[2] - CROP[0])
    for x, y, r in NOTES:
        cx, cy = to_output(x, y)
        draw_note(ink, round(cx), round(cy), round(r * zoom))
    art = art.convert("RGBA")
    art.alpha_composite(ink.resize((SIZE, SIZE), Image.LANCZOS))

    art.convert("RGB").save(HERE / "entry_image.jpg", quality=90, optimize=True)
    print((HERE / "entry_image.jpg").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
