const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");
const { uploadVideo } = require("./uploader");

const ROOT = __dirname;
const PYTHON = path.join(ROOT, ".venv", "bin", "python");

const AUDIO_DIR = path.join(ROOT, "audio");
const WORK_DIR = path.join(ROOT, "work");
const VIDEO_DIR = path.join(ROOT, "videos");

const SCENES_FILE = path.join(ROOT, "cartoon_scenes.json");
const SILENT_VIDEO = path.join(WORK_DIR, "cartoon_silent.mp4");
const FINAL_VIDEO = path.join(VIDEO_DIR, "comedy_short.mp4");

// Permanent characters: Chiku and Pihu
// Chiku = Male voice
// Pihu = Female voice

const STORIES = [
  {
    title: "Chiku Ka WiFi Password",
    scenes: [
      ["chiku", "Pihu, WiFi ka password kya hai?", "home", "happy"],
      ["pihu", "Pehle apna homework complete karo!", "home", "angry"],
      ["chiku", "WiFi ke liye homework bhi zaroori hai?", "home", "neutral"],
      ["pihu", "Haan, password hai PadhaiKaro123!", "home", "happy"],
      ["chiku", "Toh main mobile data chala leta hoon!", "home", "happy"]
    ]
  },
  {
    title: "Chiku Ki Diet",
    scenes: [
      ["pihu", "Chiku, aaj se tum diet karoge!", "kitchen", "neutral"],
      ["chiku", "Theek hai, main sirf salad khaunga!", "kitchen", "happy"],
      ["pihu", "Bahut achhe, salad table par rakha hai!", "kitchen", "happy"],
      ["chiku", "Salad ke saath pizza bhi chalega?", "kitchen", "happy"],
      ["pihu", "Tumhari diet kal se shuru hogi!", "kitchen", "angry"]
    ]
  },
  {
    title: "Online Shopping Ka Chakkar",
    scenes: [
      ["pihu", "Chiku, itne saare parcel kyun aaye hain?", "home", "angry"],
      ["chiku", "Sab discount mein mile hain!", "home", "happy"],
      ["pihu", "Kitne paise kharch kiye?", "home", "neutral"],
      ["chiku", "Bas thode se... wallet se pooch lo!", "home", "happy"],
      ["pihu", "Ab tumhara pocket money bhi band!", "home", "angry"]
    ]
  },
  {
    title: "Exam Ka Result",
    scenes: [
      ["pihu", "Chiku, exam ka result aa gaya?", "home", "neutral"],
      ["chiku", "Haan, result bahut zabardast hai!", "home", "happy"],
      ["pihu", "Kitne number aaye?", "home", "neutral"],
      ["chiku", "Number kam hain, confidence full hai!", "home", "happy"],
      ["pihu", "Confidence se report card nahi badlega!", "home", "angry"]
    ]
  },
  {
    title: "Mobile Ka Jadoo",
    scenes: [
      ["pihu", "Chiku, mobile chhodo aur bahar khelo!", "garden", "angry"],
      ["chiku", "Main mobile par cricket khel raha hoon!", "garden", "happy"],
      ["pihu", "Asli cricket mein bhi batting kar lo!", "garden", "neutral"],
      ["chiku", "Asli cricket mein phone toot sakta hai!", "garden", "sad"],
      ["pihu", "Phone bachate-bachate dimaag mat bhool jaana!", "garden", "angry"]
    ]
  },
  {
    title: "Chocolate Ka Secret",
    scenes: [
      ["chiku", "Pihu, chocolate kahan chhupati ho?", "kitchen", "happy"],
      ["pihu", "Mujhe chocolate bilkul pasand nahi!", "kitchen", "neutral"],
      ["chiku", "Toh fridge mein chocolate kiski hai?", "kitchen", "happy"],
      ["pihu", "Woh mehmaan ke liye hai!", "kitchen", "angry"],
      ["chiku", "Wrapper par toh tumhara naam likha hai!", "kitchen", "happy"]
    ]
  },
  {
    title: "School Ki Chhutti",
    scenes: [
      ["chiku", "Pihu, aaj school ki chhutti hai!", "home", "happy"],
      ["pihu", "Achha, kisne bataya?", "home", "neutral"],
      ["chiku", "Maine khud decide kiya hai!", "home", "happy"],
      ["pihu", "School ko bhi bata diya?", "home", "angry"],
      ["chiku", "Nahi, woh surprise hoga!", "home", "happy"]
    ]
  },
  {
    title: "Padhai Ka Bahana",
    scenes: [
      ["pihu", "Chiku, kitab khol kar baithe ho ya padh bhi rahe ho?", "bedroom", "neutral"],
      ["chiku", "Main dimaag mein padh raha hoon!", "bedroom", "happy"],
      ["pihu", "Kitab mein kya likha hai?", "bedroom", "angry"],
      ["chiku", "Dimaag mein abhi loading chal rahi hai!", "bedroom", "happy"],
      ["pihu", "Ab tumhari loading main band karti hoon!", "bedroom", "angry"]
    ]
  }
];

function run(command, args, options = {}) {
  console.log("\nRUN:", command, args.join(" "));

  const result = spawnSync(command, args, {
    cwd: ROOT,
    encoding: "utf8",
    stdio: "inherit",
    ...options
  });

  if (result.error) {
    throw result.error;
  }

  if (result.status !== 0) {
    throw new Error(
      command + " failed with exit code " + result.status
    );
  }
}

function getIndiaSlot() {
  const now = new Date();

  const indiaDate = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit"
  }).format(now);

  const hour = Number(
    new Intl.DateTimeFormat("en-IN", {
      timeZone: "Asia/Kolkata",
      hour: "2-digit",
      hourCycle: "h23"
    }).format(now)
  );

  return {
    date: indiaDate,
    slot: hour < 14 ? "MORNING" : "EVENING"
  };
}

function getStory() {
  const { date, slot } = getIndiaSlot();

  const dayNumber = Math.floor(
    new Date(date + "T00:00:00Z").getTime() / 86400000
  );

  const offset = slot === "EVENING" ? 1 : 0;
  const index = (dayNumber * 2 + offset) % STORIES.length;

  return {
    story: STORIES[index],
    slot,
    date
  };
}

function getDuration(filePath) {
  const result = spawnSync(
    "ffprobe",
    [
      "-v", "error",
      "-show_entries", "format=duration",
      "-of", "default=noprint_wrappers=1:nokey=1",
      filePath
    ],
    { encoding: "utf8" }
  );

  if (result.status !== 0) {
    throw new Error("Could not read audio duration: " + filePath);
  }

  const duration = Number(result.stdout.trim());

  if (!Number.isFinite(duration) || duration <= 0) {
    throw new Error("Invalid audio duration: " + filePath);
  }

  return duration;
}

async function generateAudio(scenes) {
  const audioSegments = [];

  for (let i = 0; i < scenes.length; i++) {
    const scene = scenes[i];

    // Chiku = Male Hindi voice
    // Pihu = Female Hindi voice
    const voice =
      scene.speaker === "chiku"
        ? "hi-IN-MadhurNeural"
        : "hi-IN-SwaraNeural";

    const rawAudio = path.join(
      AUDIO_DIR,
      "scene_" + String(i + 1).padStart(2, "0") + ".mp3"
    );

    const segmentAudio = path.join(
      WORK_DIR,
      "segment_" + String(i + 1).padStart(2, "0") + ".m4a"
    );

    run(PYTHON, [
      "-m", "edge_tts",
      "--voice", voice,
      "--text", scene.dialogue,
      "--write-media", rawAudio
    ]);

    const voiceDuration = getDuration(rawAudio);
    scene.duration = Math.max(4.5, voiceDuration + 0.7);

    run("ffmpeg", [
      "-y",
      "-i", rawAudio,
      "-af", "apad,atrim=duration=" + scene.duration,
      "-ar", "44100",
      "-ac", "2",
      "-c:a", "aac",
      segmentAudio
    ]);

    audioSegments.push(segmentAudio);
  }

  return audioSegments;
}

function combineAudio(audioSegments) {
  const listFile = path.join(WORK_DIR, "audio_list.txt");

  const listContent = audioSegments
    .map(file => {
      const safe = file.replace(/\\/g, "/").replace(/'/g, "'\\''");
      return "file '" + safe + "'";
    })
    .join("\n");

  fs.writeFileSync(listFile, listContent, "utf8");

  const outputAudio = path.join(WORK_DIR, "combined_audio.m4a");

  run("ffmpeg", [
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", listFile,
    "-c", "copy",
    outputAudio
  ]);

  return outputAudio;
}

async function main() {
  console.log("====================================");
  console.log("NITISH CHIKU PIHU CARTOON AUTOMATION");
  console.log("====================================");

  for (const dir of [AUDIO_DIR, WORK_DIR, VIDEO_DIR]) {
    fs.mkdirSync(dir, { recursive: true });
  }

  if (!fs.existsSync(PYTHON)) {
    throw new Error("Python virtual environment missing: " + PYTHON);
  }

  const selected = getStory();
  const story = selected.story;

  console.log("Date:", selected.date);
  console.log("Slot:", selected.slot);
  console.log("Story:", story.title);

  const scenes = story.scenes.map(item => ({
    speaker: item[0],
    dialogue: item[1],
    background: item[2],
    emotion: item[3],
    duration: 5
  }));

  // Prepare Chiku and Pihu reference character assets
  run(PYTHON, [
    path.join(ROOT, "character_generator.py")
  ]);

  // Generate separate Hindi dialogue voices
  const audioSegments = await generateAudio(scenes);

  // Save scenes for the renderer
  fs.writeFileSync(
    SCENES_FILE,
    JSON.stringify({ scenes }, null, 2),
    "utf8"
  );

  // Render cartoon video
  run(PYTHON, [
    path.join(ROOT, "cartoon_renderer.py")
  ]);

  if (!fs.existsSync(SILENT_VIDEO)) {
    throw new Error("Cartoon renderer did not create its video.");
  }

  // Combine character dialogue audio
  const combinedAudio = combineAudio(audioSegments);

  // Combine video and audio
  run("ffmpeg", [
    "-y",
    "-i", SILENT_VIDEO,
    "-i", combinedAudio,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    "-movflags", "+faststart",
    FINAL_VIDEO
  ]);

  if (!fs.existsSync(FINAL_VIDEO)) {
    throw new Error("Final video was not created.");
  }

  const stats = fs.statSync(FINAL_VIDEO);

  if (stats.size < 100000) {
    throw new Error("Final video file is unexpectedly small.");
  }

  console.log("Final video:", FINAL_VIDEO);
  console.log("File size:", stats.size);

  const title =
    "Chiku Pihu Comedy 😂 | " +
    story.title +
    " | Hindi Cartoon #Shorts";

  const description =
    "Chiku aur Pihu ki mazedaar Hindi cartoon comedy! 😂\n\n" +
    "Aise hi funny cartoon videos ke liye channel subscribe karein.\n\n" +
    "#Shorts #ChikuPihu #HindiComedy #CartoonComedy";

  const tags = [
    "Chiku Pihu",
    "Hindi comedy",
    "cartoon comedy",
    "Hindi cartoon",
    "funny shorts",
    "Indian comedy",
    "kids comedy",
    "shorts"
  ];

  console.log("Uploading to YouTube...");

  // Existing OAuth and upload system remains unchanged
  await uploadVideo(
    FINAL_VIDEO,
    title,
    description,
    tags
  );

  console.log("====================================");
  console.log("CHIKU PIHU SHORT UPLOAD COMPLETED");
  console.log("====================================");
}

main().catch(error => {
  console.error("AUTOMATION FAILED:");
  console.error(error);
  process.exit(1);
});
