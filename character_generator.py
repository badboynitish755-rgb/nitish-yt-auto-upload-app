import os
import math
from PIL import Image, ImageDraw, ImageFilter

WIDTH = 512
HEIGHT = 768

ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(ROOT, "assets", "characters")
os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTLINE = (48, 31, 29, 255)
POSES = ["normal", "explain", "point", "handsup"]
EXPRESSIONS = ["neutral", "happy", "sad", "angry"]


def make_character(name, expression="neutral", talking=False,
                   pose="normal", draw_arms=True):

    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    is_mummy = name == "mummy"

    if is_mummy:
        skin = (244, 190, 151, 255)
        skin_shadow = (211, 139, 108, 255)
        hair = (43, 27, 25, 255)
        clothes = (190, 42, 91, 255)
        clothes_light = (255, 205, 105, 255)
        clothes_dark = (125, 28, 65, 255)
    else:
        skin = (244, 194, 157, 255)
        skin_shadow = (211, 145, 111, 255)
        hair = (38, 27, 24, 255)
        clothes = (35, 126, 207, 255)
        clothes_light = (255, 220, 91, 255)
        clothes_dark = (20, 75, 145, 255)

    def ellipse(box, fill, outline=OUTLINE, width=5):
        d.ellipse(box, fill=fill, outline=outline, width=width)

    def line(points, fill=OUTLINE, width=7):
        d.line(points, fill=fill, width=width, joint="curve")

    def polygon(points, fill, outline=OUTLINE, width=5):
        d.polygon(points, fill=fill)
        if outline:
            d.line(points + [points[0]], fill=outline,
                   width=width, joint="curve")

    def rounded(box, radius, fill, outline=None, width=1):
        d.rounded_rectangle(
            box, radius=radius, fill=fill,
            outline=outline, width=width
        )

    # Soft ground shadow
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((110, 690, 405, 745), fill=(0, 0, 0, 55))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img)

    # Legs
    if is_mummy:
        polygon(
            [(190, 555), (315, 555), (320, 690),
             (270, 690), (250, 620), (220, 690), (170, 690)],
            (66, 45, 78, 255)
        )
    else:
        polygon(
            [(190, 550), (320, 550), (305, 690),
             (250, 690), (245, 620), (215, 690), (160, 690)],
            (42, 58, 105, 255)
        )

    # Shoes
    rounded((135, 674, 258, 733), 25, (58, 38, 35, 255),
            OUTLINE, 4)
    rounded((250, 674, 375, 733), 25, (58, 38, 35, 255),
            OUTLINE, 4)
    line([(155, 710), (238, 710)], (125, 90, 75, 255), 5)
    line([(270, 710), (355, 710)], (125, 90, 75, 255), 5)

    # Neck
    rounded((218, 285, 294, 375), 20, skin, OUTLINE, 5)
    line([(225, 345), (285, 345)], skin_shadow, 5)

    # Torso
    if is_mummy:
        polygon(
            [(160, 340), (350, 340), (385, 610), (125, 610)],
            clothes
        )

        # Saree-style decorative panel
        polygon(
            [(160, 365), (195, 350), (365, 585),
             (345, 605), (310, 605)],
            clothes_light, None
        )
        line([(170, 380), (345, 575)], (255, 235, 175, 255), 5)
        line([(145, 590), (375, 590)], clothes_light, 10)

        # Blouse neckline and border
        d.arc((205, 330, 305, 420), 0, 180,
              fill=clothes_light, width=9)
        ellipse((245, 405, 265, 425), clothes_light, None, 0)

        # Saree border
        line([(130, 565), (375, 565)], clothes_dark, 7)

        # Small decorative dots
        for x, y in [(180, 440), (220, 480), (270, 520),
                     (320, 555), (190, 555)]:
            ellipse((x, y, x + 7, y + 7),
                    clothes_light, None, 0)

    else:
        polygon(
            [(165, 345), (345, 345), (370, 605), (140, 605)],
            clothes
        )

        # Shirt shading
        polygon(
            [(165, 350), (205, 350), (185, 590), (140, 605)],
            clothes_dark, None
        )
        polygon(
            [(345, 350), (310, 350), (340, 590), (370, 605)],
            (55, 153, 225, 255), None
        )

        # Collar
        polygon(
            [(210, 335), (255, 380), (230, 410), (195, 355)],
            (235, 242, 250, 255)
        )
        polygon(
            [(300, 335), (255, 380), (280, 410), (315, 355)],
            (235, 242, 250, 255)
        )

        # Shirt buttons
        for y in [430, 475, 520]:
            ellipse((250, y, 260, y + 10),
                    (255, 235, 180, 255), None, 0)

        # Pocket
        rounded((285, 420, 335, 475), 5,
                (25, 100, 175, 255), (15, 65, 120, 255), 3)

    # Static arms for legacy images
    if draw_arms:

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

        # Arms with outline and skin
        line(left_points, OUTLINE, 39)
        line(right_points, OUTLINE, 39)
        line(left_points, skin, 29)
        line(right_points, skin, 29)

        ellipse(left_hand, OUTLINE, OUTLINE, 3)
        ellipse(right_hand, OUTLINE, OUTLINE, 3)
        ellipse(
            (left_hand[0] + 4, left_hand[1] + 4,
             left_hand[2] - 4, left_hand[3] - 4),
            skin, None, 0
        )
        ellipse(
            (right_hand[0] + 4, right_hand[1] + 4,
             right_hand[2] - 4, right_hand[3] - 4),
            skin, None, 0
        )

        if pose == "point":
            line([(440, 280), (455, 245)], OUTLINE, 21)
            line([(440, 280), (455, 245)], skin, 13)

        elif pose in ["handsup", "explain"]:
            line([(105, 250), (100, 220)], skin, 10)
            line([(410, 250), (415, 220)], skin, 10)

    # Head and ears
    ellipse((112, 55, 400, 365), hair)
    ellipse((105, 190, 165, 270), skin)
    ellipse((350, 190, 410, 270), skin)
    ellipse((140, 75, 372, 345), OUTLINE)
    ellipse((145, 80, 367, 340), skin, None, 0)

    # Ear details
    d.arc((118, 205, 155, 255), 270, 90,
          fill=skin_shadow, width=5)
    d.arc((360, 205, 397, 255), 90, 270,
          fill=skin_shadow, width=5)

    # Hair styles
    if is_mummy:
        d.pieslice((112, 45, 400, 270), 180, 360, fill=hair)

        ellipse((125, 55, 190, 170), hair, None, 0)
        ellipse((320, 55, 385, 170), hair, None, 0)
        ellipse((335, 30, 430, 125), hair)
        ellipse((355, 48, 405, 95),
                (70, 40, 35, 255), None, 0)

        # Hair shine
        d.arc((150, 65, 290, 170), 190, 280,
              fill=(105, 70, 60, 255), width=7)

        # Hair bun decoration
        ellipse((365, 52, 395, 82),
                (190, 35, 75, 255), None, 0)

    else:
        d.pieslice((125, 40, 390, 230), 180, 360, fill=hair)
        polygon(
            [(145, 150), (155, 85), (210, 45),
             (260, 80), (310, 45), (365, 105), (360, 165)],
            hair, None
        )

        # Hair highlights
        line([(180, 95), (215, 65), (245, 80)],
             (100, 75, 65, 255), 6)

    # Forehead / cheek shading
    ellipse((160, 235, 190, 260), (255, 160, 145, 65), None, 0)
    ellipse((320, 235, 350, 260), (255, 160, 145, 65), None, 0)

    # Eyebrows
    brow_y = 170

    if expression == "angry":
        line([(185, brow_y + 5), (225, brow_y - 10)],
             OUTLINE, 10)
        line([(285, brow_y - 10), (325, brow_y + 5)],
             OUTLINE, 10)

    elif expression == "sad":
        line([(185, brow_y - 5), (225, brow_y + 5)],
             OUTLINE, 8)
        line([(285, brow_y + 5), (325, brow_y - 5)],
             OUTLINE, 8)

    elif expression == "happy":
        d.arc((180, 150, 235, 185), 190, 345,
              fill=OUTLINE, width=8)
        d.arc((275, 150, 330, 185), 190, 345,
              fill=OUTLINE, width=8)

    else:
        line([(185, brow_y), (225, brow_y - 5)],
             OUTLINE, 7)
        line([(285, brow_y - 5), (325, brow_y)],
             OUTLINE, 7)

    # Eyes
    eye_y = 180

    if expression == "sad":
        ellipse((184, eye_y, 235, 235),
                (255, 255, 255, 255))
        ellipse((275, eye_y, 326, 235),
                (255, 255, 255, 255))

        ellipse((201, 195, 222, 225),
                (40, 35, 30, 255), None, 0)
        ellipse((292, 195, 313, 225),
                (40, 35, 30, 255), None, 0)

        # Tears
        ellipse((210, 225, 222, 247),
                (75, 165, 235, 255), None, 0)

    else:
        ellipse((184, eye_y, 235, 235),
                (255, 255, 255, 255))
        ellipse((275, eye_y, 326, 235),
                (255, 255, 255, 255))

        pupil_offset = 0
        if expression == "angry":
            pupil_offset = 4

        ellipse(
            (201 + pupil_offset, 190, 222 + pupil_offset, 230),
            (40, 35, 30, 255), None, 0
        )
        ellipse(
            (292 + pupil_offset, 190, 313 + pupil_offset, 230),
            (40, 35, 30, 255), None, 0
        )

    # Eye highlights
    ellipse((207, 193, 217, 203),
            (255, 255, 255, 255), None, 0)
    ellipse((298, 193, 308, 203),
            (255, 255, 255, 255), None, 0)

    # Nose
    line(
        [(255, 225), (245, 250), (260, 255)],
        skin_shadow, 5
    )

    # Mouth
    if talking:
        ellipse((230, 270, 285, 315),
                OUTLINE, OUTLINE, 3)
        ellipse((238, 277, 278, 308),
                (90, 20, 30, 255), None, 0)
        ellipse((243, 298, 272, 310),
                (245, 100, 120, 255), None, 0)

    elif expression == "happy":
        d.arc(
            (215, 255, 300, 320), 10, 170,
            fill=(120, 35, 40, 255), width=10
        )
        line([(225, 290), (290, 290)],
             (255, 255, 255, 255), 3)

    elif expression == "sad":
        d.arc(
            (220, 290, 295, 345), 190, 350,
            fill=(120, 35, 40, 255), width=9
        )

    elif expression == "angry":
        line([(225, 300), (285, 300)],
             (120, 35, 40, 255), 9)

    else:
        line([(235, 295), (275, 295)],
             (120, 35, 40, 255), 8)

    # Mummy bindi
    if is_mummy:
        ellipse((250, 140, 270, 160),
                (205, 20, 55, 255), None, 0)
        ellipse((255, 143, 265, 151),
                (255, 180, 180, 255), None, 0)

        # Small earrings
        ellipse((120, 255, 140, 278),
                (255, 205, 75, 255), None, 0)
        ellipse((375, 255, 395, 278),
                (255, 205, 75, 255), None, 0)

    # Final subtle outline cleanup
    return img


def save_image(image, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    image.save(path, "PNG")
    print("Created:", filename)


def save_character(name, expression, talking=False, pose="normal"):
    suffix = "_talk" if talking else ""

    # Existing full character images
    legacy = make_character(
        name, expression, talking, pose, draw_arms=True
    )

    filename = name + "_" + expression
    if pose != "normal":
        filename += "_" + pose
    filename += suffix + ".png"

    save_image(legacy, filename)

    # Rig base images: renderer animates arms separately
    rig = make_character(
        name, expression, talking,
        pose="normal", draw_arms=False
    )

    rig_filename = (
        name + "_" + expression + suffix + "_rig.png"
    )
    save_image(rig, rig_filename)


def main():
    total = 0

    for character in ["mummy", "beta"]:
        for expression in EXPRESSIONS:
            for pose in POSES:
                save_character(character, expression, False, pose)
                save_character(character, expression, True, pose)
                total += 2

    print("\n================================")
    print("CARTOON CHARACTER ASSETS CREATED")
    print("Legacy pose images:", total)
    print("Rig base images: 16")
    print("Characters: mummy, beta")
    print("Expressions:", EXPRESSIONS)
    print("Output:", OUTPUT_DIR)
    print("================================")


if __name__ == "__main__":
    main()
