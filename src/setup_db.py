from pathlib import Path
import sqlite3
from config import BASE_DIR, DB_PATH, SCHEMA_PATH, SEED_PATH


def init_database(db_path: Path = DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    seed_sql = SEED_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.executescript(seed_sql)
        conn.commit()

    print(f"База данных готова: {db_path}")


if __name__ == "__main__":
    init_database()