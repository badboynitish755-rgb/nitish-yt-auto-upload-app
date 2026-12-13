import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))

REFERENCE_DIR = os.path.join(ROOT, "assets", "reference")
OUTPUT_DIR = os.path.join(ROOT, "assets", "characters")

CHARACTERS = {
    "pihu": "pihu.jpeg",
    "chiku": "chiku.jpeg"
}

WIDTH = 512
HEIGHT = 768

os.makedirs(OUTPUT_DIR, exist_ok=True)


def remove_white_background(img):
    img = img.convert("RGBA")

    # Remove only white background connected to image edges.
    # Character details remain unchanged.
    transparent = (255, 255, 255, 0)

    ImageDraw.floodfill(
        img,
        (0, 0),
        transparent,
        thresh=35
    )

    return img


def prepare_character(name, filename):

    source_path = os.path.join(REFERENCE_DIR, filename)

    if not os.path.isfile(source_path):
        raise FileNotFoundError(
            "Reference image not found: " + source_path
        )

    print("Loading:", filename)

    img = Image.open(source_path).convert("RGBA")

    # Preserve original character appearance.
    img = remove_white_background(img)

    # Resize without changing character proportions.
    img.thumbnail(
        (WIDTH, HEIGHT),
        Image.Resampling.LANCZOS
    )

    canvas = Image.new(
        "RGBA",
        (WIDTH, HEIGHT),
        (0, 0, 0, 0)
    )

    x = (WIDTH - img.width) // 2
    y = HEIGHT - img.height

    canvas.alpha_composite(img, (x, y))

    output_path = os.path.join(
        OUTPUT_DIR,
        name + ".png"
    )

    canvas.save(output_path, "PNG")

    print("Created:", output_path)


def main():

    print("NITISH CARTOON CHARACTER SYSTEM")
    print("--------------------------------")

    for name, filename in CHARACTERS.items():
        prepare_character(name, filename)

    print("--------------------------------")
    print("CHARACTER ASSETS CREATED")
    print("Pihu: Original reference preserved")
    print("Chiku: Original reference preserved")
    print("Expressions: Original appearance")
    print("Output:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
