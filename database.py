from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "instance" / "protoforge.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def init_db():
    schema = [
    "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)",
    "CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, title TEXT NOT NULL, domain TEXT DEFAULT 'General', problem TEXT DEFAULT '', summary TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP)",
    "CREATE TABLE IF NOT EXISTS components(id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE, name TEXT NOT NULL, category TEXT DEFAULT 'General', description TEXT DEFAULT '', x REAL DEFAULT 0, y REAL DEFAULT 0, z REAL DEFAULT 0)",
    "CREATE TABLE IF NOT EXISTS relationships(id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE, source_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE, target_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE, relation TEXT DEFAULT 'connects to')",
    "CREATE TABLE IF NOT EXISTS artifacts(id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE, kind TEXT NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    ]
    schema.append("CREATE TABLE IF NOT EXISTS component_geometry(component_id INTEGER PRIMARY KEY REFERENCES components(id) ON DELETE CASCADE, primitives TEXT NOT NULL)")
    with connect() as db:
        for statement in schema:
            db.execute(statement)
