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

const STORIES = [
  {
    title: "Mummy Ka WiFi Password",
    scenes: [
      ["mummy", "Beta, WiFi ka password kya hai?", "home", "neutral"],
      ["beta", "Mummy, pehle homework complete karo!", "home", "happy"],
      ["mummy", "WiFi chalane ke liye homework zaroori hai?", "home", "angry"],
      ["beta", "Haan mummy, password hai PadhaiKaro123!", "home", "happy"],
      ["mummy", "Achha! Toh tumhara mobile aaj se band!", "home", "angry"]
    ]
  },
  {
    title: "Beta Ki Diet",
    scenes: [
      ["mummy", "Beta, aaj se tum diet karoge!", "kitchen", "neutral"],
      ["beta", "Theek hai mummy, main sirf salad khaunga!", "kitchen", "happy"],
      ["mummy", "Bahut achhe! Salad table par rakha hai.", "kitchen", "happy"],
      ["beta", "Mummy, salad ke saath pizza bhi chalega?", "kitchen", "neutral"],
      ["mummy", "Tumhari diet kal se shuru hogi!", "kitchen", "angry"]
    ]
  },
  {
    title: "Online Shopping",
    scenes: [
      ["mummy", "Beta, ghar mein itne parcel kyun aaye?", "home", "angry"],
      ["beta", "Mummy, sab discount mein mile hain!", "home", "happy"],
      ["mummy", "Kitne rupaye kharch kiye?", "home", "neutral"],
      ["beta", "Bas mummy, thode se paise!", "home", "happy"],
      ["mummy", "Achha, ab tumhare pocket money par discount!", "home", "angry"]
    ]
  },
  {
    title: "Exam Ka Result",
    scenes: [
      ["mummy", "Beta, exam ka result aa gaya?", "home", "neutral"],
      ["beta", "Haan mummy, result bahut zabardast hai!", "home", "happy"],
      ["mummy", "Kitne number aaye?", "home", "neutral"],
      ["beta", "Mummy, number toh kam hain, lekin confidence full hai!", "home", "happy"],
      ["mummy", "Confidence se ghar ka bill nahi bharega!", "home", "angry"]
    ]
  },
  {
    title: "Mobile Ka Jadoo",
    scenes: [
      ["mummy", "Beta, mobile chhodo aur bahar khelo!", "garden", "angry"],
      ["beta", "Mummy, main mobile par hi cricket khel raha hoon!", "garden", "happy"],
      ["mummy", "Asli cricket mein bhi batting kar lo!", "garden", "neutral"],
      ["beta", "Mummy, asli cricket mein phone toot sakta hai!", "garden", "sad"],
      ["mummy", "Aur tumhara dimaag bhi phone ke saath hi hai!", "garden", "angry"]
    ]
  },
  {
    title: "Mummy Ka Birthday",
    scenes: [
      ["mummy", "Beta, aaj mera birthday hai!", "home", "happy"],
      ["beta", "Happy birthday mummy! Gift kya chahiye?", "home", "happy"],
      ["mummy", "Bas tum roz padhai kar liya karo!", "home", "happy"],
      ["beta", "Mummy, kuch aur maang lo!", "home", "sad"],
      ["mummy", "Nahi, mujhe sabse mehenga gift wahi chahiye!", "home", "happy"]
    ]
  },
  {
    title: "Subah Ki Neend",
    scenes: [
      ["mummy", "Beta, subah ho gayi! Uth jao!", "bedroom", "angry"],
      ["beta", "Mummy, bas paanch minute aur!", "bedroom", "sad"],
      ["mummy", "Kal bhi paanch minute bole the!", "bedroom", "angry"],
      ["beta", "Mummy, kal ke paanch minute abhi poore nahi hue!", "bedroom", "happy"],
      ["mummy", "Utho warna alarm tumhare kaan ke paas bajaungi!", "bedroom", "angry"]
    ]
  },
  {
    title: "Mummy Ka Secret",
    scenes: [
      ["beta", "Mummy, aap chocolate kahan chhupati ho?", "kitchen", "happy"],
      ["mummy", "Mujhe chocolate bilkul pasand nahi!", "kitchen", "neutral"],
      ["beta", "Toh fridge mein chocolate kiski hai?", "kitchen", "happy"],
      ["mummy", "Woh mehmaan ke liye hai!", "kitchen", "angry"],
      ["beta", "Mummy, wrapper par aapka naam likha hai!", "kitchen", "happy"]
    ]
  },
  {
    title: "School Ki Chhutti",
    scenes: [
      ["beta", "Mummy, aaj school ki chhutti hai!", "home", "happy"],
      ["mummy", "Achha, kisne bataya?", "home", "neutral"],
      ["beta", "Maine khud decide kiya hai!", "home", "happy"],
      ["mummy", "School ko bhi bata diya?", "home", "angry"],
      ["beta", "Nahi mummy, woh surprise hoga!", "home", "happy"]
    ]
  },
  {
    title: "Sabzi Ka Bahana",
    scenes: [
      ["mummy", "Beta, bazaar se sabzi le aao!", "street", "neutral"],
      ["beta", "Mummy, main online order kar deta hoon!", "street", "happy"],
      ["mummy", "Paise bachane hain, online nahi mangwana!", "street", "angry"],
      ["beta", "Toh mummy, main sabzi ki photo le aata hoon!", "street", "happy"],
      ["mummy", "Photo se sabzi nahi banegi!", "street", "angry"]
    ]
  },
  {
    title: "Papa Ka Phone",
    scenes: [
      ["mummy", "Beta, Papa ka phone kyun chala rahe ho?", "home", "neutral"],
      ["beta", "Mummy, Papa ne hi diya hai!", "home", "happy"],
      ["mummy", "Kisliye diya hai?", "home", "angry"],
      ["beta", "Unhone kaha tha mummy ko phone mat dena!", "home", "happy"],
      ["mummy", "Achha! Aaj Papa se hi baat karti hoon!", "home", "angry"]
    ]
  },
  {
    title: "Padhai Ka Bahana",
    scenes: [
      ["mummy", "Beta, kitab khol kar baithe ho ya padh bhi rahe ho?", "bedroom", "neutral"],
      ["beta", "Mummy, main dimaag mein padh raha hoon!", "bedroom", "happy"],
      ["mummy", "Kitab mein kya likha hai?", "bedroom", "angry"],
      ["beta", "Mummy, dimaag mein abhi loading chal rahi hai!", "bedroom", "happy"],
      ["mummy", "Ab tumhari loading main band karti hoon!", "bedroom", "angry"]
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

  const index =
    (dayNumber * 2 + offset) % STORIES.length;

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

    const voice =
      scene.speaker === "mummy"
        ? "hi-IN-SwaraNeural"
        : "hi-IN-MadhurNeural";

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
  console.log("NITISH CARTOON SHORT AUTOMATION");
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

  // Generate consistent character PNG images
  run(PYTHON, [
    path.join(ROOT, "character_generator.py")
  ]);

  // Generate Hindi voice for every scene
  const audioSegments = await generateAudio(scenes);

  // Renderer uses scene durations to create matching animation
  fs.writeFileSync(
    SCENES_FILE,
    JSON.stringify({ scenes }, null, 2),
    "utf8"
  );

  // Create silent cartoon animation
  run(PYTHON, [
    path.join(ROOT, "cartoon_renderer.py")
  ]);

  if (!fs.existsSync(SILENT_VIDEO)) {
    throw new Error("Cartoon renderer did not create its video.");
  }

  // Join all Hindi dialogue audio
  const combinedAudio = combineAudio(audioSegments);

  // Combine cartoon video and Hindi audio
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
    "Mummy Beta Comedy 😂 | " +
    story.title +
    " | Hindi Cartoon #Shorts";

  const description =
    "Mummy aur Beta ki mazedaar Hindi cartoon comedy! 😂\n\n" +
    "Aise hi funny cartoon videos ke liye channel subscribe karein.\n\n" +
    "#Shorts #HindiComedy #MummyBeta #CartoonComedy";

  const tags = [
    "Hindi comedy",
    "Mummy Beta",
    "cartoon comedy",
    "Hindi cartoon",
    "funny shorts",
    "Indian comedy",
    "family comedy",
    "shorts"
  ];

  console.log("Uploading to YouTube...");

  await uploadVideo(
    FINAL_VIDEO,
    title,
    description,
    tags
  );

  console.log("====================================");
  console.log("CARTOON SHORT UPLOAD COMPLETED");
  console.log("====================================");
}

main().catch(error => {
  console.error("AUTOMATION FAILED:");
  console.error(error);
  process.exit(1);
});
