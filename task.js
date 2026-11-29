const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");
const { uploadVideo } = require("./uploader");

const ROOT = __dirname;
const VIDEOS = path.join(ROOT, "videos");
const WORK = path.join(ROOT, "work");

const FONT = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf";

const STORIES = [
  {
    title: "मम्मी और मोबाइल 😂 | Hindi Cartoon Comedy",
    scenes: [
      ["मम्मी: फोन बंद करो!", "बेटा: बस एक मिनट मम्मी!"],
      ["मम्मी: एक मिनट कब से एक घंटा हो गया?", "बेटा: फोन की घड़ी तेज चलती है!"],
      ["मम्मी: अच्छा, होमवर्क भी तेज कर लो!", "बेटा: मम्मी, अब फोन धीमा हो गया!"],
      ["मम्मी: बहाने बनाना बंद करो!", "बेटा: जी मम्मी, फोन भी बंद!"],
      ["मम्मी: और होमवर्क?", "बेटा: वो भी कल से पक्का!"]
    ]
  },
  {
    title: "चिंटू की नई ट्रिक 😂 | Hindi Cartoon Comedy",
    scenes: [
      ["पापा: चिंटू, होमवर्क हुआ?", "चिंटू: हाँ पापा, लगभग!"],
      ["पापा: लगभग मतलब?", "चिंटू: बस कॉपी खोलनी बाकी है!"],
      ["पापा: पेंसिल कहाँ है?", "चिंटू: वो भी होमवर्क करने गई है!"],
      ["पापा: बहुत स्मार्ट हो!", "चिंटू: थैंक यू पापा!"],
      ["पापा: अब बैठकर काम करो!", "चिंटू: मेरी ट्रिक फेल हो गई!"]
    ]
  },
  {
    title: "गोलू और समोसा 😂 | Hindi Cartoon Comedy",
    scenes: [
      ["मम्मी: गोलू, समोसा किसने खाया?", "गोलू: मुझे नहीं पता!"],
      ["मम्मी: तुम्हारे मुँह पर चटनी है!", "गोलू: ये तो फेस क्रीम है!"],
      ["मम्मी: प्लेट खाली क्यों है?", "गोलू: समोसा छुट्टी पर गया!"],
      ["मम्मी: सच बताओ!", "गोलू: अच्छा, एक और चाहिए था!"],
      ["मम्मी: पहले होमवर्क!", "गोलू: समोसे का सपना टूट गया!"]
    ]
  }
];

function run(command, args) {
  const result = spawnSync(command, args, {
    cwd: ROOT,
    encoding: "utf8",
    stdio: "inherit"
  });

  if (result.error) throw result.error;

  if (result.status !== 0) {
    throw new Error(command + " failed with code " + result.status);
  }
}

function capture(command, args) {
  const result = spawnSync(command, args, {
    cwd: ROOT,
    encoding: "utf8"
  });

  if (result.error) throw result.error;

  if (result.status !== 0) {
    throw new Error(result.stderr || command + " failed");
  }

  return result.stdout.trim();
}

function saveText(name, content) {
  const file = path.join(WORK, name);
  fs.writeFileSync(file, content, "utf8");

  return file
    .replace(/\\/g, "/")
    .replace(/:/g, "\\:")
    .replace(/'/g, "\\'");
}

function makeStory() {
  const day = Math.floor(Date.now() / 86400000);
  return STORIES[day % STORIES.length];
}

function makeCharacterFilters(sceneIndex) {
  const childX = 440;
  const motherX = 120;

  const childColor = "0x55aaff";
  const motherColor = "0xff8caa";

  const bounce = "8*sin(t*4)";

  return [
    // Mummy character
    drawbox=x=${motherX}:y='430+${bounce}':w=170:h=170:color=0xffd0a0:t=fill,
    drawbox=x=${motherX - 10}:y=400:w=190:h=65:color=${motherColor}:t=fill,
    drawbox=x=${motherX + 35}:y=485:w=18:h=18:color=black:t=fill,
    drawbox=x=${motherX + 105}:y=485:w=18:h=18:color=black:t=fill,
    drawbox=x=${motherX + 65}:y=545:w=45:h=8:color=black:t=fill,
    drawbox=x=${motherX + 45}:y=600:w=80:h=210:color=${motherColor}:t=fill,
    drawbox=x=${motherX + 5}:y=630:w=40:h=140:color=${motherColor}:t=fill,
    drawbox=x=${motherX + 125}:y=630:w=40:h=140:color=${motherColor}:t=fill,

    // Child character
    drawbox=x='${childX}+10*sin(t*3)':y='430+${bounce}':w=170:h=170:color=0xffd0a0:t=fill,
    drawbox=x=${childX - 10}:y=400:w=190:h=55:color=${childColor}:t=fill,
    drawbox=x=${childX + 35}:y=485:w=18:h=18:color=black:t=fill,
    drawbox=x=${childX + 105}:y=485:w=18:h=18:color=black:t=fill,
    drawbox=x=${childX + 65}:y=545:w=45:h=8:color=black:t=fill,
    drawbox=x=${childX + 45}:y=600:w=80:h=210:color=${childColor}:t=fill,
    drawbox=x=${childX + 5}:y=630:w=40:h=140:color=${childColor}:t=fill,
    drawbox=x=${childX + 125}:y=630:w=40:h=140:color=${childColor}:t=fill,

    drawtext=fontfile='${FONT}':text='मम्मी':fontsize=28:fontcolor=white:x=165:y=835,
    drawtext=fontfile='${FONT}':text='चिंटू':fontsize=28:fontcolor=white:x=485:y=835
  ];
}

function makeScene(scene, index) {
  const audioFile = path.join(WORK, audio_${index}.wav);
  const textFile1 = saveText(line_${index}_1.txt, scene[0]);
  const textFile2 = saveText(line_${index}_2.txt, scene[1]);

  const narrationFile = path.join(WORK, voice_${index}.txt);
  fs.writeFileSync(
    narrationFile,
    scene[0] + " " + scene[1],
    "utf8"
  );

  console.log(Creating Hindi voiceover for scene ${index + 1});

  run("espeak-ng", [
    "-v", "hi",
    "-s", "140",
    "-a", "170",
    "-f", narrationFile,
    "-w", audioFile
  ]);

  const audioDuration = Number(
    capture("ffprobe", [
      "-v", "error",
      "-show_entries", "format=duration",
      "-of", "default=noprint_wrappers=1:nokey=1",
      audioFile
    ])
  );

  if (!Number.isFinite(audioDuration) || audioDuration <= 0) {
    throw new Error("Hindi voiceover duration could not be read");
  }

  const duration = audioDuration + 0.6;
  const output = path.join(WORK, scene_${index}.mp4);

  const filters = [
    "drawbox=x=0:y=0:w=iw:h=ih:color=0x28365c:t=fill",
    "drawbox=x=0:y=900:w=iw:h=380:color=0x17213f:t=fill",
    ...makeCharacterFilters(index),

    drawtext=fontfile='${FONT}':text='NITISH CARTOON':fontsize=32:fontcolor=yellow:x=(w-text_w)/2:y=90,

    drawtext=fontfile='${FONT}':textfile='${textFile1}':fontsize=35:fontcolor=white:x=(w-text_w)/2:y=1000:box=1:boxcolor=black@0.75:boxborderw=16,

    drawtext=fontfile='${FONT}':textfile='${textFile2}':fontsize=32:fontcolor=yellow:x=(w-text_w)/2:y=1090:box=1:boxcolor=black@0.75:boxborderw=16,

    "drawtext=fontfile='${FONT}':text='Funny Family Comedy':fontsize=25:fontcolor=white:x=(w-text_w)/2:y=1200"
  ].join(",");

  run("ffmpeg", [
    "-y",
    "-f", "lavfi",
    "-i", color=c=0x28365c:s=720x1280:r=25:d=${duration},
    "-i", audioFile,
    "-vf", filters,
    "-af", "apad",
    "-t", String(duration),
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-movflags", "+faststart",
    output
  ]);

  return output;
}

function joinScenes(sceneFiles) {
  const listFile = path.join(WORK, "scenes.txt");

  const list = sceneFiles
    .map(file => "file '" + file.replace(/\\/g, "/") + "'")
    .join("\n");

  fs.writeFileSync(listFile, list, "utf8");

  const output = path.join(VIDEOS, "comedy_short.mp4");

  run("ffmpeg", [
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", listFile,
    "-c", "copy",
    "-movflags", "+faststart",
    output
  ]);

  if (!fs.existsSync(output) || fs.statSync(output).size === 0) {
    throw new Error("Final video was not created");
  }

  return output;
}

async function main() {
  fs.mkdirSync(VIDEOS, { recursive: true });
  fs.mkdirSync(WORK, { recursive: true });

  if (!fs.existsSync(FONT)) {
    throw new Error("Hindi font missing. Install fonts-noto-core in workflow.");
  }

  const story = makeStory();

  console.log("Selected story:", story.title);

  const sceneFiles = story.scenes.map((scene, index) =>
    makeScene(scene, index)
  );

  const videoPath = joinScenes(sceneFiles);

  const description =
    "मजेदार हिंदी कार्टून कॉमेडी 😂\n" +
    "एक प्यारी सी फैमिली कॉमेडी कहानी।\n\n" +
    "#HindiComedy #CartoonComedy #KidsComedy #Shorts";

  const tags = [
    "Hindi cartoon",
    "Kids comedy",
    "Hindi comedy",
    "Funny cartoon",
    "Family comedy",
    "Shorts"
  ];

  console.log("Starting YouTube upload...");

  await uploadVideo(
    videoPath,
    story.title,
    description,
    tags
  );

  console.log("AUTOMATION COMPLETE");
}

main().catch(error => {
  console.error("AUTOMATION ERROR:", error.message);
  process.exitCode = 1;
});
