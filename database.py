import sqlite3 as sql3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "studydock.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sql3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def add_subject(name):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO subjects (name) VALUES (?)",
            (name,)
        )
        conn.commit()

    except sql3.IntegrityError:
        print("Subject already exist")

    finally:
        conn.close()


def get_subjects():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT* FROM subjects")

    subjects = cursor.fetchall()

    conn.close()

    return subjects


def delete_subjects(subject_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM subjects WHERE subject_id = ?",
        (subject_id,)
    )
    conn.commit()
    conn.close()


def create_tables():

    conn = get_connection()

    conn.execute("PRAGMA foreign_keys= ON")

    cursor = conn.cursor()

    cursor.execute(
        "CREATE TABLE IF NOT EXISTS subjects (subject_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE)"
    )
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chapters(
        chapter_id INTEGER PRIMARY KEY,
        subject_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress_history(
            history_id INTEGER PRIMARY KEY,
            chapter_id INTEGER NOT NULL,
            old_status TEXT,
            new_status TEXT NOT NULL,
            update_at TEXT NOT NULL,
            FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id))
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignments(
            assignment_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            subject_id INTEGER NOT NULL,
            due_date TEXT,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_sessions (
        session_id INTEGER PRIMARY KEY,
        subject_id INTEGER NOT NULL,
        chapter_id INTEGER,
        study_date TEXT NOT NULL,
        duration INTEGER NOT NULL,
        notes TEXT,
        FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
        FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id)
    )
    """)
    conn.commit()
    conn.close()


def add_chapter(subject_id, title):

    conn = get_connection()

    conn.execute("PRAGMA foreign_keys= ON")

    cursor = conn.cursor()
    title = title.strip().lower()

    cursor.execute("""
        SELECT chapter_id
        FROM chapters
        WHERE subject_id = ? AND title = ?  
    """, (subject_id, title))
    if cursor.fetchone():
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO chapters (subject_id, title)
        VALUES(?,?)
    """, (subject_id, title))

    conn.commit()
    conn.close()
    return True


def add_assignment(title, subject_id, due_date, priority):
    conn = get_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO assignments 
        (title,subject_id,due_date,priority)
        VALUES(?,?,?,?)
    """, (title, subject_id, due_date, priority))
    conn.commit()
    conn.close()


def add_study_session(subject_id, chapter_id, study_date, duration, notes):

    conn = get_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO study_sessions
        (subject_id, chapter_id, study_date, duration, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (subject_id, chapter_id, study_date, duration, notes))

    conn.commit()
    conn.close()


def get_study_sessions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT study_sessions.session_id,
               subjects.name,
               study_sessions.study_date,
               study_sessions.duration,
               study_sessions.notes
        FROM study_sessions
        JOIN subjects
        ON study_sessions.subject_id = subjects.subject_id
        ORDER BY study_sessions.study_date DESC
    """)

    sessions = cursor.fetchall()
    conn.close()

    return sessions


def get_assignments():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT assignments.assignment_id,
            assignments.title,
            subjects.name,
            assignments.due_date,
            assignments.priority,
            assignments.status
        FROM assignments
        JOIN subjects
        ON assignments.subject_id = subjects.subject_id
    """)
    assignments = cursor.fetchall()
    conn.close()
    return assignments


def update_assignment_status(assignment_id, new_status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE assignments
        SET status = ?
        WHERE assignment_id = ?
    """, (new_status, assignment_id))

    conn.commit()
    conn.close()


def get_chapters():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT*FROM chapters
    """)
    chapters = cursor.fetchall()
    conn.close()
    return chapters


def get_chapters_by_subject(subject_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT*FROM chapters
        WHERE subject_id = ?;    
    """, (subject_id,))
    chapters = cursor.fetchall()
    conn.close()
    return chapters


def add_status_column():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("PRAGMA table_info(chapters)")
        columns = [column[1] for column in cursor.fetchall()]

        if "current_status" not in columns:
            cursor.execute("""
                ALTER TABLE chapters
                ADD COLUMN current_status TEXT NOT NULL DEFAULT 'NOT STARTED'
            """)
            conn.commit()

    finally:
        conn.close()


def update_chapter_status(chapter_id, new_status):
    conn = get_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT current_status
        FROM chapters
        WHERE chapter_id = ?
    """, (chapter_id,))

    result = cursor.fetchone()

    if result is None:
        print("Chapter not found")
        conn.close()
        return
    old_status = result[0]

    if old_status == new_status:
        print("Status is already the same")
        conn.close()
        return

    cursor.execute("""
        INSERT INTO progress_history
        (chapter_id, old_status, new_status, update_at)
        VALUES (?,?,?, datetime('now'))
    """, (chapter_id, old_status, new_status))

    cursor.execute("""
        UPDATE chapters
        SET current_status = ?
        WHERE chapter_id = ?
    """, (new_status, chapter_id))

    conn.commit()
    conn.close()


def get_progress_history(chapter_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT old_status, new_status, update_at
        FROM progress_history
        WHERE chapter_id = ?
        ORDER BY update_at DESC
    """, (chapter_id,))
    history = cursor.fetchall()
    conn.close()
    return history


def get_total_subjects():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM subjects")

    total = cursor.fetchone()[0]

    conn.close()
    return total


def get_total_chapters():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM chapters")

    total = cursor.fetchone()[0]

    conn.close()
    return total


def get_completed_chapters():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM chapters
        WHERE current_status = 'Completed'
    """)

    total = cursor.fetchone()[0]

    conn.close()
    return total


def get_subject_progress():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            subjects.name,
            COUNT(chapters.chapter_id),
            SUM(
                CASE WHEN 
                    chapters.current_status = 'Completed'
                    THEN 1
                    ELSE 0
                END
            )
        FROM subjects
        LEFT JOIN chapters
        ON subjects.subject_id = chapters.subject_id
        GROUP BY subjects.subject_id
    """)
    progress = cursor.fetchall()
    conn.close()
    return progress
