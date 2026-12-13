import os
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(ROOT, "real_baby_work")
os.makedirs(WORK, exist_ok=True)

ASSETS = {
    "baby_video.mp4": "https://v3b.fal.media/files/b/0ab63221/TPxL2VVvRh07skdtxRRuv_video.mp4",
    "baby_voice.mp3": "https://v3b.fal.media/files/b/0ab63237/mJAw4XDau0OQCrkltQ17P_output.mp3",
    "mummy_voice.mp3": "https://v3b.fal.media/files/b/0ab63239/XlBTK8HuAgwA2s5unbunk_output.mp3",
}

def run(command):
    print("\nRUN:", " ".join(command))
    subprocess.run(command, check=True)

print("Downloading Baby video and Hindi voices...")

for filename, url in ASSETS.items():
    destination = os.path.join(WORK, filename)

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        with open(destination, "wb") as file:
            file.write(response.read())

    if os.path.getsize(destination) < 1000:
        raise RuntimeError("Download failed: " + filename)

    print("Downloaded:", filename)

video = os.path.join(WORK, "baby_video.mp4")
baby = os.path.join(WORK, "baby_voice.mp3")
mummy = os.path.join(WORK, "mummy_voice.mp3")
audio = os.path.join(WORK, "combined_hindi_voice.m4a")

final = os.path.join(
    ROOT,
    "real_baby_comedy_short.mp4"
)

print("\nJoining Baby and Mummy voices...")

run([
    "ffmpeg", "-y",
    "-i", baby,
    "-i", mummy,
    "-filter_complex",
    "[0:a]aresample=44100,"
    "aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
    "[1:a]aresample=44100,"
    "aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
    "[a0][a1]concat=n=2:v=0:a=1[a]",
    "-map", "[a]",
    "-c:a", "aac",
    "-b:a", "128k",
    audio
])

print("\nAdding Hindi voices to Baby video...")

run([
    "ffmpeg", "-y",
    "-stream_loop", "-1",
    "-i", video,
    "-i", audio,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "22",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    "-movflags", "+faststart",
    final
])

if not os.path.exists(final):
    raise RuntimeError("Final video was not created!")

if os.path.getsize(final) < 100000:
    raise RuntimeError("Final video file is too small!")

print("\n================================")
print("REAL BABY COMEDY VIDEO READY!")
print("File:", final)
print("Size:", os.path.getsize(final), "bytes")
print("================================")
