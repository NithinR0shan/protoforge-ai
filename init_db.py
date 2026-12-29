import sqlite3

conn = sqlite3.connect("protoforge.db")
cursor = conn.cursor()

# Users
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Projects
cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    title TEXT NOT NULL,
    description TEXT,
    project_type TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# 3D Models
cursor.execute("""
CREATE TABLE IF NOT EXISTS models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    model_name TEXT,
    model_file TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
)
""")

# Model Components
cursor.execute("""
CREATE TABLE IF NOT EXISTS components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    component_name TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
)
""")

# Component Relationships
cursor.execute("""
CREATE TABLE IF NOT EXISTS component_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_component_id INTEGER NOT NULL,
    target_component_id INTEGER NOT NULL,
    relationship_type TEXT,
    FOREIGN KEY(source_component_id) REFERENCES components(id),
    FOREIGN KEY(target_component_id) REFERENCES components(id)
)
""")

# Architecture Designs and Documentation
cursor.execute("""
CREATE TABLE IF NOT EXISTS generated_artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    artifact_type TEXT NOT NULL,
    file_path TEXT,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(project_id) REFERENCES projects(id)
)
""")

conn.commit()
conn.close()

print("ProtoForge AI database created successfully!")