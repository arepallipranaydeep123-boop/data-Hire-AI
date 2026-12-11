import sqlite3
from contextlib import closing
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().with_name("datahire.db")
REVIEW_STATUSES = [
    "Pending Review",
    "In Progress",
    "Shortlisted",
    "Not Selected",
]


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def create_tables():
    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT,
                job_description TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_name TEXT NOT NULL,
                job_role TEXT NOT NULL,
                experience_level TEXT,
                matched_skills TEXT,
                missing_skills TEXT,
                recommendation TEXT,
                status TEXT DEFAULT 'Pending Review',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def save_job(job_title, job_description):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "INSERT INTO jobs (job_title, job_description) VALUES (?, ?)",
            (job_title, job_description),
        )
        conn.commit()
        return cursor.lastrowid


def get_job(job_id):
    with closing(get_connection()) as conn:
        return conn.execute(
            "SELECT * FROM jobs WHERE id = ?",
            (job_id,),
        ).fetchone()


def get_jobs():
    with closing(get_connection()) as conn:
        return conn.execute(
            "SELECT id, job_title, job_description FROM jobs ORDER BY id"
        ).fetchall()


def save_candidate(
    candidate_name,
    job_role,
    experience_level,
    matched_skills,
    missing_skills,
    recommendation,
    status="Pending Review",
):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            """
            INSERT INTO candidates (
                candidate_name,
                job_role,
                experience_level,
                matched_skills,
                missing_skills,
                recommendation,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                candidate_name,
                job_role,
                experience_level,
                matched_skills,
                missing_skills,
                recommendation,
                status,
            ),
        )
        conn.commit()
        return cursor.lastrowid


def get_all_candidates():
    with closing(get_connection()) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT
                id,
                candidate_name,
                job_role,
                experience_level,
                matched_skills,
                missing_skills,
                recommendation,
                status,
                created_at
            FROM candidates
            ORDER BY id DESC
        """).fetchall()
        return [dict(row) for row in rows]


def update_status(candidate_id, status):
    if status not in REVIEW_STATUSES:
        raise ValueError(f"Unsupported candidate status: {status!r}")

    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "UPDATE candidates SET status = ? WHERE id = ?",
            (status, candidate_id),
        )
        conn.commit()
        return cursor.rowcount == 1


def delete_candidate(candidate_id):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "DELETE FROM candidates WHERE id = ?",
            (candidate_id,),
        )
        conn.commit()
        return cursor.rowcount == 1


if __name__ == "__main__":
    create_tables()
    print("Database Created Successfully!")
