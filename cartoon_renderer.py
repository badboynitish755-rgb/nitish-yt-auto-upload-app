import os
import json
import math
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))

CHAR_DIR = os.path.join(ROOT, "assets", "characters")
WORK_DIR = os.path.join(ROOT, "work", "cartoon_frames")
VIDEO_DIR = os.path.join(ROOT, "videos")

INPUT_FILE = os.path.join(ROOT, "cartoon_scenes.json")
OUTPUT_FILE = os.path.join(ROOT, "work", "cartoon_silent.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 12

os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(VIDEO_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


def load_font(size):
    font_paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            return ImageFont.truetype(font_path, size)

    return ImageFont.load_default()


FONT_TITLE = load_font(58)
FONT_DIALOGUE = load_font(49)
FONT_SMALL = load_font(30)


def rounded_rectangle(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(
        box,
        radius=radius,
        fill=fill,
        outline=outline,
        width=width
    )


def make_background(scene_number, background_name):
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)

    backgrounds = {
        "home": ((255, 220, 175), (255, 245, 220)),
        "kitchen": ((255, 205, 150), (255, 240, 195)),
        "street": ((150, 205, 245), (225, 240, 255)),
        "bedroom": ((155, 155, 220), (235, 220, 255)),
        "garden": ((130, 210, 145), (220, 250, 190))
    }

    top, bottom = backgrounds.get(
        background_name,
        backgrounds["home"]
    )

    # Vertical color gradient
    for y in range(HEIGHT):
        ratio = y / HEIGHT

        color = tuple(
            int(top[i] * (1 - ratio) + bottom[i] * ratio)
            for i in range(3)
        )

        draw.line((0, y, WIDTH, y), fill=color)

    # Background wall
    draw.rectangle(
        (0, 0, WIDTH, 1450),
        fill=(255, 255, 255, 25)
    )

    # Windows
    rounded_rectangle(
        draw,
        (65, 170, 390, 580),
        25,
        (170, 220, 255),
        (255, 255, 255),
        12
    )

    draw.line((225, 170, 225, 580), fill="white", width=12)
    draw.line((65, 375, 390, 375), fill="white", width=12)

    # Wall decoration
    rounded_rectangle(
        draw,
        (690, 190, 1000, 440),
        25,
        (255, 255, 255),
        (190, 130, 80),
        12
    )

    # Floor
    draw.rectangle(
        (0, 1450, WIDTH, HEIGHT),
        fill=(190, 135, 95)
    )

    # Floor lines
    for x in range(0, WIDTH, 180):
        draw.line(
            (x, 1450, x - 80, HEIGHT),
            fill=(155, 105, 75),
            width=5
        )

    # Background-specific objects
    if background_name == "kitchen":
        rounded_rectangle(
            draw,
            (650, 1000, 1030, 1370),
            30,
            (235, 235, 240),
            (90, 90, 100),
            10
        )

        draw.rectangle(
            (690, 1050, 990, 1110),
            fill=(80, 150, 210)
        )

        draw.ellipse(
            (720, 880, 900, 1040),
            fill=(220, 70, 60)
        )

    elif background_name == "street":
        draw.rectangle(
            (0, 1320, WIDTH, 1450),
            fill=(110, 110, 115)
        )

        for x in range(50, WIDTH, 250):
            draw.rectangle(
                (x, 760, x + 100, 1320),
                fill=(210, 180, 140)
            )

    elif background_name == "garden":
        for x in [60, 850, 970]:
            draw.rectangle(
                (x, 1100, x + 35, 1450),
                fill=(110, 75, 40)
            )

            draw.ellipse(
                (x - 100, 930, x + 135, 1200),
                fill=(50, 150, 65)
            )

    elif background_name == "bedroom":
        rounded_rectangle(
            draw,
            (650, 1050, 1040, 1440),
            35,
            (120, 110, 190),
            (70, 55, 120),
            10
        )

    return img.convert("RGBA")


def get_character(name, expression, talking):
    filename = name + "_" + expression

    if talking:
        filename += "_talk"

    filename += ".png"

    path = os.path.join(CHAR_DIR, filename)

    if not os.path.exists(path):
        fallback = os.path.join(
            CHAR_DIR,
            name + "_neutral.png"
        )

        if not os.path.exists(fallback):
            raise FileNotFoundError(
                "Character image missing: " + path
            )

        path = fallback

    return Image.open(path).convert("RGBA")


def wrap_text(text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    dummy = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(dummy)

    for word in words:
        test = word if not current else current + " " + word

        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines[:3]


def draw_dialogue(img, speaker, dialogue):
    draw = ImageDraw.Draw(img)

    panel = (55, 1610, 1025, 1885)

    rounded_rectangle(
        draw,
        panel,
        35,
        (25, 25, 35, 235),
        (255, 210, 90, 255),
        7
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
        (95, 1645),
        label,
        font=FONT_TITLE,
        fill=label_color,
        stroke_width=1,
        stroke_fill=(20, 20, 20)
    )

    lines = wrap_text(dialogue, FONT_DIALOGUE, 850)

    y = 1730

    for line in lines:
        draw.text(
            (95, y),
            line,
            font=FONT_DIALOGUE,
            fill=(255, 255, 255),
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )

        y += 58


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

    duration = float(scene.get("duration", 4))
    frame_count = max(12, int(duration * FPS))

    background = make_background(
        scene_index,
        background_name
    )

    mummy_normal = get_character(
        "mummy",
        expression,
        False
    )

    beta_normal = get_character(
        "beta",
        expression,
        False
    )

    mummy_talk = get_character(
        "mummy",
        expression,
        True
    )

    beta_talk = get_character(
        "beta",
        expression,
        True
    )

    character_width = 420
    character_height = 630

    mummy_normal = mummy_normal.resize(
        (character_width, character_height),
        Image.Resampling.LANCZOS
    )

    beta_normal = beta_normal.resize(
        (character_width, character_height),
        Image.Resampling.LANCZOS
    )

    mummy_talk = mummy_talk.resize(
        (character_width, character_height),
        Image.Resampling.LANCZOS
    )

    beta_talk = beta_talk.resize(
        (character_width, character_height),
        Image.Resampling.LANCZOS
    )

    for frame in range(frame_count):
        img = background.copy()

        # Small character body movement
        bob = int(math.sin(frame * 0.35) * 9)

        # Mouth animation
        mouth_open = (frame // 2) % 2 == 0

        if speaker == "mummy" and mouth_open:
            mummy = mummy_talk
        else:
            mummy = mummy_normal

        if speaker == "beta" and mouth_open:
            beta = beta_talk
        else:
            beta = beta_normal

        # Characters move slightly
        mummy_x = 65 + int(math.sin(frame * 0.08) * 8)
        beta_x = 590 + int(math.sin(frame * 0.08 + 1) * 8)

        img.alpha_composite(
            mummy,
            (mummy_x, 990 + bob)
        )

        img.alpha_composite(
            beta,
            (beta_x, 990 - bob)
        )

        # Dialogue panel
        draw_dialogue(
            img,
            speaker,
            dialogue
        )

        frame_path = os.path.join(
            WORK_DIR,
            "frame_{:06d}.png".format(start_frame + frame)
        )

        img.convert("RGB").save(
            frame_path,
            "PNG",
            optimize=True
        )

    return start_frame + frame_count


def main():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            "Missing cartoon_scenes.json. "
            "The task.js integration will create this file."
        )

    if not os.path.isdir(CHAR_DIR):
        raise FileNotFoundError(
            "Character folder missing. Run character_generator.py first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    scenes = data.get("scenes", [])

    if not scenes:
        raise ValueError("No scenes found in cartoon_scenes.json")

    # Remove old frames
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)

    os.makedirs(WORK_DIR, exist_ok=True)

    frame_number = 0

    print("CARTOON ANIMATION STARTED")

    for index, scene in enumerate(scenes):
        print("Rendering scene:", index + 1)

        frame_number = render_scene(
            scene,
            index,
            frame_number
        )

    ffmpeg_command = [
        "ffmpeg",
        "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(WORK_DIR, "frame_%06d.png"),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "24",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        OUTPUT_FILE
    ]

    print("Creating MP4 video...")

    subprocess.run(
        ffmpeg_command,
        check=True
    )

    print("\nCARTOON VIDEO CREATED!")
    print("Output:", OUTPUT_FILE)
    print("Total frames:", frame_number)


if __name__ == "__main__":
    main()
