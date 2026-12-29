# ProtoForge AI

A Flask + SQLite starter application for project conceptualization, component mapping, relationship tracking, a basic interactive 3D preview, and technical documentation.

## Run on Windows PowerShell
```powershell
cd D:\hack\protoforge_ai
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000

Add a Gemini API key to `.env` to enable AI generation. Without a key, the app uses a built-in demo generator. SQLite is created automatically at `instance/protoforge.db`; the sqlite3 command-line program is not required.

The 3D view is a conceptual preview, not engineering-grade CAD.
