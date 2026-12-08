const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { google } = require("googleapis");

const ROOT = __dirname;
const HISTORY_FILE = path.join(ROOT, "upload_history.json");

function calculateHash(filePath) {
  const hash = crypto.createHash("sha256");
  const data = fs.readFileSync(filePath);
  hash.update(data);
  return hash.digest("hex");
}

function readHistory() {
  try {
    if (!fs.existsSync(HISTORY_FILE)) {
      return [];
    }

    const data = JSON.parse(
      fs.readFileSync(HISTORY_FILE, "utf8")
    );

    return Array.isArray(data) ? data : [];
  } catch (error) {
    console.error("Could not read upload history:", error.message);
    return [];
  }
}

function saveHistory(history) {
  const temporaryFile = HISTORY_FILE + ".tmp";

  fs.writeFileSync(
    temporaryFile,
    JSON.stringify(history, null, 2),
    "utf8"
  );

  fs.renameSync(temporaryFile, HISTORY_FILE);
}

function validateEnvironment() {
  const required = [
    "YOUTUBE_CLIENT_ID",
    "YOUTUBE_CLIENT_SECRET",
    "YOUTUBE_REFRESH_TOKEN"
  ];

  const missing = required.filter(
    key => !process.env[key]
  );

  if (missing.length > 0) {
    throw new Error(
      "Missing GitHub Secrets: " + missing.join(", ")
    );
  }
}

async function uploadVideo(
  filePath,
  title,
  description,
  tags = []
) {
  const absolutePath = path.resolve(ROOT, filePath);

  if (!fs.existsSync(absolutePath)) {
    throw new Error("Video file not found: " + absolutePath);
  }

  const stats = fs.statSync(absolutePath);

  if (!stats.isFile() || stats.size < 100000) {
    throw new Error("Video file is invalid or too small.");
  }

  validateEnvironment();

  console.log("Calculating video fingerprint...");

  const fileHash = calculateHash(absolutePath);
  const history = readHistory();

  const alreadyUploaded = history.find(
    item => item.sha256 === fileHash
  );

  if (alreadyUploaded) {
    console.log("Duplicate video detected.");
    console.log("Previously uploaded video ID:", alreadyUploaded.videoId);
    throw new Error(
      "This exact video was already uploaded. Duplicate upload stopped."
    );
  }

  const auth = new google.auth.OAuth2(
    process.env.YOUTUBE_CLIENT_ID,
    process.env.YOUTUBE_CLIENT_SECRET
  );

  auth.setCredentials({
    refresh_token: process.env.YOUTUBE_REFRESH_TOKEN
  });

  const youtube = google.youtube({
    version: "v3",
    auth
  });

  console.log("Starting YouTube upload...");
  console.log("Title:", title);
  console.log("File size:", stats.size, "bytes");

  const response = await youtube.videos.insert({
    part: ["snippet", "status"],

    requestBody: {
      snippet: {
        title: String(title || "Hindi Comedy Shorts").slice(0, 100),
        description: String(description || "").slice(0, 5000),
        tags: Array.isArray(tags)
          ? tags.map(tag => String(tag)).slice(0, 15)
          : [],
        categoryId: "23"
      },

      status: {
        privacyStatus: "public",
        selfDeclaredMadeForKids: true
      }
    },

    media: {
      body: fs.createReadStream(absolutePath)
    }
  });

  const videoId = response.data && response.data.id;

  if (!videoId) {
    throw new Error(
      "YouTube did not return a video ID. Upload could not be confirmed."
    );
  }

  const record = {
    sha256: fileHash,
    videoId,
    title: String(title || ""),
    uploadedAt: new Date().toISOString(),
    fileSize: stats.size
  };

  history.push(record);
  saveHistory(history);

  console.log("--------------------------------");
  console.log("YOUTUBE UPLOAD SUCCESSFUL");
  console.log("Video ID:", videoId);
  console.log("Video URL: https://www.youtube.com/watch?v=" + videoId);
  console.log("--------------------------------");

  return response.data;
}

module.exports = {
  uploadVideo
};
