import os
import json
import math
import shutil
import subprocess
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAR_DIR = os.path.join(ROOT, "assets", "characters")
WORK_DIR = os.path.join(ROOT, "work")
FRAME_DIR = os.path.join(WORK_DIR, "cartoon_frames")
INPUT_FILE = os.path.join(ROOT, "cartoon_scenes.json")
OUTPUT_FILE = os.path.join(WORK_DIR, "cartoon_silent.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 12
FINAL_FPS = 30

CHAR_W = 420
CHAR_H = 630

os.makedirs(FRAME_DIR, exist_ok=True)
os.makedirs(WORK_DIR, exist_ok=True)

random.seed(17)


# --------------------------------------------------
# FONT
# --------------------------------------------------

def load_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


FONT = load_font(48)
SMALL_FONT = load_font(30)


# --------------------------------------------------
# COLOR AND DRAW HELPERS
# --------------------------------------------------

def gradient_background(top, bottom):
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)

    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(
            int(top[i] * (1 - t) + bottom[i] * t)
            for i in range(3)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    return img.convert("RGBA")


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(
        box,
        radius=radius,
        fill=fill,
        outline=outline,
        width=width
    )


def soft_shadow(img, box, radius=35, blur=25, opacity=90):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    x1, y1, x2, y2 = box
    d.ellipse(
        (x1, y1, x2, y2),
        fill=(0, 0, 0, opacity)
    )

    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


# --------------------------------------------------
# BACKGROUND SCENES
# --------------------------------------------------

def make_background(name, t=0):
    name = str(name or "home").lower()

    if name == "kitchen":
        img = gradient_background(
            (255, 218, 170),
            (173, 111, 76)
        )
        d = ImageDraw.Draw(img)

        # Kitchen wall
        d.rectangle((0, 0, WIDTH, 1100), fill=(244, 207, 164))

        # Wall tiles
        for x in range(0, WIDTH, 135):
            d.line((x, 180, x, 1050), fill=(225, 183, 143), width=4)

        for y in range(180, 1050, 110):
            d.line((0, y, WIDTH, y), fill=(225, 183, 143), width=4)

        # Window
        rounded(d, (680, 230, 1010, 620), 18, (75, 135, 165))
        d.rectangle((700, 250, 990, 600), fill=(145, 205, 222))
        d.line((845, 250, 845, 600), fill=(245, 230, 205), width=15)
        d.line((700, 420, 990, 420), fill=(245, 230, 205), width=15)

        # Kitchen counter
        d.rectangle((0, 1050, WIDTH, 1190), fill=(115, 65, 43))
        d.rectangle((0, 1190, WIDTH, HEIGHT), fill=(151, 91, 57))

        # Cabinets
        for x in (50, 360, 670):
            rounded(d, (x, 750, x + 250, 1030), 12, (184, 111, 65))
            d.rectangle((x + 115, 750, x + 125, 1030), fill=(110, 65, 42))
            d.ellipse((x + 105, 870, x + 125, 890), fill=(245, 205, 115))

        # Cooking pot
        rounded(d, (760, 930, 930, 1060), 22, (75, 83, 91))
        d.ellipse((745, 910, 945, 955), fill=(48, 55, 63))
        d.arc((795, 850, 895, 970), 180, 360, fill=(80, 80, 80), width=12)

    elif name == "bedroom":
        img = gradient_background(
            (180, 198, 230),
            (93, 111, 155)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 0, WIDTH, 1150), fill=(174, 188, 219))

        # Wall decoration
        rounded(d, (90, 220, 400, 540), 20, (245, 235, 212))
        rounded(d, (115, 245, 375, 515), 10, (115, 160, 190))

        # Window
        rounded(d, (700, 170, 1000, 600), 15, (66, 93, 134))
        d.rectangle((720, 190, 980, 580), fill=(129, 170, 207))
        d.line((850, 190, 850, 580), fill=(240, 230, 215), width=12)

        # Bed
        rounded(d, (80, 1100, 1000, 1510), 55, (91, 75, 132))
        rounded(d, (100, 1050, 980, 1240), 35, (235, 226, 211))
        rounded(d, (130, 1080, 440, 1200), 30, (250, 245, 225))
        d.rectangle((80, 1450, 1000, 1570), fill=(85, 65, 112))

        d.rectangle((0, 1570, WIDTH, HEIGHT), fill=(91, 72, 103))

    elif name == "street":
        img = gradient_background(
            (110, 185, 225),
            (245, 202, 143)
        )
        d = ImageDraw.Draw(img)

        # Sky and clouds
        d.ellipse((100, 140, 350, 250), fill=(255, 255, 255, 220))
        d.ellipse((230, 110, 470, 260), fill=(255, 255, 255, 220))
        d.ellipse((720, 180, 980, 300), fill=(255, 255, 255, 220))

        # Buildings
        buildings = [
            (0, 500, 260, 1250, (194, 126, 94)),
            (250, 420, 530, 1250, (221, 170, 111)),
            (790, 470, 1080, 1250, (190, 133, 105))
        ]

        for x1, y1, x2, y2, color in buildings:
            d.rectangle((x1, y1, x2, y2), fill=color)

            for wx in range(x1 + 30, x2 - 20, 90):
                for wy in range(y1 + 60, 1050, 130):
                    rounded(
                        d,
                        (wx, wy, wx + 48, wy + 65),
                        5,
                        (91, 145, 170)
                    )

        # Road
        d.rectangle((0, 1250, WIDTH, HEIGHT), fill=(65, 67, 73))
        d.line((0, 1570, WIDTH, 1570), fill=(240, 220, 160), width=10)

        for x in range(-100, WIDTH, 280):
            d.rectangle((x, 1660, x + 130, 1680), fill=(245, 230, 190))

        # Trees
        for x in (40, 610, 1000):
            d.rectangle((x, 900, x + 35, 1280), fill=(105, 68, 43))
            d.ellipse((x - 85, 750, x + 120, 1020), fill=(65, 132, 75))

    elif name == "garden":
        img = gradient_background(
            (116, 192, 231),
            (183, 219, 147)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 950, WIDTH, HEIGHT), fill=(87, 157, 78))

        # Sun
        d.ellipse((790, 150, 970, 330), fill=(255, 221, 115))

        # Clouds
        for x, y in ((100, 180), (420, 280)):
            d.ellipse((x, y, x + 160, y + 75), fill=(255, 255, 255))
            d.ellipse((x + 55, y - 35, x + 210, y + 85), fill=(255, 255, 255))

        # Trees
        for x in (80, 850):
            d.rectangle((x + 55, 650, x + 105, 1100), fill=(110, 71, 43))
            d.ellipse((x - 65, 450, x + 220, 820), fill=(47, 130, 69))
            d.ellipse((x + 10, 390, x + 170, 700), fill=(60, 151, 76))

        # Flowers
        for x in range(40, WIDTH, 150):
            y = 1300 + (x % 3) * 65
            d.line((x, y, x, y + 100), fill=(40, 100, 45), width=7)
            d.ellipse((x - 17, y - 18, x + 17, y + 18), fill=(255, 210, 80))
            d.ellipse((x - 32, y - 5, x - 5, y + 22), fill=(255, 120, 150))
            d.ellipse((x + 5, y - 5, x + 32, y + 22), fill=(255, 120, 150))

    else:
        # Living room / home
        img = gradient_background(
            (247, 214, 173),
            (180, 119, 79)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 0, WIDTH, 1150), fill=(242, 207, 163))

        # Wall panels
        for x in range(0, WIDTH, 270):
            d.rectangle(
                (x, 0, x + 5, 1150),
                fill=(220, 180, 139)
            )

        # Wall painting
        rounded(d, (80, 200, 370, 520), 18, (105, 70, 49))
        rounded(d, (100, 220, 350, 500), 8, (104, 157, 135))
        d.ellipse((165, 280, 285, 400), fill=(250, 211, 123))

        # Sofa
        rounded(d, (60, 1020, 1020, 1470), 65, (112, 65, 75))
        rounded(d, (90, 920, 990, 1190), 65, (142, 83, 88))
        rounded(d, (120, 1050, 420, 1270), 35, (196, 139, 126))
        rounded(d, (650, 1050, 950, 1270), 35, (196, 139, 126))

        # Floor
        d.rectangle((0, 1470, WIDTH, HEIGHT), fill=(132, 83, 55))

    # Soft cinematic light
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse((250, -250, 1000, 900), fill=(255, 240, 200, 22))
    overlay = overlay.filter(ImageFilter.GaussianBlur(100))
    img.alpha_composite(overlay)

    return img


# --------------------------------------------------
# CHARACTER ASSET LOADER
# --------------------------------------------------

CHAR_CACHE = {}


def find_character_file(name, expression="neutral", pose="normal", talking=False):
    name = name.lower()

    talk_suffix = "_talk" if talking else ""

    candidates = [
        f"{name}_{expression}_{pose}{talk_suffix}.png",
        f"{name}_{expression}_{pose}.png",
        f"{name}_{expression}{talk_suffix}.png",
        f"{name}_{expression}.png",
        f"{name}_rig.png",
        f"{name}.png"
    ]

    for filename in candidates:
        path = os.path.join(CHAR_DIR, filename)
        if os.path.exists(path):
            return path

    # Search flexible filenames
    if os.path.isdir(CHAR_DIR):
        for filename in os.listdir(CHAR_DIR):
            low = filename.lower()

            if not low.endswith(".png"):
                continue

            if name in low and expression in low and pose in low:
                return os.path.join(CHAR_DIR, filename)

        for filename in os.listdir(CHAR_DIR):
            low = filename.lower()
            if low.endswith(".png") and name in low:
                return os.path.join(CHAR_DIR, filename)

    return None


def get_character(name, expression="neutral", pose="normal", talking=False):
    key = (name, expression, pose, talking)

    if key in CHAR_CACHE:
        return CHAR_CACHE[key].copy()

    path = find_character_file(name, expression, pose, talking)

    if path:
        try:
            img = Image.open(path).convert("RGBA")
            img.thumbnail((CHAR_W, CHAR_H), Image.Resampling.LANCZOS)

            canvas = Image.new("RGBA", (CHAR_W, CHAR_H), (0, 0, 0, 0))
            x = (CHAR_W - img.width) // 2
            y = CHAR_H - img.height
            canvas.alpha_composite(img, (x, y))

            CHAR_CACHE[key] = canvas
            return canvas.copy()
        except Exception:
            pass

    return Image.new("RGBA", (CHAR_W, CHAR_H), (0, 0, 0, 0))


# --------------------------------------------------
# CHARACTER ANIMATION
# --------------------------------------------------

def animate_character(sprite, t, character_index, emotion="neutral", talking=False):
    phase = t * 2.4 + character_index * 1.5

    # Natural body bounce
    bounce = math.sin(phase) * 8

    # Body sway
    sway = math.sin(phase * 0.65) * 5

    # Reaction movement
    reaction = 0

    if emotion == "happy":
        reaction = abs(math.sin(phase * 1.5)) * 8
    elif emotion == "angry":
        reaction = math.sin(phase * 5) * 3
    elif emotion == "sad":
        reaction = -5

    sprite = sprite.rotate(
        math.sin(phase * 0.5) * 1.7,
        resample=Image.Resampling.BICUBIC,
        expand=False
    )

    return sprite, int(bounce + reaction), int(sway)


def blink_character(sprite, t, character_index):
    # Short natural blink approximately every few seconds
    blink_phase = (t + character_index * 0.7) % 3.7

    if 3.48 < blink_phase < 3.61:
        d = ImageDraw.Draw(sprite)
        d.line((175, 190, 220, 190), fill=(45, 30, 25), width=8)
        d.line((285, 190, 330, 190), fill=(45, 30, 25), width=8)

    return sprite


def choose_pose(scene, character_name, t):
    explicit_pose = scene.get("pose")

    if explicit_pose:
        return explicit_pose

    emotion = str(scene.get("emotion", "neutral")).lower()

    if emotion in ("angry", "gussa"):
        return "point" if int(t * 1.3) % 2 == 0 else "handsup"

    if emotion in ("happy", "khush"):
        return "handsup" if int(t * 1.2) % 2 == 0 else "normal"

    if emotion in ("sad", "dukhi"):
        return "normal"

    return "explain" if int(t * 1.1) % 2 == 0 else "normal"


# --------------------------------------------------
# DIALOGUE PANEL
# --------------------------------------------------

def wrap_text(text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        test = word if not current else current + " " + word

        if font.getlength(test) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def draw_dialogue(img, dialogue, speaker):
    if not dialogue:
        return

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Soft shadow
    rounded(
        d,
        (48, 1530, 1032, 1850),
        42,
        (0, 0, 0, 110)
    )

    # Main panel
    rounded(
        d,
        (40, 1510, 1040, 1830),
        42,
        (31, 25, 34, 235),
        outline=(255, 210, 140, 230),
        width=5
    )

    label = str(speaker or "Character").upper()

    rounded(
        d,
        (75, 1475, 430, 1555),
        25,
        (174, 90, 55, 255)
    )

    d.text(
        (100, 1490),
        label,
        font=SMALL_FONT,
        fill=(255, 245, 225, 255)
    )

    lines = wrap_text(dialogue, FONT, 880)
    y = 1580

    for line in lines[:3]:
        d.text(
            (90, y),
            line,
            font=FONT,
            fill=(255, 255, 255, 255),
            stroke_width=1,
            stroke_fill=(20, 15, 15, 255)
        )
        y += 78

    img.alpha_composite(layer)


# --------------------------------------------------
# CAMERA MOVEMENT
# --------------------------------------------------

def camera_effect(img, t, scene_index):
    # Very subtle cinematic camera movement
    zoom = 1.0 + 0.012 * math.sin(t * 0.55 + scene_index)

    new_w = int(WIDTH * zoom)
    new_h = int(HEIGHT * zoom)

    enlarged = img.resize(
        (new_w, new_h),
        Image.Resampling.LANCZOS
    )

    max_x = new_w - WIDTH
    max_y = new_h - HEIGHT

    offset_x = int(max_x / 2 + math.sin(t * 0.35) * 5)
    offset_y = int(max_y / 2 + math.cos(t * 0.3) * 5)

    offset_x = max(0, min(max_x, offset_x))
    offset_y = max(0, min(max_y, offset_y))

    return enlarged.crop(
        (offset_x, offset_y, offset_x + WIDTH, offset_y + HEIGHT)
    )


# --------------------------------------------------
# SCENE RENDERER
# --------------------------------------------------

def render_scene(scene, scene_index, frame_start):
    dialogue = scene.get("dialogue", "")
    speaker = str(scene.get("speaker", "mummy")).lower()
    background_name = scene.get("background", "home")
    emotion = str(scene.get("emotion", "neutral")).lower()

    duration = float(scene.get("duration", 4.5))
    total_frames = max(1, int(duration * FPS))

    bg = make_background(background_name)

    for frame_no in range(total_frames):
        t = frame_no / FPS
        frame = bg.copy()

        # Floor shadow under characters
        soft_shadow(frame, (40, 1510, 510, 1595), blur=30)
        soft_shadow(frame, (570, 1510, 1040, 1595), blur=30)

        # Separate expressions for speaker and listener
        mummy_expression = emotion if speaker in ("mummy", "both") else "neutral"
        beta_expression = emotion if speaker in ("beta", "both") else "neutral"

        mummy_talking = speaker in ("mummy", "both") and frame_no % 2 == 0
        beta_talking = speaker in ("beta", "both") and frame_no % 2 == 0

        mummy_pose = choose_pose(scene, "mummy", t)
        beta_pose = choose_pose(scene, "beta", t)

        mummy = get_character(
            "mummy",
            mummy_expression,
            mummy_pose,
            mummy_talking
        )

        beta = get_character(
            "beta",
            beta_expression,
            beta_pose,
            beta_talking
        )

        mummy, mummy_bounce, mummy_sway = animate_character(
            mummy, t, 0, mummy_expression, mummy_talking
        )

        beta, beta_bounce, beta_sway = animate_character(
            beta, t, 1, beta_expression, beta_talking
        )

        mummy = blink_character(mummy, t, 0)
        beta = blink_character(beta, t, 1)

        # Characters enter slightly differently by scene
        entrance = min(1.0, (frame_no + 1) / 7)
        mummy_x = int(45 + (1 - entrance) * -100 + mummy_sway)
        beta_x = int(615 + (1 - entrance) * 100 + beta_sway)

        mummy_y = int(850 - mummy_bounce)
        beta_y = int(850 - beta_bounce)

        # Character contact shadows
        shadow_layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)

        sd.ellipse(
            (mummy_x + 50, 1450, mummy_x + 390, 1540),
            fill=(0, 0, 0, 75)
        )

        sd.ellipse(
            (beta_x + 50, 1450, beta_x + 390, 1540),
            fill=(0, 0, 0, 75)
        )

        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(25))
        frame.alpha_composite(shadow_layer)

        # Composite characters
        frame.alpha_composite(mummy, (mummy_x, mummy_y))
        frame.alpha_composite(beta, (beta_x, beta_y))

        # Dialogue panel
        draw_dialogue(frame, dialogue, speaker)

        # Cinematic camera
        frame = camera_effect(frame, t, scene_index)

        frame_path = os.path.join(
            FRAME_DIR,
            f"frame_{frame_start + frame_no:06d}.png"
        )

        frame.convert("RGB").save(
            frame_path,
            quality=95
        )

    return frame_start + total_frames


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    print("NITISH CARTOON RENDERER V3")
    print("Resolution:", WIDTH, "x", HEIGHT)
    print("Render FPS:", FPS)
    print("Final FPS:", FINAL_FPS)
    print("Cinematic backgrounds: ENABLED")
    print("Character movement: ENABLED")
    print("Expressions and blinking: ENABLED")
    print("Camera movement: ENABLED")

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            "cartoon_scenes.json not found: " + INPUT_FILE
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    scenes = data.get("scenes", data) if isinstance(data, dict) else data

    if not isinstance(scenes, list) or not scenes:
        raise ValueError("No scenes found in cartoon_scenes.json")

    if os.path.isdir(FRAME_DIR):
        shutil.rmtree(FRAME_DIR)

    os.makedirs(FRAME_DIR, exist_ok=True)

    frame_start = 0

    for index, scene in enumerate(scenes):
        print("Rendering scene:", index + 1, "/", len(scenes))

        frame_start = render_scene(
            scene,
            index,
            frame_start
        )

    print("Total frames:", frame_start)

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed")

    command = [
        ffmpeg,
        "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAME_DIR, "frame_%06d.png"),
        "-vf", f"scale={WIDTH}:{HEIGHT}:flags=lanczos,fps={FINAL_FPS}",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        OUTPUT_FILE
    ]

    subprocess.run(command, check=True)

    print("CARTOON VIDEO CREATED")
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
