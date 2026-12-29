# ProtoForge AI

An AI-driven platform for turning project ideas into structured digital prototypes, interactive 3D previews, system architecture diagrams, and technical documentation.

## Features

- Enter a natural-language project idea and generate a concept with components and functions.
- Explore the assembly in Three.js with rotation, zoom, reset, and component inspection.
- View component relationships and system architecture.
- Run preliminary failure screening in the workspace interface.
- Save projects and export technical reports.

## Quick start

Requires Python 3.10 or newer and a modern browser.

```powershell
git clone https://github.com/NithinR0shan/protoforge-ai.git
cd protoforge-ai
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe run.py
```

Open http://127.0.0.1:5000. The workspace uses SQLite for local storage.

## AI configuration

The workspace can use an OpenAI-compatible endpoint through `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`. Set these in `.env` to enable optional AI enrichment. Without a configured endpoint, the application uses rule-based examples.

The separate blueprint interface in `app.py` supports `GEMINI_API_KEY` and can be started with `python app.py`. Both interfaces use the same default port, so run one at a time.

## 3D preview

The preview includes illustrative assemblies for irrigation systems, bridges, and mobile robots. An AI endpoint can also supply supported geometric primitives and positions. Other concepts use an illustrative component layout. Models are conceptual and are not manufacturing-ready CAD.

## Project structure

```text
app/             Workspace routes, models, services, templates, and assets
static/          Blueprint interface assets
templates/       Blueprint interface templates
tests/           Automated tests
docs/            Project requirements
run.py           Workspace entry point
app.py           Blueprint interface entry point
```

## Testing

Install pytest and run the test suite from the project root.

```powershell
.\venv\Scripts\python.exe -m pip install pytest
.\venv\Scripts\python.exe -m pytest
```

## Security

Keep `.env`, API keys, and local databases out of version control. The repository includes `.env.example` for configuration.
