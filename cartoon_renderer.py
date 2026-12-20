import os
import json
import math
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAR_DIR = os.path.join(ROOT, "assets", "characters")
WORK_DIR = os.path.join(ROOT, "work")
FRAME_DIR = os.path.join(WORK_DIR, "cartoon_frames")

INPUT_FILE = os.path.join(ROOT, "cartoon_scenes.json")
OUTPUT_FILE = os.path.join(WORK_DIR, "cartoon_silent.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 15
FINAL_FPS = 30

CHAR_W = 460
CHAR_H = 690

CHARACTERS = {
    "chiku": "chiku.png",
    "pihu": "pihu.png"
}

os.makedirs(WORK_DIR, exist_ok=True)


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


FONT = load_font(47)
SMALL_FONT = load_font(30)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(
        box,
        radius=radius,
        fill=fill,
        outline=outline,
        width=width
    )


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


def make_background(name, t=0):
    name = str(name or "home").lower()

    if name == "kitchen":
        img = gradient_background(
            (255, 224, 183),
            (143, 91, 65)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 0, WIDTH, 1150), fill=(244, 211, 173))

        for x in range(0, WIDTH, 135):
            d.line((x, 150, x, 1100), fill=(222, 185, 151), width=3)

        for y in range(150, 1100, 110):
            d.line((0, y, WIDTH, y), fill=(222, 185, 151), width=3)

        rounded(d, (690, 220, 1010, 620), 20, (125, 190, 215))
        d.line((850, 230, 850, 610), fill=(245, 235, 215), width=14)
        d.line((700, 420, 1000, 420), fill=(245, 235, 215), width=14)

        d.rectangle((0, 1120, WIDTH, 1280), fill=(104, 62, 43))
        d.rectangle((0, 1280, WIDTH, HEIGHT), fill=(165, 105, 69))

        for x in (40, 370, 700):
            rounded(d, (x, 760, x + 250, 1090), 15, (177, 112, 70))
            d.line((x + 125, 760, x + 125, 1090), fill=(105, 66, 43), width=8)

    elif name == "bedroom":
        img = gradient_background(
            (187, 205, 239),
            (82, 101, 146)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 0, WIDTH, 1180), fill=(177, 193, 224))

        rounded(d, (100, 220, 410, 540), 20, (245, 235, 215))
        rounded(d, (120, 240, 390, 520), 12, (116, 163, 194))

        rounded(d, (690, 180, 1000, 590), 20, (110, 155, 195))
        d.line((845, 180, 845, 590), fill=(240, 230, 215), width=12)

        rounded(d, (60, 1120, 1020, 1510), 55, (103, 78, 135))
        rounded(d, (100, 1050, 980, 1240), 40, (240, 230, 215))
        d.rectangle((0, 1510, WIDTH, HEIGHT), fill=(102, 81, 115))

    elif name == "street":
        img = gradient_background(
            (113, 187, 231),
            (239, 203, 155)
        )
        d = ImageDraw.Draw(img)

        buildings = [
            (0, 500, 270, 1250, (192, 130, 103)),
            (260, 420, 550, 1250, (220, 172, 118)),
            (780, 470, 1080, 1250, (181, 128, 107))
        ]

        for x1, y1, x2, y2, color in buildings:
            d.rectangle((x1, y1, x2, y2), fill=color)

            for wx in range(x1 + 30, x2 - 20, 90):
                for wy in range(y1 + 60, 1100, 130):
                    rounded(
                        d,
                        (wx, wy, wx + 48, wy + 65),
                        5,
                        (100, 157, 183)
                    )

        d.rectangle((0, 1250, WIDTH, HEIGHT), fill=(62, 65, 72))

        for x in range(0, WIDTH, 280):
            d.rectangle((x, 1650, x + 130, 1670), fill=(245, 230, 195))

        for x in (50, 620, 1000):
            d.rectangle((x, 900, x + 35, 1280), fill=(105, 69, 45))
            d.ellipse((x - 80, 740, x + 120, 1020), fill=(65, 132, 76))

    elif name == "garden":
        img = gradient_background(
            (119, 195, 237),
            (178, 219, 147)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 950, WIDTH, HEIGHT), fill=(88, 157, 78))
        d.ellipse((800, 140, 980, 320), fill=(255, 222, 120))

        for x, y in ((100, 180), (430, 270)):
            d.ellipse((x, y, x + 170, y + 90), fill=(255, 255, 255))
            d.ellipse((x + 65, y - 35, x + 220, y + 90), fill=(255, 255, 255))

        for x in (80, 850):
            d.rectangle((x + 55, 650, x + 105, 1100), fill=(110, 72, 43))
            d.ellipse((x - 70, 430, x + 220, 820), fill=(48, 133, 70))

        for x in range(40, WIDTH, 150):
            y = 1300 + (x % 3) * 55
            d.line((x, y, x, y + 90), fill=(45, 100, 45), width=6)
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(255, 215, 90))

    else:
        img = gradient_background(
            (247, 216, 180),
            (166, 109, 75)
        )
        d = ImageDraw.Draw(img)

        d.rectangle((0, 0, WIDTH, 1170), fill=(242, 210, 170))

        for x in range(0, WIDTH, 270):
            d.rectangle((x, 0, x + 5, 1170), fill=(220, 183, 147))

        rounded(d, (80, 200, 380, 530), 18, (105, 72, 52))
        rounded(d, (100, 220, 360, 510), 10, (105, 157, 139))
        d.ellipse((175, 285, 290, 400), fill=(250, 212, 125))

        rounded(d, (50, 1050, 1030, 1500), 60, (115, 68, 79))
        rounded(d, (80, 940, 1000, 1200), 60, (146, 88, 92))
        rounded(d, (110, 1080, 420, 1280), 35, (194, 138, 126))
        rounded(d, (650, 1080, 960, 1280), 35, (194, 138, 126))

        d.rectangle((0, 1500, WIDTH, HEIGHT), fill=(133, 85, 59))

    light = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light)
    ld.ellipse((200, -250, 1050, 900), fill=(255, 242, 205, 25))
    light = light.filter(ImageFilter.GaussianBlur(100))
    img.alpha_composite(light)

    return img


CHAR_CACHE = {}


def get_character(name):
    name = str(name).lower()

    if name not in CHARACTERS:
        raise ValueError("Unknown character: " + name)

    if name in CHAR_CACHE:
        return CHAR_CACHE[name].copy()

    path = os.path.join(CHAR_DIR, CHARACTERS[name])

    if not os.path.isfile(path):
        raise FileNotFoundError(
            "Character PNG missing: " + path +
            ". Run character_generator.py first."
        )

    img = Image.open(path).convert("RGBA")
    img.thumbnail((CHAR_W, CHAR_H), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CHAR_W, CHAR_H), (0, 0, 0, 0))

    x = (CHAR_W - img.width) // 2
    y = CHAR_H - img.height

    canvas.alpha_composite(img, (x, y))

    CHAR_CACHE[name] = canvas

    return canvas.copy()


def animate_character(sprite, t, index, emotion, talking):
    phase = t * 2.4 + index * 1.5

    bounce = math.sin(phase) * 9
    sway = math.sin(phase * 0.7) * 7

    if emotion == "happy":
        bounce += abs(math.sin(phase * 1.5)) * 9

    elif emotion == "angry":
        sway += math.sin(phase * 5) * 3

    elif emotion == "sad":
        bounce -= 5

    # Speaking character gets subtle movement.
    if talking:
        bounce += math.sin(t * 11) * 3

    angle = math.sin(phase * 0.5) * 1.5

    sprite = sprite.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        expand=False
    )

    return sprite, int(bounce), int(sway)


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

    rounded(
        d,
        (40, 1515, 1040, 1850),
        42,
        (0, 0, 0, 115)
    )

    rounded(
        d,
        (35, 1495, 1045, 1825),
        42,
        (30, 25, 37, 242),
        outline=(255, 210, 145, 235),
        width=5
    )

    label = str(speaker).upper()

    label_color = (
        (218, 166, 35, 255)
        if speaker == "chiku"
        else (211, 105, 164, 255)
    )

    rounded(
        d,
        (75, 1460, 420, 1545),
        25,
        label_color
    )

    d.text(
        (100, 1480),
        label,
        font=SMALL_FONT,
        fill=(255, 255, 255, 255)
    )

    lines = wrap_text(dialogue, FONT, 900)
    y = 1570

    for line in lines[:3]:
        d.text(
            (85, y),
            line,
            font=FONT,
            fill=(255, 255, 255, 255),
            stroke_width=1,
            stroke_fill=(15, 15, 15, 255)
        )
        y += 78

    img.alpha_composite(layer)


def camera_effect(img, t, index):
    zoom = 1.0 + 0.009 * math.sin(t * 0.5 + index)

    new_w = int(WIDTH * zoom)
    new_h = int(HEIGHT * zoom)

    enlarged = img.resize(
        (new_w, new_h),
        Image.Resampling.LANCZOS
    )

    max_x = new_w - WIDTH
    max_y = new_h - HEIGHT

    offset_x = max(0, min(
        max_x,
        int(max_x / 2 + math.sin(t * 0.3) * 4)
    ))

    offset_y = max(0, min(
        max_y,
        int(max_y / 2 + math.cos(t * 0.3) * 4)
    ))

    return enlarged.crop(
        (offset_x, offset_y, offset_x + WIDTH, offset_y + HEIGHT)
    )


def render_scene(scene, scene_index, frame_start):
    dialogue = scene.get("dialogue", "")
    speaker = str(scene.get("speaker", "chiku")).lower()

    if speaker not in CHARACTERS:
        raise ValueError(
            "Invalid speaker in scene " +
            str(scene_index + 1) + ": " + speaker
        )

    background = scene.get("background", "home")
    emotion = str(scene.get("emotion", "neutral")).lower()

    duration = float(scene.get("duration", 5))
    total_frames = max(1, int(duration * FPS))

    bg = make_background(background)

    chiku_base = get_character("chiku")
    pihu_base = get_character("pihu")

    for frame_no in range(total_frames):
        t = frame_no / FPS
        frame = bg.copy()

        chiku_talking = speaker == "chiku"
        pihu_talking = speaker == "pihu"

        chiku_emotion = emotion if chiku_talking else "neutral"
        pihu_emotion = emotion if pihu_talking else "neutral"

        chiku, cb, cs = animate_character(
            chiku_base.copy(),
            t,
            0,
            chiku_emotion,
            chiku_talking
        )

        pihu, pb, ps = animate_character(
            pihu_base.copy(),
            t,
            1,
            pihu_emotion,
            pihu_talking
        )

        entrance = min(1.0, (frame_no + 1) / 10)

        chiku_x = int(35 + cs - (1 - entrance) * 110)
        pihu_x = int(585 + ps + (1 - entrance) * 110)

        chiku_y = int(790 - cb)
        pihu_y = int(790 - pb)

        shadows = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadows)

        sd.ellipse(
            (chiku_x + 45, 1430, chiku_x + 410, 1530),
            fill=(0, 0, 0, 85)
        )

        sd.ellipse(
            (pihu_x + 45, 1430, pihu_x + 410, 1530),
            fill=(0, 0, 0, 85)
        )

        shadows = shadows.filter(ImageFilter.GaussianBlur(25))
        frame.alpha_composite(shadows)

        frame.alpha_composite(chiku, (chiku_x, chiku_y))
        frame.alpha_composite(pihu, (pihu_x, pihu_y))

        draw_dialogue(frame, dialogue, speaker)

        frame = camera_effect(frame, t, scene_index)

        frame_path = os.path.join(
            FRAME_DIR,
            "frame_" + str(frame_start + frame_no).zfill(6) + ".png"
        )

        frame.convert("RGB").save(frame_path)

    return frame_start + total_frames


def main():
    print("NITISH CHIKU PIHU CARTOON RENDERER")
    print("Resolution:", WIDTH, "x", HEIGHT)
    print("FPS:", FPS, "->", FINAL_FPS)

    if not os.path.isfile(INPUT_FILE):
        raise FileNotFoundError(
            "cartoon_scenes.json missing: " + INPUT_FILE
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    scenes = data.get("scenes", data) if isinstance(data, dict) else data

    if not isinstance(scenes, list) or not scenes:
        raise ValueError("No scenes found in cartoon_scenes.json")

    for name, filename in CHARACTERS.items():
        path = os.path.join(CHAR_DIR, filename)

        if not os.path.isfile(path):
            raise FileNotFoundError(
                "Missing " + name + " image: " + path
            )

    if os.path.isdir(FRAME_DIR):
        shutil.rmtree(FRAME_DIR)

    os.makedirs(FRAME_DIR, exist_ok=True)

    frame_start = 0

    for index, scene in enumerate(scenes):
        print(
            "Rendering scene",
            index + 1,
            "of",
            len(scenes)
        )

        frame_start = render_scene(
            scene,
            index,
            frame_start
        )

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed")

    command = [
        ffmpeg,
        "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAME_DIR, "frame_%06d.png"),
        "-vf",
        "scale=1080:1920:flags=lanczos,fps=30",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        OUTPUT_FILE
    ]

    subprocess.run(command, check=True)

    print("CHIKU PIHU VIDEO CREATED")
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
