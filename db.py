"""Database schema and reference data for Kelasa Hudukki."""
import sqlite3

SKILLS = [
    ("loader", "Loader", "ಲೋಡರ್", "📦"),
    ("helper", "Helper", "ಸಹಾಯಕ", "🤝"),
    ("cleaner", "Cleaner", "ಸ್ವಚ್ಛತಾ ಕೆಲಸ", "🧹"),
    ("carrier", "Carrier", "ಸಾಗಣೆದಾರ", "🛒"),
    ("construction", "Construction Helper", "ಕಟ್ಟಡ ಸಹಾಯಕ", "🧱"),
]

LOCALITIES = [
    ("KR Market", "ಕೆ.ಆರ್. ಮಾರ್ಕೆಟ್"),
    ("Yeshwanthpur", "ಯಶವಂತಪುರ"),
    ("Malleshwaram", "ಮಲ್ಲೇಶ್ವರಂ"),
    ("Rajajinagar", "ರಾಜಾಜಿನಗರ"),
    ("Jayanagar", "ಜಯನಗರ"),
    ("Chickpet", "ಚಿಕ್ಕಪೇಟೆ"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY, code TEXT UNIQUE, name_en TEXT, name_kn TEXT, icon TEXT);
CREATE TABLE IF NOT EXISTS localities (
    id INTEGER PRIMARY KEY, name_en TEXT UNIQUE, name_kn TEXT);
CREATE TABLE IF NOT EXISTS workers (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT NOT NULL,
    skill_id INTEGER NOT NULL REFERENCES skills(id),
    days TEXT NOT NULL,            -- comma list, 0=Mon ... 6=Sun
    shift TEXT NOT NULL,           -- morning / afternoon / full
    locality_id INTEGER NOT NULL REFERENCES localities(id),
    consent INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS employers (
    id INTEGER PRIMARY KEY AUTOINCREMENT, shop_name TEXT NOT NULL, phone TEXT NOT NULL,
    locality_id INTEGER NOT NULL REFERENCES localities(id),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employer_id INTEGER NOT NULL REFERENCES employers(id),
    skill_id INTEGER NOT NULL REFERENCES skills(id),
    num_workers INTEGER NOT NULL, wage INTEGER NOT NULL, hours INTEGER NOT NULL,
    shift TEXT NOT NULL,
    locality_id INTEGER NOT NULL REFERENCES localities(id),
    job_date TEXT NOT NULL,        -- YYYY-MM-DD
    status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id INTEGER NOT NULL, job_id INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def init(conn, demo=True):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO skills(code,name_en,name_kn,icon) VALUES (?,?,?,?)", SKILLS)
        conn.executemany(
            "INSERT INTO localities(name_en,name_kn) VALUES (?,?)", LOCALITIES)
    conn.commit()
    if demo and conn.execute("SELECT COUNT(*) FROM workers").fetchone()[0] == 0:
        from seed import load_demo
        load_demo(conn)
