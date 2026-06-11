# Windows EXE Packaging

Use the full project source tree for Windows packaging, not just `release/`.

Required source directories and files:

- `frontend/`
- `backend/`
- `electron/`
- `scripts/`
- `package.json`
- `package-lock.json`

To keep the transfer package smaller, these generated directories can be omitted and rebuilt on Windows:

- `node_modules/`
- `frontend/dist/`
- `backend/build/`
- `backend/dist/`
- `release/`

Build steps on Windows from the project root:

```powershell
npm install
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
cd ..
npm run desktop:dist:win
```

Expected output:

- `release\AI Video Studio Setup *.exe`

Notes:

- Run the commands in Windows PowerShell, not inside a macOS/Linux-only shell.
- `npm run desktop:dist:win` will install `frontend` dependencies when needed, then rebuild `frontend/dist` and `backend/dist` before calling `electron-builder`.
- If `python` is not Python 3.11+, use a compatible Python interpreter explicitly.
