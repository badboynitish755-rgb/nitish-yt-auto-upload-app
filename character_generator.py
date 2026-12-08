import os
from PIL import Image, ImageDraw

WIDTH = 512
HEIGHT = 768

ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(ROOT, "assets", "characters")
os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTLINE = (48, 31, 29, 255)

POSES = ["normal", "explain", "point", "handsup"]


def make_character(name, expression="neutral", talking=False, pose="normal"):
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if name == "mummy":
        skin = (238, 177, 135, 255)
        hair = (39, 25, 22, 255)
        clothes = (190, 48, 92, 255)
        clothes_light = (255, 194, 75, 255)
        is_mummy = True
    else:
        skin = (239, 181, 142, 255)
        hair = (35, 25, 22, 255)
        clothes = (35, 132, 210, 255)
        clothes_light = (255, 218, 75, 255)
        is_mummy = False

    def ellipse(box, fill, outline=OUTLINE, width=5):
        d.ellipse(box, fill=fill, outline=outline, width=width)

    def line(points, fill=OUTLINE, width=7):
        d.line(points, fill=fill, width=width, joint="curve")

    def polygon(points, fill, outline=OUTLINE):
        d.polygon(points, fill=fill)
        d.line(points + [points[0]], fill=outline, width=5, joint="curve")

    # Shadow
    ellipse((115, 690, 400, 738), (0, 0, 0, 45), None, 0)

    # Legs
    if is_mummy:
        polygon(
            [(190, 565), (315, 565), (320, 690),
             (270, 690), (250, 620), (220, 690), (170, 690)],
            (65, 45, 75, 255)
        )
    else:
        polygon(
            [(190, 555), (320, 555), (305, 690),
             (250, 690), (245, 620), (215, 690), (160, 690)],
            (45, 65, 115, 255)
        )

    # Shoes
    ellipse((145, 675, 255, 730), (52, 38, 35, 255))
    ellipse((255, 675, 365, 730), (52, 38, 35, 255))

    # Body
    if is_mummy:
        polygon(
            [(160, 340), (350, 340), (385, 610), (125, 610)],
            clothes
        )

        line(
            [(160, 390), (350, 570), (365, 605)],
            clothes_light,
            13
        )
        line([(145, 590), (375, 590)], clothes_light, 9)

        polygon(
            [(150, 350), (100, 405), (145, 455), (190, 410)],
            clothes
        )
        polygon(
            [(350, 350), (410, 405), (365, 455), (320, 410)],
            clothes
        )

        d.arc(
            (205, 340, 305, 430),
            0, 180,
            fill=clothes_light,
            width=8
        )
        ellipse((245, 405, 265, 425), clothes_light, None, 0)

    else:
        polygon(
            [(165, 345), (345, 345), (370, 605), (140, 605)],
            clothes
        )

        d.arc(
            (210, 320, 300, 390),
            0, 180,
            fill=(255, 255, 255, 255),
            width=9
        )

        polygon(
            [(225, 430), (285, 430), (255, 485)],
            clothes_light
        )

    # --------------------------------
    # ANIMATED HAND AND ARM POSES
    # --------------------------------

    if pose == "handsup":
        left_points = [(165, 375), (120, 320), (105, 255)]
        right_points = [(345, 375), (395, 320), (410, 255)]
        left_hand = (85, 225, 125, 270)
        right_hand = (390, 225, 430, 270)

    elif pose == "point":
        left_points = [(165, 375), (115, 445), (135, 535)]
        right_points = [(345, 375), (395, 330), (440, 285)]
        left_hand = (112, 515, 155, 565)
        right_hand = (420, 255, 465, 300)

    elif pose == "explain":
        left_points = [(165, 375), (105, 345), (85, 305)]
        right_points = [(345, 375), (405, 345), (425, 305)]
        left_hand = (65, 280, 105, 325)
        right_hand = (405, 280, 445, 325)

    else:
        left_points = [(165, 375), (105, 475), (135, 545)]
        right_points = [(345, 375), (405, 475), (375, 545)]
        left_hand = (112, 525, 155, 575)
        right_hand = (355, 525, 400, 575)

    # Arms
    line(left_points, skin, 27)
    line(right_points, skin, 27)

    # Hands
    ellipse(left_hand, skin)
    ellipse(right_hand, skin)

    # Fingers for raised and explaining poses
    if pose in ["handsup", "explain", "point"]:
        if pose == "point":
            # Pointing index finger
            line(
                [(440, 280), (455, 245)],
                skin,
                15
            )
        else:
            line(
                [(105, 250), (100, 220)],
                skin,
                10
            )
            line(
                [(410, 250), (415, 220)],
                skin,
                10
            )

    # Neck
    d.rectangle((218, 285, 294, 370), fill=skin)

    # Hair behind head
    ellipse((112, 55, 400, 365), hair)

    # Ears
    ellipse((105, 190, 165, 270), skin)
    ellipse((350, 190, 410, 270), skin)

    # Face
    ellipse((140, 75, 372, 345), skin)

    # Hairstyle
    if is_mummy:
        d.pieslice((112, 45, 400, 270), 180, 360, fill=hair)
        ellipse((125, 55, 190, 170), hair, None, 0)
        ellipse((320, 55, 385, 170), hair, None, 0)

        # Hair bun
        ellipse((335, 30, 430, 125), hair)
        ellipse((355, 48, 405, 95), (70, 40, 35, 255), None, 0)

    else:
        d.pieslice((125, 40, 390, 230), 180, 360, fill=hair)

        polygon(
            [(145, 150), (155, 85), (210, 45),
             (260, 80), (310, 45), (365, 105), (360, 165)],
            hair
        )

    # Eyebrows
    brow_y = 170

    if expression == "angry":
        line([(185, brow_y + 5), (225, brow_y - 10)], OUTLINE, 9)
        line([(285, brow_y - 10), (325, brow_y + 5)], OUTLINE, 9)
    else:
        line([(185, brow_y), (225, brow_y - 5)], OUTLINE, 7)
        line([(285, brow_y - 5), (325, brow_y)], OUTLINE, 7)

    # Eyes
    if expression == "sad":
        ellipse((184, 185, 235, 230), (255, 255, 255, 255))
        ellipse((275, 185, 326, 230), (255, 255, 255, 255))
        ellipse((201, 195, 222, 225), (40, 35, 30, 255), None, 0)
        ellipse((292, 195, 313, 225), (40, 35, 30, 255), None, 0)
        d.ellipse((210, 225, 222, 244), fill=(80, 170, 230, 255))

    else:
        ellipse((184, 180, 235, 235), (255, 255, 255, 255))
        ellipse((275, 180, 326, 235), (255, 255, 255, 255))
        ellipse((201, 190, 222, 230), (40, 35, 30, 255), None, 0)
        ellipse((292, 190, 313, 230), (40, 35, 30, 255), None, 0)

    # Nose
    line(
        [(255, 225), (245, 250), (260, 255)],
        (155, 91, 70, 255),
        5
    )

    # Mouth
    if talking:
        ellipse((230, 270, 285, 315), (90, 20, 30, 255))
        ellipse((243, 298, 272, 310), (245, 100, 120, 255), None, 0)

    elif expression == "happy":
        d.arc(
            (215, 255, 300, 320),
            10, 170,
            fill=(120, 35, 40, 255),
            width=10
        )

    elif expression == "sad":
        d.arc(
            (220, 290, 295, 345),
            190, 350,
            fill=(120, 35, 40, 255),
            width=9
        )

    elif expression == "angry":
        line([(225, 300), (285, 300)], (120, 35, 40, 255), 9)

    else:
        line([(235, 295), (275, 295)], (120, 35, 40, 255), 8)

    # Mummy bindi
    if is_mummy:
        ellipse((250, 140, 270, 160), (210, 25, 55, 255), None, 0)

    # Eye highlights
    ellipse((207, 192, 217, 202), (255, 255, 255, 255), None, 0)
    ellipse((298, 192, 308, 202), (255, 255, 255, 255), None, 0)

    return img


def save_character(name, expression, talking=False, pose="normal"):
    image = make_character(name, expression, talking, pose)

    filename = name + "_" + expression

    if pose != "normal":
        filename += "_" + pose

    if talking:
        filename += "_talk"

    filename += ".png"

    output_path = os.path.join(OUTPUT_DIR, filename)
    image.save(output_path, "PNG")

    print("Created:", filename)


def main():
    characters = ["mummy", "beta"]
    expressions = ["neutral", "happy", "sad", "angry"]

    total = 0

    for character in characters:
        for expression in expressions:
            for pose in POSES:
                save_character(character, expression, False, pose)
                save_character(character, expression, True, pose)
                total += 2

    print("\n================================")
    print("CARTOON CHARACTERS CREATED!")
    print("Total PNG images:", total)
    print("Characters:", characters)
    print("Expressions:", expressions)
    print("Poses:", POSES)
    print("Folder:", OUTPUT_DIR)
    print("================================")


if __name__ == "__main__":
    main()
