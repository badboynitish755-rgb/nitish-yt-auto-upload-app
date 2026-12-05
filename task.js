const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");
const { uploadVideo } = require("./uploader");

const ROOT = __dirname;
const VIDEOS = path.join(ROOT, "videos");
const WORK = path.join(ROOT, "work");
const FONT = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf";
const PYTHON = path.join(ROOT, ".venv", "bin", "python");

const STORIES = [
  {
    title: "मम्मी और मोबाइल 😂 | Hindi Cartoon Comedy",
    adult: "मम्मी",
    child: "बेटा",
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
    adult: "पापा",
    child: "चिंटू",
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
    adult: "मम्मी",
    child: "गोलू",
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
  return file.replace(/\\/g, "/").replace(/:/g, "\\:");
}

function escapeFilterText(value) {
  return String(value)
    .replace(/\\/g, "\\\\")
    .replace(/:/g, "\\:")
    .replace(/'/g, "\\'")
    .replace(/%/g, "\\%");
}

function cleanDialogue(line) {
  const position = line.indexOf(":");
  return position >= 0
    ? line.substring(position + 1).trim()
    : line.trim();
}

function makeStory() {
  const day = Math.floor(Date.now() / 86400000);
  return STORIES[day % STORIES.length];
}

function makeVoice(line, filename, speaker) {
  const text = cleanDialogue(line);
  const output = path.join(WORK, filename + ".wav");
  const mp3 = path.join(WORK, filename + ".mp3");

  const isChild = speaker === "child";
  const isMother = speaker === "मम्मी";

  const voices = isMother
    ? ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"]
    : ["hi-IN-MadhurNeural", "hi-IN-SwaraNeural"];

  const rate = isChild ? "+8%" : "-5%";
  const pitch = isChild ? "+12Hz" : isMother ? "+2Hz" : "-2Hz";

  let success = false;

  for (const voice of voices) {
    for (let attempt = 1; attempt <= 2; attempt++) {
      console.log("Neural TTS:", voice, "Attempt:", attempt);

      try {
        if (fs.existsSync(mp3)) fs.unlinkSync(mp3);

        const result = spawnSync(PYTHON, [
          "-m", "edge_tts",
          "--voice", voice,
          "--rate", rate,
          "--pitch", pitch,
          "--text", text,
          "--write-media", mp3
        ], {
          cwd: ROOT,
          encoding: "utf8",
          stdio: "inherit"
        });

        if (
          !result.error &&
          result.status === 0 &&
          fs.existsSync(mp3) &&
          fs.statSync(mp3).size > 0
        ) {
          success = true;
          break;
        }
      } catch (error) {
        console.log("Neural TTS attempt failed:", error.message);
      }

      console.log("Retrying Neural TTS...");
      spawnSync("sleep", ["5"]);
    }

    if (success) break;
  }

  if (success) {
    run("ffmpeg", [
      "-y",
      "-i", mp3,
      "-ac", "1",
      "-ar", "24000",
      "-c:a", "pcm_s16le",
      output
    ]);

    return output;
  }

  console.log("Neural TTS unavailable. Using Hindi fallback.");

  run("espeak-ng", [
    "-v", "hi",
    "-s", isChild ? "155" : "130",
    "-p", isChild ? "48" : "65",
    "-a", "170",
    "-f", saveText(filename + "_fallback.txt", text),
    "-w", output
  ]);

  return output;
}

function getDuration(file) {
  const value = capture("ffprobe", [
    "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    file
  ]);

  const duration = Number(value);

  if (!Number.isFinite(duration) || duration <= 0) {
    throw new Error("Audio duration is invalid: " + file);
  }

  return duration;
}

function joinAudio(files, output) {
  const listFile = path.join(WORK, "audio_list.txt");

  const lines = files.map(function(file) {
    return "file '" + file.replace(/\\/g, "/") + "'";
  });

  fs.writeFileSync(listFile, lines.join("\n"), "utf8");

  run("ffmpeg", [
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", listFile,
    "-c:a", "pcm_s16le",
    output
  ]);

  return output;
}

function makeCharacterFilters(story) {
  const adultX = 115;
  const childX = 445;
  const adultColor = "0xff8caa";
  const childColor = "0x55aaff";

  const filters = [];

  filters.push(
    "drawbox=x=" + adultX + ":y='390+7*sin(t*4)':w=175:h=175:color=0xffd0a0:t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX - 5) + ":y=370:w=185:h=55:color=" + adultColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 38) + ":y=455:w=17:h=20:color=black:t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 115) + ":y=455:w=17:h=20:color=black:t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 68) + ":y='510+5*sin(t*4)':w=42:h='5+10*abs(sin(t*10))':color=black:t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 35) + ":y=565:w=105:h=260:color=" + adultColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX - 5) + ":y='605+18*sin(t*5)':w=45:h=150:color=" + adultColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 135) + ":y='605-18*sin(t*5)':w=45:h=150:color=" + adultColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 40) + ":y=820:w=38:h=110:color=0x303040:t=fill"
  );
  filters.push(
    "drawbox=x=" + (adultX + 100) + ":y=820:w=38:h=110:color=0x303040:t=fill"
  );

  filters.push(
    "drawbox=x='" + childX + "+5*sin(t*4)':y='400+9*sin(t*5)':w=165:h=165:color=0xffd0a0:t=fill"
  );
  filters.push(
    "drawbox=x='" + (childX - 5) + "+5*sin(t*4)':y=380:w=175:h=50:color=" + childColor + ":t=fill"
  );
  filters.push(
    "drawbox=x='" + (childX + 35) + "+5*sin(t*4)':y=465:w=17:h=18:color=black:t=fill"
  );
  filters.push(
    "drawbox=x='" + (childX + 110) + "+5*sin(t*4)':y=465:w=17:h=18:color=black:t=fill"
  );
  filters.push(
    "drawbox=x='" + (childX + 65) + "+5*sin(t*4)':y='520+9*sin(t*5)':w=40:h='5+12*abs(sin(t*11))':color=black:t=fill"
  );
  filters.push(
    "drawbox=x=" + (childX + 35) + ":y=570:w=100:h=250:color=" + childColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (childX - 5) + ":y='610+20*sin(t*6)':w=42:h=135:color=" + childColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (childX + 130) + ":y='610-20*sin(t*6)':w=42:h=135:color=" + childColor + ":t=fill"
  );
  filters.push(
    "drawbox=x=" + (childX + 40) + ":y=815:w=35:h=115:color=0x303040:t=fill"
  );
  filters.push(
    "drawbox=x=" + (childX + 100) + ":y=815:w=35:h=115:color=0x303040:t=fill"
  );

  filters.push(
    "drawtext=fontfile='" + FONT + "':text='" +
    escapeFilterText(story.adult) +
    "':fontsize=27:fontcolor=white:x=" + (adultX + 30) + ":y=940"
  );

  filters.push(
    "drawtext=fontfile='" + FONT + "':text='" +
    escapeFilterText(story.child) +
    "':fontsize=27:fontcolor=white:x=" + (childX + 30) + ":y=940"
  );

  return filters;
}

function makeScene(scene, index, story) {
  const adultVoice = makeVoice(
    scene[0],
    "adult_" + index,
    story.adult
  );

  const childVoice = makeVoice(
    scene[1],
    "child_" + index,
    "child"
  );

  const audioFile = path.join(WORK, "scene_audio_" + index + ".wav");

  joinAudio([adultVoice, childVoice], audioFile);

  const duration = getDuration(audioFile) + 0.8;

  const caption1 = saveText("caption_" + index + "_1.txt", scene[0]);
  const caption2 = saveText("caption_" + index + "_2.txt", scene[1]);

  const output = path.join(WORK, "scene_" + index + ".mp4");

  const filters = [
    "drawbox=x=0:y=0:w=iw:h=ih:color=0x28365c:t=fill",
    "drawbox=x=0:y=950:w=iw:h=330:color=0x17213f:t=fill",
    "drawbox=x=0:y=0:w=iw:h=15:color=0xffc857:t=fill",
    "drawtext=fontfile='" + FONT + "':text='NITISH CARTOON':fontsize=34:fontcolor=yellow:x=(w-text_w)/2:y=70",
    "drawtext=fontfile='" + FONT + "':text='FAMILY COMEDY':fontsize=24:fontcolor=white:x=(w-text_w)/2:y=125",
    ...makeCharacterFilters(story),
    "drawtext=fontfile='" + FONT + "':textfile='" + caption1 + "':fontsize=29:fontcolor=white:x=(w-text_w)/2:y=1010:box=1:boxcolor=black@0.8:boxborderw=14",
    "drawtext=fontfile='" + FONT + "':textfile='" + caption2 + "':fontsize=29:fontcolor=yellow:x=(w-text_w)/2:y=1110:box=1:boxcolor=black@0.8:boxborderw=14"
  ].join(",");

  run("ffmpeg", [
    "-y",
    "-f", "lavfi",
    "-i", "color=c=0x28365c:s=720x1280:r=25:d=" + duration,
    "-i", audioFile,
    "-vf", filters,
    "-af", "apad",
    "-t", String(duration),
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-movflags", "+faststart",
    output
  ]);

  if (!fs.existsSync(output) || fs.statSync(output).size === 0) {
    throw new Error("Scene video was not created: " + index);
  }

  return output;
}

function joinScenes(sceneFiles) {
  const listFile = path.join(WORK, "scenes.txt");

  const lines = sceneFiles.map(function(file) {
    return "file '" + file.replace(/\\/g, "/") + "'";
  });

  fs.writeFileSync(listFile, lines.join("\n"), "utf8");

  const output = path.join(VIDEOS, "comedy_short.mp4");

  run("ffmpeg", [
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", listFile,
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "23",
    "-c:a", "aac",
    "-b:a", "128k",
    "-pix_fmt", "yuv420p",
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
    throw new Error("Hindi font missing. Install fonts-noto-core.");
  }

  if (!fs.existsSync(PYTHON)) {
    throw new Error("Neural TTS Python environment is missing.");
  }

  const story = makeStory();

  console.log("Selected story:", story.title);

  const sceneFiles = [];

  for (let i = 0; i < story.scenes.length; i++) {
    console.log("Creating scene " + (i + 1) + " of " + story.scenes.length);
    sceneFiles.push(makeScene(story.scenes[i], i, story));
  }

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

main().catch(function(error) {
  console.error("AUTOMATION ERROR:", error);
  process.exitCode = 1;
});
