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

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

# ---------------- HINDI FONT AND TEXT SHAPING ----------------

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

    raise RuntimeError(
        "Hindi font missing. Install fonts-noto-core."
    )


if not features.check_feature("raqm"):
    raise RuntimeError(
        "Pillow RAQM support is missing. "
        "Install libraqm, HarfBuzz and FriBidi before installing Pillow."
    )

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
print("Hindi text shaping: RAQM enabled")


# ---------------- DRAW HELPERS ----------------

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

    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = tuple(
            int(top[i] * (1 - ratio) + bottom[i] * ratio)
            for i in range(3)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    draw.rectangle(
        (0, 0, WIDTH, 1450),
        fill=(255, 255, 255)
    )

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

    rounded_rectangle(
        draw,
        (690, 190, 1000, 440),
        25,
        (255, 255, 255),
        (190, 130, 80),
        12
    )

    draw.rectangle(
        (0, 1450, WIDTH, HEIGHT),
        fill=(190, 135, 95)
    )

    for x in range(0, WIDTH, 180):
        draw.line(
            (x, 1450, x - 80, HEIGHT),
            fill=(155, 105, 75),
            width=5
        )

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


# ---------------- CHARACTER IMAGE CACHE ----------------

CHARACTER_CACHE = {}


def get_character(name, expression, talking, pose="normal"):
    key = (name, expression, talking, pose)

    if key in CHARACTER_CACHE:
        return CHARACTER_CACHE[key]

    suffix = "_talk" if talking else ""

    filenames = [
        f"{name}_{expression}_{pose}{suffix}.png",
        f"{name}_{expression}{suffix}.png",
        f"{name}_neutral_{pose}{suffix}.png",
        f"{name}_neutral{suffix}.png",
        f"{name}_neutral.png"
    ]

    for filename in filenames:
        path = os.path.join(CHAR_DIR, filename)

        if os.path.isfile(path):
            image = Image.open(path).convert("RGBA")
            image = image.resize(
                (CHARACTER_WIDTH, CHARACTER_HEIGHT),
                Image.Resampling.LANCZOS
            )

            CHARACTER_CACHE[key] = image
            return image

    raise FileNotFoundError(
        f"Character image missing: {name}, {expression}, {pose}"
    )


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
        0, 180,
        fill=(70, 40, 35, 255),
        width=4
    )

    draw.arc(
        (241, 165, 286, 190),
        0, 180,
        fill=(70, 40, 35, 255),
        width=4
    )

    return result


def is_blink_frame(frame, offset=0):
    value = (frame + offset) % 84
    return value in [0, 1, 2]


# ---------------- CHARACTER MOVEMENT ----------------

def animate_character(base_image, frame, name):
    phase = frame * 0.16

    bob = int(math.sin(phase * 1.8) * 12)
    sway = math.sin(phase) * 7

    if name == "mummy":
        tilt = math.sin(phase * 0.8) * 2.2
    else:
        tilt = math.sin(phase * 1.1 + 1) * 3.0

    sprite = base_image.copy()

    if is_blink_frame(frame, 0 if name == "mummy" else 18):
        sprite = blink_character(sprite, name)

    sprite = sprite.rotate(
        tilt,
        resample=Image.Resampling.BICUBIC,
        expand=False
    )

    return sprite, int(sway), bob


# ---------------- GESTURE SELECTION ----------------

def choose_pose(scene, frame, speaker):
    requested_pose = str(scene.get("pose", "")).lower()

    valid_poses = ["normal", "explain", "point", "handsup"]

    if requested_pose in valid_poses:
        return requested_pose

    if speaker == "none":
        return "normal"

    emotion = str(scene.get("emotion", "neutral")).lower()

    if emotion == "angry":
        poses = ["explain", "point", "handsup"]
    elif emotion == "happy":
        poses = ["explain", "handsup", "explain"]
    elif emotion == "sad":
        poses = ["normal", "explain"]
    else:
        poses = ["explain", "point", "normal", "explain"]

    gesture_period = max(1, int(FPS * 1.5))
    gesture_index = (frame // gesture_period) % len(poses)

    return poses[gesture_index]


# ---------------- HINDI DIALOGUE TEXT ----------------

def text_width(draw, text, font):
    box = draw.textbbox(
        (0, 0),
        text,
        font=font,
        direction="ltr",
        language="hi"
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

    panel = (
        55,
        1610 - pulse,
        1025,
        1885
    )

    rounded_rectangle(
        draw,
        panel,
        35,
        (25, 25, 35, 245),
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

    background = make_background(
        scene_index,
        background_name
    )

    for frame in range(frame_count):
        img = background.copy()

        mouth_open = (frame // 2) % 2 == 0

        mummy_talking = speaker in ["mummy", "both"] and mouth_open
        beta_talking = speaker in ["beta", "both"] and mouth_open

        mummy_pose = choose_pose(scene, frame, speaker)
        beta_pose = choose_pose(scene, frame + 12, speaker)

        if speaker == "mummy":
            beta_pose = "normal"
        elif speaker == "beta":
            mummy_pose = "normal"

        mummy_base = get_character(
            "mummy",
            expression,
            mummy_talking,
            mummy_pose
        )

        beta_base = get_character(
            "beta",
            expression,
            beta_talking,
            beta_pose
        )

        mummy, mummy_sway, mummy_bob = animate_character(
            mummy_base,
            frame,
            "mummy"
        )

        beta, beta_sway, beta_bob = animate_character(
            beta_base,
            frame + 18,
            "beta"
        )

        mummy_x = 65 + mummy_sway
        beta_x = 590 + beta_sway

        mummy_y = 990 + mummy_bob
        beta_y = 990 + beta_bob

        img.alpha_composite(mummy, (mummy_x, mummy_y))
        img.alpha_composite(beta, (beta_x, beta_y))

        draw_dialogue(
            img,
            speaker,
            dialogue,
            frame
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


# ---------------- MAIN ----------------

def main():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            "Missing cartoon_scenes.json. "
            "The task.js integration must create this file."
        )

    if not os.path.isdir(CHAR_DIR):
        raise FileNotFoundError(
            "Character folder missing. Run character_generator.py first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    scenes = data.get("scenes", [])

    if not scenes:
        raise ValueError(
            "No scenes found in cartoon_scenes.json"
        )

    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)

    os.makedirs(WORK_DIR, exist_ok=True)

    CHARACTER_CACHE.clear()

    frame_number = 0

    print("CARTOON ANIMATION STARTED")
    print("Hindi font:", HINDI_FONT)
    print("RAQM text shaping: ENABLED")
    print("Resolution: 1080x1920")
    print("Render FPS:", FPS)
    print("Final video FPS: 30")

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
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        "-movflags", "+faststart",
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
