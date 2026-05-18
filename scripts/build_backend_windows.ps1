$ErrorActionPreference = "Stop"

$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..")
$BackendDir = Join-Path $RootDir "backend"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"

if ($env:PYTHON) {
  $PythonBin = $env:PYTHON
} elseif (Test-Path $VenvPython) {
  $PythonBin = $VenvPython
} else {
  $PythonBin = "python"
}

Push-Location $BackendDir
try {
  & $PythonBin -m pip install -q pyinstaller
  & $PythonBin -m PyInstaller desktop_entry.py `
    --name ai-video-studio-backend `
    --onedir `
    --clean `
    --noconfirm `
    --collect-submodules app `
    --collect-all fastapi `
    --collect-all starlette `
    --collect-all uvicorn `
    --collect-all pydantic `
    --collect-all pydantic_settings `
    --collect-all httpx `
    --collect-all edge_tts `
    --collect-all aiohttp `
    --hidden-import dotenv `
    --hidden-import aiofiles
} finally {
  Pop-Location
}
