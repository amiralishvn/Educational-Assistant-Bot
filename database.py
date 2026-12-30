import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

DATABASE_NAME = "students.db"


def create_database():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            semester INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_name TEXT NOT NULL,
            professor TEXT NOT NULL,
            course_code TEXT NOT NULL,
            units REAL NOT NULL,
            UNIQUE(user_id, course_code)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_date TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (course_id) REFERENCES courses(course_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminder_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            reminder_key TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            UNIQUE(event_id, reminder_key)
        )
    """)

    connection.commit()
    connection.close()

def save_student(user_id, full_name, semester):
    """Save a student's information."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO students
        (user_id, full_name, semester)
        VALUES (?, ?, ?)
    """, (user_id, full_name, semester))

    connection.commit()
    connection.close()


def get_student(user_id):
    """Find a student using Telegram user ID."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT user_id, full_name, semester
        FROM students
        WHERE user_id = ?
    """, (user_id,))

    student = cursor.fetchone()

    connection.close()

    return student


def save_course(user_id, course_name, professor, course_code, units):
    """Save a course for a student."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO courses
            (user_id, course_name, professor, course_code, units)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, course_name, professor, course_code, units))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_courses(user_id):
    """Get all courses belonging to a student."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT course_id, course_name, professor, course_code, units
        FROM courses
        WHERE user_id = ?
        ORDER BY course_name
    """, (user_id,))

    courses = cursor.fetchall()

    connection.close()

    return courses

def delete_course(user_id, course_id):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    try:
        # Find events belonging to this course and user
        cursor.execute("""
            SELECT event_id
            FROM events
            WHERE course_id = ? AND user_id = ?
        """, (course_id, user_id))

        event_ids = [row[0] for row in cursor.fetchall()]

        # Delete reminder logs for related events
        for event_id in event_ids:
            cursor.execute("""
                DELETE FROM reminder_logs
                WHERE event_id = ?
            """, (event_id,))

        # Delete related events
        cursor.execute("""
            DELETE FROM events
            WHERE course_id = ? AND user_id = ?
        """, (course_id, user_id))

        # Delete the course
        cursor.execute("""
            DELETE FROM courses
            WHERE course_id = ? AND user_id = ?
        """, (course_id, user_id))

        deleted = cursor.rowcount
        connection.commit()

        return deleted > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_course(
    user_id,
    course_id,
    course_name,
    professor,
    course_code,
    units
):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE courses
            SET course_name = ?,
                professor = ?,
                course_code = ?,
                units = ?
            WHERE course_id = ? AND user_id = ?
        """, (
            course_name,
            professor,
            course_code,
            units,
            course_id,
            user_id
        ))

        connection.commit()
        updated = cursor.rowcount

        return updated > 0

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()

def save_event(
    user_id,
    course_id,
    title,
    event_type,
    event_date,
    description
):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO events
        (user_id, course_id, title, event_type, event_date, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        course_id,
        title,
        event_type,
        event_date,
        description
    ))

    connection.commit()
    connection.close()

def get_events(user_id):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            events.event_id,
            courses.course_name,
            events.title,
            events.event_type,
            events.event_date,
            events.description
        FROM events
        JOIN courses
            ON events.course_id = courses.course_id
        WHERE events.user_id = ?
        ORDER BY events.event_date
    """, (user_id,))

    events = cursor.fetchall()

    connection.close()

    return events

def delete_event(user_id, event_id):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM events
        WHERE event_id = ? AND user_id = ?
    """, (event_id, user_id))

    deleted = cursor.rowcount

    if deleted > 0:
        cursor.execute("""
            DELETE FROM reminder_logs
            WHERE event_id = ?
        """, (event_id,))

    connection.commit()
    connection.close()

    return deleted > 0


def update_event(user_id, event_id, title, event_type, event_date, description):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE events
        SET title = ?,
            event_type = ?,
            event_date = ?,
            description = ?
        WHERE event_id = ? AND user_id = ?
    """, (
        title,
        event_type,
        event_date,
        description,
        event_id,
        user_id
    ))

    updated = cursor.rowcount

    if updated > 0:
        cursor.execute("""
            DELETE FROM reminder_logs
            WHERE event_id = ?
        """, (event_id,))

    connection.commit()
    connection.close()

    return updated > 0

def get_all_events():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            events.user_id,
            events.event_id,
            courses.course_name,
            events.title,
            events.event_type,
            events.event_date,
            events.description
        FROM events
        JOIN courses
        ON events.course_id = courses.course_id
        ORDER BY events.event_date
    """)

    events = cursor.fetchall()
    connection.close()

    return events

def is_reminder_sent(event_id, reminder_key):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT 1
        FROM reminder_logs
        WHERE event_id = ? AND reminder_key = ?
    """, (event_id, reminder_key))

    result = cursor.fetchone()
    connection.close()

    return result is not None


def save_reminder_log(event_id, reminder_key):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO reminder_logs
        (event_id, reminder_key, sent_at)
        VALUES (?, ?, ?)
    """, (
        event_id,
        reminder_key,
        datetime.now(ZoneInfo("Asia/Tehran")).isoformat()
    ))

    connection.commit()
    saved = cursor.rowcount
    connection.close()

    return saved > 0