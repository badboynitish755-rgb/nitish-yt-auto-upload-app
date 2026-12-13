import os
import json
import math
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont, features

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAR_DIR = os.path.join(ROOT, "assets", "characters")
WORK_DIR = os.path.join(ROOT, "work", "cartoon_frames")
OUTPUT_FILE = os.path.join(ROOT, "work", "cartoon_silent.mp4")
INPUT_FILE = os.path.join(ROOT, "cartoon_scenes.json")

WIDTH = 1080
HEIGHT = 1920
FPS = 12

CHARACTER_WIDTH = 420
CHARACTER_HEIGHT = 630

SOURCE_W = 512
SOURCE_H = 768

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


# ---------------- HINDI FONT ----------------

def find_hindi_font():
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf"
    ]

    for path in candidates:
        if os.path.isfile(path):
            return path

    try:
        result = subprocess.run(
            ["fc-match", "-f", "%{file}", "Noto Sans Devanagari"],
            capture_output=True,
            text=True,
            check=True
        )
        path = result.stdout.strip()
        if path and os.path.isfile(path):
            return path
    except Exception:
        pass

    raise RuntimeError("Hindi font missing.")


if not features.check_feature("raqm"):
    raise RuntimeError("Pillow RAQM support is missing.")

HINDI_FONT = find_hindi_font()

FONT_TITLE = ImageFont.truetype(
    HINDI_FONT, 58,
    layout_engine=ImageFont.Layout.RAQM
)

FONT_DIALOGUE = ImageFont.truetype(
    HINDI_FONT, 49,
    layout_engine=ImageFont.Layout.RAQM
)

print("Hindi font:", HINDI_FONT)
print("RAQM enabled")


# ---------------- DRAW HELPERS ----------------

def rounded_rectangle(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(
        box, radius=radius, fill=fill,
        outline=outline, width=width
    )


# ---------------- PROFESSIONAL BACKGROUNDS ----------------

def make_background(background_name):

    img = Image.new("RGB", (WIDTH, HEIGHT), (245, 225, 205))
    draw = ImageDraw.Draw(img)

    def gradient(top, bottom):
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            color = tuple(
                int(top[i] * (1 - ratio) + bottom[i] * ratio)
                for i in range(3)
            )
            draw.line((0, y, WIDTH, y), fill=color)

    def window(x, y, w, h):
        rounded_rectangle(
            draw, (x, y, x+w, y+h), 20,
            (115, 75, 50), (75, 45, 30), 8
        )

        rounded_rectangle(
            draw, (x+14, y+14, x+w-14, y+h-14), 10,
            (145, 205, 245)
        )

        draw.ellipse(
            (x+w-105, y+35, x+w-45, y+95),
            fill=(255, 225, 105)
        )

        draw.line(
            (x+w//2, y+15, x+w//2, y+h-15),
            fill=(245, 235, 215), width=12
        )

        draw.line(
            (x+15, y+h//2, x+w-15, y+h//2),
            fill=(245, 235, 215), width=12
        )

    def plant(x, y, scale=1):
        draw.rectangle(
            (
                int(x-10*scale), int(y),
                int(x+10*scale), int(y+125*scale)
            ),
            fill=(110, 75, 45)
        )

        leaves = [
            (-35, -15, 65),
            (35, -45, 75),
            (0, -90, 70),
            (-55, -80, 48),
            (55, -100, 48)
        ]

        for dx, dy, radius in leaves:
            draw.ellipse(
                (
                    int(x+(dx-radius)*scale),
                    int(y+(dy-radius)*scale),
                    int(x+(dx+radius)*scale),
                    int(y+(dy+radius)*scale)
                ),
                fill=(55, 145, 65),
                outline=(35, 105, 45),
                width=4
            )

        rounded_rectangle(
            draw,
            (
                int(x-48*scale), int(y+95*scale),
                int(x+48*scale), int(y+145*scale)
            ),
            12, (185, 100, 60), (105, 55, 35), 5
        )

    def indoor_base(wall, floor, trim):
        draw.rectangle((0, 0, WIDTH, 1450), fill=wall)
        draw.rectangle((0, 1400, WIDTH, HEIGHT), fill=floor)

        draw.rectangle(
            (0, 1390, WIDTH, 1440),
            fill=trim
        )

        for x in range(-100, WIDTH+200, 220):
            draw.line(
                (x, 1440, x-100, HEIGHT),
                fill=(150, 105, 75), width=4
            )

    def wall_picture(x, y, color):
        rounded_rectangle(
            draw, (x, y, x+190, y+230), 12,
            (110, 70, 45), (75, 45, 30), 7
        )

        rounded_rectangle(
            draw, (x+15, y+15, x+175, y+215), 5,
            color
        )

        draw.ellipse(
            (x+55, y+55, x+135, y+135),
            fill=(255, 220, 125)
        )

        draw.rectangle(
            (x+85, y+130, x+105, y+190),
            fill=(70, 135, 75)
        )

    name = background_name.lower().strip()

    # ---------------- KITCHEN ----------------

    if name == "kitchen":

        indoor_base(
            (255, 225, 185),
            (205, 165, 120),
            (120, 80, 55)
        )

        # Wall tiles
        for y in range(650, 1050, 100):
            for x in range(0, WIDTH, 120):
                rounded_rectangle(
                    draw, (x, y, x+112, y+90), 7,
                    (250, 240, 220),
                    (220, 195, 165), 3
                )

        window(65, 160, 340, 370)

        # Curtains
        draw.polygon(
            [(45, 130), (110, 130), (145, 590), (60, 610)],
            fill=(190, 75, 100)
        )

        draw.polygon(
            [(360, 130), (425, 130), (405, 610), (345, 590)],
            fill=(190, 75, 100)
        )

        # Upper cabinets
        for x in (40, 360, 680):
            rounded_rectangle(
                draw, (x, 680, x+280, 940), 18,
                (170, 100, 60),
                (95, 55, 35), 8
            )

            draw.line(
                (x+140, 700, x+140, 920),
                fill=(105, 65, 40), width=6
            )

            draw.ellipse(
                (x+118, 800, x+132, 814),
                fill=(245, 210, 125)
            )

            draw.ellipse(
                (x+148, 800, x+162, 814),
                fill=(245, 210, 125)
            )

        # Refrigerator
        rounded_rectangle(
            draw, (805, 210, 1035, 850), 25,
            (225, 235, 240),
            (105, 120, 130), 9
        )

        draw.line(
            (805, 540, 1035, 540),
            fill=(130, 145, 155), width=7
        )

        draw.line(
            (1000, 340, 1000, 470),
            fill=(90, 100, 110), width=10
        )

        # Kitchen counter
        rounded_rectangle(
            draw, (0, 1070, 1080, 1270), 12,
            (125, 75, 45),
            (75, 45, 30), 7
        )

        draw.rectangle(
            (0, 1050, 1080, 1100),
            fill=(240, 235, 220)
        )

        # Stove
        rounded_rectangle(
            draw, (555, 960, 980, 1080), 18,
            (65, 70, 78), (35, 35, 40), 7
        )

        for x in (625, 820):
            draw.ellipse(
                (x, 980, x+110, 1035),
                fill=(30, 30, 35),
                outline=(180, 180, 185),
                width=5
            )

        # Cooking pot
        rounded_rectangle(
            draw, (170, 850, 350, 1060), 22,
            (205, 65, 50), (100, 40, 30), 7
        )

        draw.ellipse(
            (195, 825, 325, 875),
            fill=(190, 190, 195),
            outline=(80, 80, 85),
            width=5
        )

        draw.arc(
            (140, 880, 190, 1010),
            270, 90, fill=(80, 50, 35), width=10
        )

        draw.arc(
            (330, 880, 380, 1010),
            90, 270, fill=(80, 50, 35), width=10
        )

        # Hanging utensils
        for x in (470, 530):
            draw.line(
                (x, 650, x, 760),
                fill=(80, 80, 85), width=8
            )
            draw.ellipse(
                (x-15, 740, x+15, 775),
                fill=(170, 175, 180)
            )

    # ---------------- BEDROOM ----------------

    elif name == "bedroom":

        indoor_base(
            (195, 185, 235),
            (155, 125, 110),
            (105, 75, 65)
        )

        rounded_rectangle(
            draw, (35, 130, 1045, 750), 35,
            (225, 215, 245),
            (155, 140, 190), 8
        )

        window(80, 210, 310, 350)

        wall_picture(535, 205, (255, 195, 135))
        wall_picture(790, 205, (155, 205, 240))

        # Bed
        rounded_rectangle(
            draw, (310, 1030, 1050, 1435), 45,
            (105, 75, 145),
            (65, 45, 95), 10
        )

        rounded_rectangle(
            draw, (345, 945, 1010, 1210), 35,
            (245, 225, 240),
            (180, 150, 190), 8
        )

        rounded_rectangle(
            draw, (380, 980, 665, 1130), 25,
            (255, 245, 225)
        )

        rounded_rectangle(
            draw, (690, 980, 960, 1130), 25,
            (220, 235, 255)
        )

        # Bedside table
        rounded_rectangle(
            draw, (55, 1090, 275, 1410), 18,
            (135, 85, 55),
            (80, 45, 30), 7
        )

        # Lamp
        draw.polygon(
            [(95, 1100), (245, 1100), (220, 970), (120, 970)],
            fill=(255, 215, 120)
        )

        draw.rectangle(
            (165, 1090, 180, 1190),
            fill=(100, 70, 45)
        )

        draw.ellipse(
            (140, 1175, 205, 1200),
            fill=(100, 70, 45)
        )

        # Rug
        rounded_rectangle(
            draw, (250, 1435, 850, 1590), 45,
            (180, 110, 155)
        )

    # ---------------- STREET ----------------

    elif name == "street":

        gradient(
            (100, 190, 250),
            (225, 240, 255)
        )

        # Sun
        draw.ellipse(
            (790, 120, 980, 310),
            fill=(255, 220, 100)
        )

        # Clouds
        for x, y in [(80, 220), (420, 340), (840, 440)]:
            for dx, dy, radius in [
                (0, 20, 55),
                (55, 0, 65),
                (110, 25, 55)
            ]:
                draw.ellipse(
                    (
                        x+dx-radius, y+dy-radius,
                        x+dx+radius, y+dy+radius
                    ),
                    fill=(255, 255, 255)
                )

        # Houses
        houses = [
            (0, (245, 175, 125), (155, 75, 65)),
            (360, (245, 215, 145), (165, 90, 65)),
            (720, (190, 220, 170), (95, 115, 75))
        ]

        for x, wall_color, roof_color in houses:

            rounded_rectangle(
                draw, (x, 700, x+340, 1330), 10,
                wall_color,
                (130, 90, 65), 7
            )

            draw.polygon(
                [
                    (x-35, 720),
                    (x+170, 510),
                    (x+375, 720)
                ],
                fill=roof_color
            )

            for wx in (x+45, x+210):
                window(wx, 800, 95, 130)

            rounded_rectangle(
                draw, (x+125, 1050, x+230, 1330), 12,
                (115, 75, 55),
                (65, 45, 35), 6
            )

        # Road
        draw.rectangle(
            (0, 1330, WIDTH, 1600),
            fill=(95, 100, 110)
        )

        draw.rectangle(
            (0, 1300, WIDTH, 1350),
            fill=(190, 190, 180)
        )

        for x in range(30, WIDTH, 260):
            draw.rectangle(
                (x, 1450, x+130, 1470),
                fill=(255, 235, 175)
            )

        draw.rectangle(
            (0, 1600, WIDTH, HEIGHT),
            fill=(105, 175, 95)
        )

        # Street lamp
        draw.rectangle(
            (60, 650, 80, 1300),
            fill=(65, 70, 75)
        )

        draw.line(
            (70, 660, 180, 660),
            fill=(65, 70, 75), width=12
        )

        draw.ellipse(
            (150, 625, 210, 690),
            fill=(255, 240, 165)
        )

    # ---------------- GARDEN ----------------

    elif name == "garden":

        gradient(
            (115, 205, 250),
            (215, 240, 255)
        )

        draw.ellipse(
            (790, 120, 980, 310),
            fill=(255, 220, 100)
        )

        # Clouds
        for x, y in [(100, 260), (430, 360)]:
            for dx, dy, radius in [
                (0, 20, 50),
                (55, 0, 60),
                (110, 20, 50)
            ]:
                draw.ellipse(
                    (
                        x+dx-radius, y+dy-radius,
                        x+dx+radius, y+dy+radius
                    ),
                    fill=(255, 255, 255)
                )

        # Hills
        draw.ellipse(
            (-200, 800, 600, 1500),
            fill=(135, 195, 115)
        )

        draw.ellipse(
            (350, 750, 1250, 1500),
            fill=(105, 175, 100)
        )

        draw.rectangle(
            (0, 1200, WIDTH, HEIGHT),
            fill=(80, 175, 80)
        )

        # Trees
        plant(120, 1100, 1.5)
        plant(920, 1080, 1.6)
        plant(540, 1180, 0.8)

        # Flowers
        for x, y in [
            (250, 1280),
            (430, 1360),
            (700, 1290),
            (800, 1400)
        ]:
            draw.ellipse(
                (x-18, y-18, x+18, y+18),
                fill=(255, 210, 80)
            )

            for dx, dy in [
                (0, -25), (25, 0), (0, 25), (-25, 0)
            ]:
                draw.ellipse(
                    (
                        x+dx-15, y+dy-15,
                        x+dx+15, y+dy+15
                    ),
                    fill=(255, 115, 150)
                )

            draw.line(
                (x, y+15, x, y+85),
                fill=(45, 115, 50), width=7
            )

        # Garden pathway
        draw.polygon(
            [(400, 1600), (680, 1600), (900, HEIGHT), (180, HEIGHT)],
            fill=(205, 175, 130)
        )

    # ---------------- HOME / LIVING ROOM ----------------

    else:

        indoor_base(
            (250, 220, 185),
            (190, 145, 105),
            (115, 75, 50)
        )

        # Accent wall
        draw.rectangle(
            (0, 0, WIDTH, 850),
            fill=(245, 205, 165)
        )

        window(80, 180, 330, 370)

        # Curtains
        draw.polygon(
            [(55, 145), (125, 145), (145, 590), (65, 610)],
            fill=(190, 80, 100)
        )

        draw.polygon(
            [(365, 145), (435, 145), (410, 610), (350, 590)],
            fill=(190, 80, 100)
        )

        # Wall clock
        draw.ellipse(
            (770, 170, 950, 350),
            fill=(250, 245, 225),
            outline=(100, 65, 45),
            width=10
        )

        draw.line(
            (860, 260, 860, 205),
            fill=(70, 55, 45), width=8
        )

        draw.line(
            (860, 260, 910, 280),
            fill=(70, 55, 45), width=8
        )

        # Wall shelf
        rounded_rectangle(
            draw, (650, 590, 1010, 650), 12,
            (115, 70, 45)
        )

        for x, color in [
            (690, (190, 70, 65)),
            (745, (70, 130, 180)),
            (800, (225, 175, 65)),
            (855, (100, 155, 95))
        ]:
            rounded_rectangle(
                draw, (x, 480, x+45, 590), 5, color
            )

        # Sofa
        rounded_rectangle(
            draw, (90, 1020, 600, 1390), 45,
            (65, 135, 175),
            (35, 75, 105), 10
        )

        rounded_rectangle(
            draw, (120, 960, 570, 1190), 35,
            (85, 165, 205),
            (35, 85, 120), 8
        )

        draw.line(
            (345, 1020, 345, 1370),
            fill=(45, 105, 145), width=8
        )

        # Cushions
        rounded_rectangle(
            draw, (155, 1000, 315, 1150), 25,
            (255, 190, 100)
        )

        rounded_rectangle(
            draw, (375, 1000, 535, 1150), 25,
            (230, 120, 145)
        )

        # Side table
        rounded_rectangle(
            draw, (760, 1120, 1010, 1400), 18,
            (135, 85, 50),
            (80, 45, 25), 7
        )

        # Lamp
        draw.polygon(
            [(790, 1120), (980, 1120),
             (940, 950), (830, 950)],
            fill=(255, 215, 120)
        )

        draw.rectangle(
            (875, 1110, 895, 1200),
            fill=(100, 70, 45)
        )

        draw.ellipse(
            (845, 1185, 925, 1210),
            fill=(100, 70, 45)
        )

        # Plant
        plant(950, 980, 0.65)

    return img.convert("RGBA")


# ---------------- CHARACTER CACHE ----------------

CHARACTER_CACHE = {}


def get_character(name, expression, talking):
    key = (name, expression, talking)

    if key in CHARACTER_CACHE:
        return CHARACTER_CACHE[key].copy()

    suffix = "_talk" if talking else ""

    filenames = [
        f"{name}_{expression}{suffix}_rig.png",
        f"{name}_neutral{suffix}_rig.png",
        f"{name}_{expression}{suffix}.png",
        f"{name}_neutral{suffix}.png"
    ]

    for filename in filenames:
        path = os.path.join(CHAR_DIR, filename)

        if os.path.isfile(path):
            image = Image.open(path).convert("RGBA")
            CHARACTER_CACHE[key] = image.copy()
            return image

    raise FileNotFoundError(
        f"Character asset missing: {name}, {expression}, {talking}"
    )


# ---------------- DYNAMIC ARM RIG ----------------

def skin_color(name):
    if name == "mummy":
        return (238, 177, 135, 255)
    return (239, 181, 142, 255)


def draw_hand(draw, x, y, color, pointing=False, raised=False):
    x = int(x)
    y = int(y)

    draw.ellipse(
        (x - 20, y - 20, x + 20, y + 20),
        fill=color,
        outline=(48, 31, 29, 255),
        width=3
    )

    if pointing:
        draw.line(
            (x + 7, y - 7, x + 28, y - 37),
            fill=color, width=12
        )
        draw.line(
            (x + 7, y - 7, x + 28, y - 37),
            fill=(48, 31, 29, 255), width=3
        )

    elif raised:
        for offset in [-13, 0, 13]:
            draw.line(
                (x + offset, y - 10, x + offset - 3, y - 38),
                fill=color, width=9
            )
            draw.line(
                (x + offset, y - 10, x + offset - 3, y - 38),
                fill=(48, 31, 29, 255), width=2
            )


def draw_arm(draw, shoulder, elbow, wrist, color,
             pointing=False, raised=False):

    outline = (48, 31, 29, 255)

    draw.line(
        [shoulder, elbow],
        fill=outline, width=35
    )

    draw.line(
        [shoulder, elbow],
        fill=color, width=27
    )

    draw.line(
        [elbow, wrist],
        fill=outline, width=32
    )

    draw.line(
        [elbow, wrist],
        fill=color, width=24
    )

    ex, ey = elbow

    draw.ellipse(
        (ex - 15, ey - 15, ex + 15, ey + 15),
        fill=color, outline=outline, width=3
    )

    draw_hand(
        draw, wrist[0], wrist[1],
        color, pointing, raised
    )


def draw_animated_arms(image, name, pose, frame, speaking):
    overlay = Image.new(
        "RGBA", (SOURCE_W, SOURCE_H), (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(overlay)

    color = skin_color(name)

    phase = frame * 0.20
    movement = math.sin(phase) * 16
    talking_motion = math.sin(frame * 0.65) * 12 if speaking else 0

    if pose == "handsup":
        left_elbow = (120, 315 + movement)
        left_wrist = (100, 245 + movement + talking_motion)

        right_elbow = (395, 315 - movement)
        right_wrist = (415, 245 - movement - talking_motion)

        left_raised = True
        right_raised = True
        left_point = False
        right_point = False

    elif pose == "point":
        left_elbow = (115, 445 + movement)
        left_wrist = (135, 535 + movement)

        right_elbow = (390, 335 + movement)
        right_wrist = (445, 275 + movement + talking_motion)

        left_raised = False
        right_raised = False
        left_point = False
        right_point = True

    elif pose == "explain":
        left_elbow = (112, 345 + movement)
        left_wrist = (85, 300 + talking_motion)

        right_elbow = (400, 345 - movement)
        right_wrist = (430, 300 - talking_motion)

        left_raised = True
        right_raised = True
        left_point = False
        right_point = False

    else:
        left_elbow = (110, 475 + movement)
        left_wrist = (135, 545 + movement)

        right_elbow = (405, 475 - movement)
        right_wrist = (375, 545 - movement)

        left_raised = False
        right_raised = False
        left_point = False
        right_point = False

    left_shoulder = (165, 375)
    right_shoulder = (345, 375)

    draw_arm(
        draw, left_shoulder, left_elbow, left_wrist,
        color, left_point, left_raised
    )

    draw_arm(
        draw, right_shoulder, right_elbow, right_wrist,
        color, right_point, right_raised
    )

    return Image.alpha_composite(image, overlay)


# ---------------- HEAD AND BODY MOVEMENT ----------------

def animate_character(base_image, frame, name, pose, speaking):
    phase = frame * 0.16

    bob = int(math.sin(phase * 1.8) * 9)
    sway = math.sin(phase) * 6

    if speaking:
        bob += int(math.sin(frame * 0.55) * 4)

    if name == "mummy":
        tilt = math.sin(phase * 0.8) * 1.8
    else:
        tilt = math.sin(phase * 1.1 + 1) * 2.5

    sprite = draw_animated_arms(
        base_image, name, pose, frame, speaking
    )

    sprite = sprite.resize(
        (CHARACTER_WIDTH, CHARACTER_HEIGHT),
        Image.Resampling.LANCZOS
    )

    sprite = sprite.rotate(
        tilt,
        resample=Image.Resampling.BICUBIC,
        expand=False
    )

    return sprite, int(sway), bob


# ---------------- GESTURE SELECTION ----------------

def choose_pose(scene, frame, character):
    emotion = str(scene.get("emotion", "neutral")).lower()
    speaker = str(scene.get("speaker", "both")).lower()

    requested = str(scene.get("pose", "")).lower()

    valid = ["normal", "explain", "point", "handsup"]

    if requested in valid:
        return requested

    if speaker == "none":
        return "normal"

    if speaker in ["mummy", "beta"] and speaker != character:
        return "normal"

    if emotion == "angry":
        poses = ["point", "explain", "handsup", "point"]
    elif emotion == "happy":
        poses = ["handsup", "explain", "handsup"]
    elif emotion == "sad":
        poses = ["normal", "explain", "normal"]
    else:
        poses = ["explain", "point", "explain", "normal"]

    period = max(1, int(FPS * 1.1))
    index = (frame // period) % len(poses)

    return poses[index]


# ---------------- BLINKING ----------------

def blink_character(image, name):
    result = image.copy()
    draw = ImageDraw.Draw(result)

    if name == "mummy":
        skin = (238, 177, 135, 255)
    else:
        skin = (239, 181, 142, 255)

    draw.ellipse((150, 158, 195, 193), fill=skin)
    draw.ellipse((241, 158, 286, 193), fill=skin)

    draw.arc(
        (150, 165, 195, 190),
        0, 180, fill=(70, 40, 35, 255), width=4
    )

    draw.arc(
        (241, 165, 286, 190),
        0, 180, fill=(70, 40, 35, 255), width=4
    )

    return result


def is_blink_frame(frame, offset=0):
    value = (frame + offset) % 84
    return value in [0, 1, 2]


# ---------------- TEXT ----------------

def text_width(draw, text, font):
    box = draw.textbbox(
        (0, 0), text, font=font,
        direction="ltr", language="hi"
    )

    return box[2] - box[0]


def wrap_text(text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    dummy = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(dummy)

    for word in words:
        test = word if not current else current + " " + word

        if text_width(draw, test, font) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines[:3]


def draw_dialogue(img, speaker, dialogue, frame):
    draw = ImageDraw.Draw(img)

    pulse = int((math.sin(frame * 0.15) + 1) * 3)

    panel = (55, 1610 - pulse, 1025, 1885)

    rounded_rectangle(
        draw, panel, 35,
        (25, 25, 35, 245),
        (255, 210, 90, 255), 7
    )

    if speaker == "mummy":
        label = "MUMMY"
        label_color = (255, 155, 190)
    elif speaker == "beta":
        label = "BETA"
        label_color = (110, 205, 255)
    else:
        label = "MUMMY & BETA"
        label_color = (255, 220, 100)

    draw.text(
        (95, 1645 - pulse),
        label,
        font=FONT_TITLE,
        fill=label_color,
        stroke_width=1,
        stroke_fill=(20, 20, 20)
    )

    lines = wrap_text(dialogue, FONT_DIALOGUE, 850)
    y = 1730 - pulse

    for line in lines:
        draw.text(
            (95, y),
            line,
            font=FONT_DIALOGUE,
            fill=(255, 255, 255),
            stroke_width=2,
            stroke_fill=(0, 0, 0),
            direction="ltr",
            language="hi"
        )

        y += 58


# ---------------- SCENE RENDERING ----------------

def render_scene(scene, scene_index, start_frame):
    dialogue = str(scene.get("dialogue", ""))
    speaker = str(scene.get("speaker", "both")).lower()

    if speaker not in ["mummy", "beta", "both", "none"]:
        speaker = "both"

    background_name = str(
        scene.get("background", "home")
    ).lower()

    expression = str(
        scene.get("emotion", "neutral")
    ).lower()

    if expression not in ["neutral", "happy", "sad", "angry"]:
        expression = "neutral"

    duration = max(1, float(scene.get("duration", 4)))
    frame_count = max(12, int(duration * FPS))

    background = make_background(background_name)

    for frame in range(frame_count):
        img = background.copy()

        mouth_open = (frame // 2) % 2 == 0

        mummy_talking = speaker == "mummy" and mouth_open
        beta_talking = speaker == "beta" and mouth_open

        if speaker == "both":
            mummy_talking = mouth_open
            beta_talking = mouth_open

        mummy_pose = choose_pose(scene, frame, "mummy")
        beta_pose = choose_pose(scene, frame + 8, "beta")

        mummy_base = get_character(
            "mummy", expression, mummy_talking
        )

        beta_base = get_character(
            "beta", expression, beta_talking
        )

        mummy, mummy_sway, mummy_bob = animate_character(
            mummy_base, frame, "mummy",
            mummy_pose, mummy_talking
        )

        beta, beta_sway, beta_bob = animate_character(
            beta_base, frame + 18, "beta",
            beta_pose, beta_talking
        )

        mummy_x = 65 + mummy_sway
        beta_x = 590 + beta_sway

        mummy_y = 990 + mummy_bob
        beta_y = 990 + beta_bob

        img.alpha_composite(mummy, (mummy_x, mummy_y))
        img.alpha_composite(beta, (beta_x, beta_y))

        draw_dialogue(img, speaker, dialogue, frame)

        frame_path = os.path.join(
            WORK_DIR,
            "frame_{:06d}.png".format(start_frame + frame)
        )

        img.convert("RGB").save(
            frame_path, "PNG", optimize=True
        )

    return start_frame + frame_count


# ---------------- MAIN ----------------

def main():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError("cartoon_scenes.json missing.")

    if not os.path.isdir(CHAR_DIR):
        raise FileNotFoundError("Character folder missing.")

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    scenes = data.get("scenes", [])

    if not scenes:
        raise ValueError("No scenes found.")

    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)

    os.makedirs(WORK_DIR, exist_ok=True)
    CHARACTER_CACHE.clear()

    frame_number = 0

    print("================================")
    print("NITISH 2D CARTOON RIG ANIMATION")
    print("================================")
    print("Resolution: 1080x1920")
    print("Render FPS:", FPS)
    print("Final FPS: 30")
    print("Professional backgrounds: ENABLED")
    print("Kitchen / Bedroom / Home: ENABLED")
    print("Street / Garden: ENABLED")
    print("Dynamic arms: ENABLED")
    print("Elbow and wrist animation: ENABLED")
    print("Hindi RAQM: ENABLED")

    for index, scene in enumerate(scenes):
        print("Rendering scene:", index + 1)

        frame_number = render_scene(
            scene, index, frame_number
        )

    ffmpeg_command = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(WORK_DIR, "frame_%06d.png"),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        "-movflags", "+faststart",
        OUTPUT_FILE
    ]

    print("Creating MP4...")

    subprocess.run(ffmpeg_command, check=True)

    print("CARTOON VIDEO CREATED")
    print("Output:", OUTPUT_FILE)
    print("Total frames:", frame_number)


if __name__ == "__main__":
    main()
