const { app, BrowserWindow, dialog } = require("electron");
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const net = require("node:net");
const path = require("node:path");

let mainWindow = null;
let backendProcess = null;
let backendLogStream = null;

const repoRoot = path.resolve(__dirname, "..");

function pathExists(filePath) {
  try {
    fs.accessSync(filePath);
    return true;
  } catch {
    return false;
  }
}

function ensureDir(dirPath) {
  fs.mkdirSync(dirPath, { recursive: true });
}

function getFreePort(startPort = 18787) {
  return new Promise((resolve) => {
    const tryPort = (port) => {
      const server = net.createServer();
      server.once("error", () => tryPort(port + 1));
      server.once("listening", () => {
        server.close(() => resolve(port));
      });
      server.listen(port, "127.0.0.1");
    };
    tryPort(startPort);
  });
}

function packagedBackendPath() {
  const exeName = process.platform === "win32" ? "ai-video-studio-backend.exe" : "ai-video-studio-backend";
  return path.join(process.resourcesPath, "backend", exeName);
}

function devPythonPath() {
  const candidates = [
    path.join(repoRoot, "backend", ".venv", "bin", "python"),
    path.join(repoRoot, "backend", ".venv", "Scripts", "python.exe"),
    "python3",
    "python",
  ];
  return candidates.find((candidate) => candidate.includes(path.sep) ? pathExists(candidate) : true);
}

function createUserEnvFile(userDataDir) {
  const envFile = path.join(userDataDir, ".env");
  if (!pathExists(envFile)) {
    fs.writeFileSync(
      envFile,
      [
        "# AI Video Studio desktop runtime config",
        "# Keys saved from the AI 配置 panel will be written here.",
        "AI_HTML_API_BASE=https://api.openai.com/v1",
        "AI_HTML_MODEL=gpt-4.1",
        "",
      ].join("\n"),
      "utf-8",
    );
  }
  return envFile;
}

function startBackend(port) {
  const userDataDir = app.getPath("userData");
  const projectsDir = path.join(userDataDir, "studio-projects");
  const logsDir = path.join(userDataDir, "logs");
  const envFile = createUserEnvFile(userDataDir);
  ensureDir(projectsDir);
  ensureDir(logsDir);
  backendLogStream = fs.createWriteStream(path.join(logsDir, "backend.log"), { flags: "a" });
  writeBackendLog(`\n[desktop] ${new Date().toISOString()} starting backend on port ${port}`);

  const frontendDistDir = app.isPackaged
    ? path.join(process.resourcesPath, "frontend-dist")
    : path.join(repoRoot, "frontend", "dist");
  const runtimePath = buildDesktopPath(process.env.PATH || "");

  const childEnv = {
    ...process.env,
    HOST: "127.0.0.1",
    PORT: String(port),
    AI_VIDEO_STUDIO_DESKTOP: "1",
    AI_VIDEO_STUDIO_ENV_FILE: envFile,
    STUDIO_PROJECTS_DIR: projectsDir,
    FRONTEND_DIST_DIR: frontendDistDir,
    EDGE_TTS_SCRIPTS_DIR: app.isPackaged
      ? path.join(process.resourcesPath, "edge-tts-scripts")
      : path.resolve(repoRoot, "..", "skills", "edge-tts", "scripts"),
    PATH: runtimePath,
    CORS_ORIGINS: `http://127.0.0.1:${port},http://localhost:${port}`,
  };
  writeBackendLog(`[desktop] PATH=${runtimePath}`);

  const backendBinary = packagedBackendPath();
  if (app.isPackaged && pathExists(backendBinary)) {
    writeBackendLog(`[desktop] backend binary: ${backendBinary}`);
    backendProcess = spawn(backendBinary, [], {
      cwd: path.dirname(backendBinary),
      env: childEnv,
      stdio: "pipe",
    });
  } else {
    const python = devPythonPath();
    writeBackendLog(`[desktop] python backend: ${python}`);
    backendProcess = spawn(
      python,
      ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", String(port)],
      {
        cwd: path.join(repoRoot, "backend"),
        env: childEnv,
        stdio: "pipe",
      },
    );
  }

  backendProcess.stdout.on("data", (chunk) => {
    const text = `[backend] ${chunk}`.trim();
    console.log(text);
    writeBackendLog(text);
  });
  backendProcess.stderr.on("data", (chunk) => {
    const text = `[backend] ${chunk}`.trim();
    console.error(text);
    writeBackendLog(text);
  });
  backendProcess.on("exit", (code, signal) => {
    writeBackendLog(`[desktop] backend exited code=${code} signal=${signal || ""}`);
    if (code !== 0 && code !== null) {
      console.error(`Backend exited with code ${code}${signal ? ` (${signal})` : ""}`);
    }
  });
}

function writeBackendLog(message) {
  const line = `${message}\n`;
  if (backendLogStream) backendLogStream.write(line);
}

function buildDesktopPath(currentPath) {
  const commonBins = [
    "/opt/homebrew/bin",
    "/opt/homebrew/sbin",
    "/usr/local/bin",
    "/usr/local/sbin",
    "/opt/local/bin",
    "/usr/bin",
    "/bin",
    "/usr/sbin",
    "/sbin",
  ];
  const existing = currentPath.split(path.delimiter).filter(Boolean);
  return [...new Set([...commonBins, ...existing])].join(path.delimiter);
}

async function waitForBackend(port) {
  const url = `http://127.0.0.1:${port}/api/health`;
  const startedAt = Date.now();
  while (Date.now() - startedAt < 30000) {
    try {
      const response = await fetch(url);
      if (response.ok) return;
    } catch {
      // Keep polling while uvicorn starts.
    }
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
  throw new Error(`Backend did not become ready: ${url}`);
}

async function createWindow() {
  const port = await getFreePort();
  startBackend(port);
  await waitForBackend(port);

  mainWindow = new BrowserWindow({
    width: 1440,
    height: 960,
    minWidth: 1180,
    minHeight: 760,
    title: "AI Video Studio",
    backgroundColor: "#0b0a08",
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  await mainWindow.loadURL(`http://127.0.0.1:${port}/`);
  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(async () => {
  try {
    await createWindow();
  } catch (error) {
    dialog.showErrorBox("AI Video Studio 启动失败", error instanceof Error ? error.message : String(error));
    app.quit();
  }
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});

app.on("before-quit", () => {
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill();
  }
  if (backendLogStream) {
    backendLogStream.end();
    backendLogStream = null;
  }
});

app.on("activate", () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow().catch((error) => {
      dialog.showErrorBox("AI Video Studio 启动失败", error instanceof Error ? error.message : String(error));
    });
  }
});
