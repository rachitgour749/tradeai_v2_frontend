import fs from "fs";
const https = require("https");
const path = require("path");
const unzipper = require("unzipper");
const { app } = require("electron");

const ensureZipDownloadedAndExtracted = async (dirPath) => {
  const zipUrl =
    "https://github.com/admin-wealthwisers/tradeai1/releases/download/v4.0.0/backend.zip";

  const zipPath = path.join(dirPath, "backend.zip");
  const extractPath = path.join(dirPath, "backend.exe");

  // If folder is already extracted → no download, no unzip
  if (fs.existsSync(extractPath)) {
    return {
      downloaded: false,
      extracted: false,
      extractPath,
    };
  }

  // If ZIP exists but folder missing → skip download but unzip
  let downloaded = false;
  let extracted = false;

  if (!fs.existsSync(zipPath)) {
    await downloadFile(zipUrl, zipPath);
    downloaded = true;
  }

  await unzip(zipPath, extractPath);
  extracted = true;

  // Optional: remove zip after extraction
  fs.unlinkSync(zipPath);

  return {
    downloaded,
    extracted,
    extractPath,
  };
};

const ensureBackendExeDownloaded = async (dirPath) => {
  const backendExeUrl =
    "https://github.com/admin-wealthwisers/tradeai1/releases/download/v4.0.0/latest.yml";

  const backendExeFilePath = path.join(dirPath, "latest.yml");
  // If folder is already extracted → no download, no unzip
  if (fs.existsSync(backendExeFilePath)) {
    return {
      downloaded: false,
      backendExeFilePath,
      isAlreadyExist: true,
    };
  }

  // If ZIP exists but folder missing → skip download but unzip
  let downloaded = false;
  if (!fs.existsSync(backendExeFilePath)) {
    await downloadFile(backendExeUrl, backendExeFilePath);
    downloaded = true;
  }
  return {
    downloaded,
    backendExeFilePath,
    isAlreadyExist: false,
  };
};

const downloadFile = (url, dest) => {
  return new Promise((resolve, reject) => {
    const file = fs.createWriteStream(dest);
    https
      .get(url, (response) => {
        response.pipe(file);
        file.on("finish", () => {
          file.close(resolve);
        });
      })
      .on("error", (err) => {
        fs.unlink(dest, () => {});
        reject(err);
      });
  });
};

const unzip = (zipPath, extractPath) => {
  return fs
    .createReadStream(zipPath)
    .pipe(unzipper.Extract({ path: extractPath }))
    .promise();
};

export { ensureZipDownloadedAndExtracted, ensureBackendExeDownloaded };
