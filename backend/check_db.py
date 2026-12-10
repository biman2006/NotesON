
import sqlite3

conn = sqlite3.connect("notes.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table'
""")

print("TABLES:", cursor.fetchall())

cursor.execute("PRAGMA table_info(users)")
print("USERS COLUMNS:", cursor.fetchall())

cursor.execute("PRAGMA table_info(Notes)")
print("NOTES COLUMNS:", cursor.fetchall())

cursor.execute("SELECT COUNT(*) FROM Notes")
print("EXISTING NOTES:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM users")
print("EXISTING USERS:", cursor.fetchone()[0])

cursor.execute("SELECT version_num FROM alembic_version")
print("ALEMBIC VERSION:", cursor.fetchall())

conn.close()


import sqlite3
from pathlib import Path

db_path = Path(__file__).parent.parent / "notes.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("USERS INDEXES:")
cursor.execute("PRAGMA index_list(users)")
print(cursor.fetchall())

print("\nNOTES INDEXES:")
cursor.execute("PRAGMA index_list(Notes)")
print(cursor.fetchall())

print("\nNOTES FOREIGN KEYS:")
cursor.execute("PRAGMA foreign_key_list(Notes)")
print(cursor.fetchall())

conn.close()