const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");
const { uploadVideo } = require("./uploader");

const ROOT = __dirname;
const VIDEOS = path.join(ROOT, "videos");
const WORK = path.join(ROOT, "work");
const FONT = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf";

const WIDTH = 1080;
const HEIGHT = 1920;
const FPS = 30;

const STORIES = [
  {
    topic: "मोबाइल का बहाना",
    scenes: [
      ["मम्मी: बेटा, मोबाइल रखकर पढ़ाई करो!", "बेटा: मम्मी, मोबाइल से ही तो पढ़ रहा हूँ!"],
      ["मम्मी: मोबाइल में क्या पढ़ रहे हो?", "बेटा: बैटरी कितनी बची है, वही देख रहा हूँ!"],
      ["मम्मी: किताब खोलो अभी!", "बेटा: मम्मी, किताब की बैटरी खत्म हो गई!"],
      ["मम्मी: किताब में बैटरी नहीं होती!", "बेटा: इसीलिए तो वो कभी चार्ज नहीं होती!"],
      ["मम्मी: बहुत हो गया, अब पढ़ने बैठो!", "बेटा: जी मम्मी, मोबाइल को भी छुट्टी दे दी!"]
    ]
  },
  {
    topic: "होमवर्क की चालाकी",
    scenes: [
      ["मम्मी: बेटा, होमवर्क पूरा हुआ?", "बेटा: जी मम्मी, बस आखिरी काम बाकी है!"],
      ["मम्मी: कौन सा काम?", "बेटा: कॉपी खोलने का काम!"],
      ["मम्मी: सुबह से क्या कर रहे थे?", "बेटा: होमवर्क करने की तैयारी!"],
      ["मम्मी: और तैयारी कब खत्म होगी?", "बेटा: जैसे ही आप पूछना बंद करोगी!"],
      ["मम्मी: अब चुपचाप पढ़ाई करो!", "बेटा: जी, अब मेरी बोलती बंद!"]
    ]
  },
  {
    topic: "रसोई का समोसा",
    scenes: [
      ["मम्मी: प्लेट में रखे समोसे किसने खाए?", "बेटा: मुझे क्या पता मम्मी!"],
      ["मम्मी: तुम्हारे मुँह पर चटनी लगी है!", "बेटा: ये तो नया फेस पैक है!"],
      ["मम्मी: सच-सच बताओ!", "बेटा: मम्मी, समोसा बहुत अकेला था!"],
      ["मम्मी: इसलिए सारे खा गए?", "बेटा: जी, उसकी कंपनी कर रहा था!"],
      ["मम्मी: अब खाना नहीं मिलेगा!", "बेटा: तो क्या समोसे का श्राद्ध करूँ?"]
    ]
  },
  {
    topic: "सुबह उठने का ड्रामा",
    scenes: [
      ["मम्मी: बेटा, उठ जाओ सुबह हो गई!", "बेटा: मम्मी, पाँच मिनट और!"],
      ["मम्मी: पाँच मिनट से एक घंटा हो गया!", "बेटा: मेरी नींद में नेटवर्क की समस्या है!"],
      ["मम्मी: स्कूल नहीं जाना क्या?", "बेटा: आज स्कूल को मेरी याद आने दो!"],
      ["मम्मी: जल्दी तैयार हो जाओ!", "बेटा: मम्मी, मेरा तकिया मुझे जाने नहीं दे रहा!"],
      ["मम्मी: उठो वरना पानी डाल दूँगी!", "बेटा: मम्मी, अब तो नींद भी भाग गई!"]
    ]
  },
  {
    topic: "ऑनलाइन शॉपिंग",
    scenes: [
      ["मम्मी: फिर ऑनलाइन सामान मँगाया?", "बेटा: मम्मी, बहुत जरूरी था!"],
      ["मम्मी: डिब्बे में क्या है?", "बेटा: मेरे भविष्य की खुशियाँ!"],
      ["मम्मी: खोलकर दिखाओ!", "बेटा: मम्मी, पहले इसकी फोटो ले लूँ!"],
      ["मम्मी: ये छोटा सा खिलौना?", "बेटा: विज्ञापन में तो बहुत बड़ा था!"],
      ["मम्मी: पैसे बर्बाद कर दिए!", "बेटा: मम्मी, अनुभव भी तो मिला!"]
    ]
  },
  {
    topic: "परीक्षा का डर",
    scenes: [
      ["मम्मी: बेटा, परीक्षा की तैयारी कैसी है?", "बेटा: मम्मी, पूरी तैयारी है!"],
      ["मम्मी: अच्छा, पहला सवाल बताओ!", "बेटा: पहले आसान वाला पूछो!"],
      ["मम्मी: दो और दो कितने होते हैं?", "बेटा: ये किस विषय का सवाल है?"],
      ["मम्मी: गणित का!", "बेटा: मम्मी, गणित से मेरी दुश्मनी है!"],
      ["मम्मी: अब पढ़ना शुरू करो!", "बेटा: जी, आज से गणित मेरा दोस्त!"]
    ]
  },
  {
    topic: "मेहमान और मिठाई",
    scenes: [
      ["मम्मी: मेहमान आने वाले हैं, मिठाई मत खाना!", "बेटा: जी मम्मी, बिल्कुल नहीं!"],
      ["मम्मी: डिब्बा खाली कैसे हो गया?", "बेटा: शायद मिठाई घूमने चली गई!"],
      ["मम्मी: तुम्हारे हाथ में क्या है?", "बेटा: मम्मी, ये तो सबूत है!"],
      ["मम्मी: सबूत तुम्हारे खिलाफ है!", "बेटा: मम्मी, मैं तो जाँच कर रहा था!"],
      ["मम्मी: अब मेहमानों को क्या दूँ?", "बेटा: मम्मी, मेरी मुस्कान दे दो!"]
    ]
  },
  {
    topic: "रिमोट की लड़ाई",
    scenes: [
      ["मम्मी: टीवी का रिमोट कहाँ है?", "बेटा: मुझे नहीं पता मम्मी!"],
      ["मम्मी: तुम्हारे हाथ में क्या है?", "बेटा: ये तो मेरा खिलौना है!"],
      ["मम्मी: चैनल बदलो!", "बेटा: मम्मी, रिमोट आज छुट्टी पर है!"],
      ["मम्मी: मुझे बेवकूफ मत बनाओ!", "बेटा: मम्मी, मैं तो टेक्निकल बात कर रहा हूँ!"],
      ["मम्मी: अब टीवी बंद!", "बेटा: मम्मी, रिमोट की नौकरी चली गई!"]
    ]
  },
  {
    topic: "पैसों की बचत",
    scenes: [
      ["मम्मी: जेब खर्च कहाँ खर्च किया?", "बेटा: मम्मी, बचत कर रहा हूँ!"],
      ["मम्मी: जेब तो खाली है!", "बेटा: बचत बैंक में जमा है!"],
      ["मम्मी: कौन सा बैंक?", "बेटा: मेरे दोस्त की जेब!"],
      ["मम्मी: पैसे वापस लाओ!", "बेटा: मम्मी, बैंक अभी बंद है!"],
      ["मम्मी: कल से जेब खर्च बंद!", "बेटा: मम्मी, अर्थव्यवस्था हिल गई!"]
    ]
  },
  {
    topic: "कमरे की सफाई",
    scenes: [
      ["मम्मी: अपना कमरा साफ करो!", "बेटा: मम्मी, कमरा तो साफ है!"],
      ["मम्मी: ये कपड़े जमीन पर क्यों हैं?", "बेटा: ये कपड़े आराम कर रहे हैं!"],
      ["मम्मी: किताबें बिखरी क्यों हैं?", "बेटा: ज्ञान चारों तरफ फैला है!"],
      ["मम्मी: अब मजाक बंद करो!", "बेटा: जी, सफाई अभियान शुरू!"],
      ["मम्मी: पाँच मिनट में कमरा साफ चाहिए!", "बेटा: मम्मी, झाड़ू को बुलाता हूँ!"]
    ]
  },
  {
    topic: "जिम जाने का वादा",
    scenes: [
      ["मम्मी: जिम जाना शुरू किया?", "बेटा: जी मम्मी, कल से!"],
      ["मम्मी: कल भी यही कहा था!", "बेटा: मम्मी, कल बहुत व्यस्त था!"],
      ["मम्मी: आज जाओगे?", "बेटा: आज शरीर को आराम चाहिए!"],
      ["मम्मी: बिना मेहनत फिट कैसे बनोगे?", "बेटा: मम्मी, सपने में दौड़ता हूँ!"],
      ["मम्मी: अब जूते पहनो!", "बेटा: मम्मी, आज तो सच में फँस गया!"]
    ]
  },
  {
    topic: "फोन की बैटरी",
    scenes: [
      ["मम्मी: फोन में क्या देख रहे हो?", "बेटा: बैटरी सिर्फ एक प्रतिशत है!"],
      ["मम्मी: चार्जर लगाओ!", "बेटा: मम्मी, चार्जर गायब है!"],
      ["मम्मी: अभी तो मेरे पास था!", "बेटा: शायद वो भी छुट्टी पर चला गया!"],
      ["मम्मी: फोन बंद कर दो!", "बेटा: मम्मी, आखिरी वीडियो बाकी है!"],
      ["मम्मी: बस अब फोन दो!", "बेटा: मम्मी, बैटरी से पहले मेरी उम्मीद खत्म!"]
    ]
  }
];

function ensureFolders() {
  for (const folder of [VIDEOS, WORK]) {
    fs.mkdirSync(folder, { recursive: true });
  }
}

function run(command, args, options = {}) {
  const result = spawnSync(command, args, {
    cwd: ROOT,
    encoding: "utf8",
    stdio: options.stdio || "pipe",
    maxBuffer: 20 * 1024 * 1024
  });

  if (result.error) throw result.error;

  if (result.status !== 0) {
    const message = result.stderr || result.stdout || "Command failed";
    throw new Error(String(message).slice(-4000));
  }

  return result.stdout || "";
}

function capture(command, args) {
  const result = spawnSync(command, args, {
    cwd: ROOT,
    encoding: "utf8",
    stdio: ["ignore", "pipe", "pipe"]
  });

  if (result.status !== 0) return "";
  return (result.stdout || "").trim();
}

function writeText(file, content) {
  fs.writeFileSync(file, content, "utf8");
}

function getIndiaDate() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    hourCycle: "h23"
  }).formatToParts(new Date());

  const get = key => parts.find(p => p.type === key).value;

  return {
    year: Number(get("year")),
    month: Number(get("month")),
    day: Number(get("day")),
    hour: Number(get("hour")),
    key: get("year") + get("month") + get("day")
  };
}

function makeStory() {
  const date = getIndiaDate();

  const dayNumber = Math.floor(
    Date.UTC(date.year, date.month - 1, date.day) / 86400000
  );

  const slot = date.hour < 14 ? "MORNING" : "EVENING";

  // Morning and evening deliberately select different stories.
  const storyIndex = (dayNumber * 2 + (slot === "EVENING" ? 1 : 0)) % STORIES.length;

  const story = STORIES[storyIndex];

  console.log("India date:", date.key);
  console.log("Upload slot:", slot);
  console.log("Selected story:", story.topic);

  return {
    ...story,
    slot,
    dateKey: date.key,
    title: story.topic + " 😂 | Mummy Beta Hindi Cartoon Comedy"
  };
}

function cleanDialogue(line) {
  return String(line)
    .replace(/^मम्मी\s*:\s*/u, "")
    .replace(/^बेटा\s*:\s*/u, "")
    .replace(/["']/g, "")
    .trim();
}

function getSpeaker(line) {
  return String(line).startsWith("मम्मी:") ? "mummy" : "beta";
}

function getVoice(speaker) {
  return speaker === "mummy"
    ? "hi-IN-SwaraNeural"
    : "hi-IN-MadhurNeural";
}

function makeVoice(line, outputFile, speaker) {
  const text = cleanDialogue(line);
  const voice = getVoice(speaker);

  console.log("Creating voice:", speaker, text);

  const edge = spawnSync("python", [
    "-m",
    "edge_tts",
    "--voice",
    voice,
    "--text",
    text,
    "--write-media",
    outputFile
  ], {
    cwd: ROOT,
    encoding: "utf8",
    stdio: "pipe",
    maxBuffer: 10 * 1024 * 1024
  });

  if (!edge.error && edge.status === 0 && fs.existsSync(outputFile)) {
    return;
  }

  console.log("Edge TTS unavailable. Trying espeak-ng fallback.");

  const wavFile = outputFile.replace(/\.mp3$/i, ".wav");

  const fallbackVoice = speaker === "mummy" ? "hi" : "hi";

  run("espeak-ng", [
    "-v", fallbackVoice,
    "-s", speaker === "mummy" ? "145" : "165",
    "-w", wavFile,
    text
  ]);

  run("ffmpeg", [
    "-y",
    "-i", wavFile,
    "-ar", "44100",
    "-ac", "2",
    "-codec:a", "libmp3lame",
    "-b:a", "128k",
    outputFile
  ]);

  if (fs.existsSync(wavFile)) fs.unlinkSync(wavFile);
}

function getDuration(file) {
  const output = capture("ffprobe", [
    "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    file
  ]);

  const duration = Number(output);
  if (!Number.isFinite(duration) || duration <= 0) {
    throw new Error("Audio duration could not be read: " + file);
  }

  return duration;
}

function wrapHindi(text, maxChars = 25) {
  const words = String(text).split(/\s+/);
  const lines = [];
  let current = "";

  for (const word of words) {
    const next = current ? current + " " + word : word;

    if (next.length > maxChars && current) {
      lines.push(current);
      current = word;
    } else {
      current = next;
    }
  }

  if (current) lines.push(current);
  return lines.join("\n");
}

function makeCharacterFilters() {
  const filters = [];

  // Mummy: purple dress, round-style head made from simple shapes.
  filters.push(
    "drawbox=x='170':y='650+8*sin(2*PI*t)':w=270:h=300:color=#9b59b6:t=fill",
    "drawbox=x='205':y='535+8*sin(2*PI*t)':w=200:h=180:color=#f2c6a0:t=fill",
    "drawbox=x='245':y='590+8*sin(2*PI*t)':w=18:h=18:color=black:t=fill",
    "drawbox=x='345':y='590+8*sin(2*PI*t)':w=18:h=18:color=black:t=fill",
    "drawbox=x='285':y='650+8*sin(2*PI*t)':w=65:h=12:color=#8b0000:t=fill",
    "drawbox=x='115':y='730+8*sin(2*PI*t)':w=65:h=35:color=#f2c6a0:t=fill",
    "drawbox=x='430':y='730+8*sin(2*PI*t)':w=65:h=35:color=#f2c6a0:t=fill"
  );

  // Beta: blue shirt and light face.
  filters.push(
    "drawbox=x='650':y='680+10*sin(2*PI*t+1)':w=250:h=270:color=#3498db:t=fill",
    "drawbox=x='680':y='550+10*sin(2*PI*t+1)':w=190:h=165:color=#f2c6a0:t=fill",
    "drawbox=x='715':y='600+10*sin(2*PI*t+1)':w=16:h=16:color=black:t=fill",
    "drawbox=x='815':y='600+10*sin(2*PI*t+1)':w=16:h=16:color=black:t=fill",
    "drawbox=x='755':y='655+10*sin(2*PI*t+1)':w=65:h=12:color=#8b0000:t=fill",
    "drawbox=x='590':y='755+10*sin(2*PI*t+1)':w=65:h=35:color=#f2c6a0:t=fill",
    "drawbox=x='900':y='755+10*sin(2*PI*t+1)':w=65:h=35:color=#f2c6a0:t=fill"
  );

  // Simple mouth movement while the scene plays.
  filters.push(
    "drawbox=x=285:y=650:w=65:h=16:color=#8b0000:t=fill:enable='lt(mod(t,0.5),0.25)'",
    "drawbox=x=755:y=655:w=65:h=16:color=#8b0000:t=fill:enable='lt(mod(t+0.25,0.5),0.25)'"
  );

  return filters;
}

function makeSceneVideo(scene, index, story, audioFile) {
  const sceneDir = path.join(WORK, "scenes");
  fs.mkdirSync(sceneDir, { recursive: true });

  const captionFile = path.join(sceneDir, "caption_" + index + ".txt");
  const caption = scene.map(line => wrapHindi(line)).join("\n\n");
  writeText(captionFile, caption);

  const audioDuration = getDuration(audioFile);
  const duration = Math.max(3.5, audioDuration + 0.25);

  const background = index % 2 === 0 ? "#17233b" : "#26364a";

  const filters = [
    "drawbox=x=0:y=0:w=1080:h=1920:color=" + background + ":t=fill",
    "drawbox=x=0:y=0:w=1080:h=170:color=#101820@0.9:t=fill",
    "drawbox=x=0:y=1570:w=1080:h=350:color=#101820@0.8:t=fill",
    ...makeCharacterFilters(),
    "drawtext=fontfile=" + FONT +
      ":text='मम्मी और बेटा 😂':fontcolor=yellow:fontsize=58" +
      ":x=(w-text_w)/2:y=75",
    "drawtext=fontfile=" + FONT +
      ":textfile=" + captionFile +
      ":fontcolor=white:fontsize=43:line_spacing=18" +
      ":box=1:boxcolor=black@0.75:boxborderw=25" +
      ":x=(w-text_w)/2:y=1350"
  ].join(",");

  const output = path.join(sceneDir, "scene_" + index + ".mp4");

  run("ffmpeg", [
    "-y",
    "-f", "lavfi",
    "-i", "color=c=black:s=" + WIDTH + "x" + HEIGHT + ":r=" + FPS,
    "-i", audioFile,
    "-t", String(duration),
    "-vf", filters,
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-pix_fmt", "yuv420p",
    "-r", String(FPS),
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    "-movflags", "+faststart",
    output
  ]);

  return output;
}

function joinScenes(sceneFiles, outputFile) {
  const listFile = path.join(WORK, "scene_list.txt");

  const content = sceneFiles
    .map(file => "file '" + file.replace(/'/g, "'\\''") + "'")
    .join("\n");

  writeText(listFile, content);

  run("ffmpeg", [
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", listFile,
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-movflags", "+faststart",
    outputFile
  ]);
}

async function main() {
  ensureFolders();

  console.log("==================================");
  console.log("MUMMY BETA SHORTS AUTOMATION START");
  console.log("==================================");

  if (!fs.existsSync(FONT)) {
    throw new Error("Hindi font not found: " + FONT);
  }

  const story = makeStory();

  const sceneFiles = [];
  const sceneDir = path.join(WORK, "scenes");
  fs.mkdirSync(sceneDir, { recursive: true });

  for (let i = 0; i < story.scenes.length; i++) {
    console.log("\nCreating scene", i + 1, "of", story.scenes.length);

    const scene = story.scenes[i];
    const audioFiles = [];

    for (let j = 0; j < scene.length; j++) {
      const speaker = getSpeaker(scene[j]);
      const voiceFile = path.join(
        sceneDir,
        "voice_" + i + "_" + j + ".mp3"
      );

      makeVoice(scene[j], voiceFile, speaker);
      audioFiles.push(voiceFile);
    }

    const audioList = path.join(sceneDir, "audio_list_" + i + ".txt");
    writeText(
      audioList,
      audioFiles.map(file => "file '" + file + "'").join("\n")
    );

    const combinedAudio = path.join(sceneDir, "audio_" + i + ".mp3");

    run("ffmpeg", [
      "-y",
      "-f", "concat",
      "-safe", "0",
      "-i", audioList,
      "-ar", "44100",
      "-ac", "2",
      "-codec:a", "libmp3lame",
      "-b:a", "128k",
      combinedAudio
    ]);

    const sceneVideo = makeSceneVideo(
      scene,
      i + 1,
      story,
      combinedAudio
    );

    sceneFiles.push(sceneVideo);
  }

  const outputFile = path.join(VIDEOS, "comedy_short.mp4");

  joinScenes(sceneFiles, outputFile);

  if (!fs.existsSync(outputFile) || fs.statSync(outputFile).size < 100000) {
    throw new Error("Final video is missing or too small. Upload cancelled.");
  }

  const description =
    "मम्मी और बेटे की मजेदार हिंदी कॉमेडी 😂\n\n" +
    "ऐसी ही मजेदार कहानियों के लिए चैनल को Subscribe करें।\n\n" +
    "#HindiComedy #MummyBeta #CartoonComedy #FunnyShorts #Shorts";

  const tags = [
    "Hindi Comedy",
    "Mummy Beta",
    "Cartoon Comedy",
    "Hindi Funny Video",
    "Comedy Shorts",
    "Family Comedy",
    "Funny Shorts"
  ];

  console.log("\nFinal video created:", outputFile);
  console.log("Uploading to YouTube...");

  await uploadVideo(
    outputFile,
    story.title,
    description,
    tags
  );

  console.log("\nUPLOAD PROCESS FINISHED");
}

main().catch(error => {
  console.error("\nAUTOMATION FAILED:");
  console.error(error && error.stack ? error.stack : error);
  process.exitCode = 1;
});
