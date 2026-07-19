import sqlite3
import os

DB_NAME = "students.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Create students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            department TEXT NOT NULL,
            semester TEXT NOT NULL,
            profile_pic TEXT
        )
    ''')

    # 2. Create courses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            course_code TEXT PRIMARY KEY,
            course_name TEXT NOT NULL,
            credits INTEGER NOT NULL
        )
    ''')

    # 3. Create enrollments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            course_code TEXT,
            grade TEXT,
            gpa REAL,
            semester TEXT,
            FOREIGN KEY (student_id) REFERENCES students (student_id),
            FOREIGN KEY (course_code) REFERENCES courses (course_code),
            UNIQUE(student_id, course_code)
        )
    ''')

    # 4. Create notices table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')

    # Default Mock Data Input
    cursor.execute('SELECT COUNT(*) FROM courses')
    if cursor.fetchone()[0] == 0:
        default_courses = [
            ("CS101", "Introduction to Computer Science", 4),
            ("MATH101", "Calculus I", 3),
            ("PHY101", "Physics I", 3),
            ("ENG101", "English Composition", 3),
            ("CS201", "Data Structures & Algorithms", 4),
            ("CS202", "Database Management Systems", 4)
        ]
        cursor.executemany('INSERT INTO courses (course_code, course_name, credits) VALUES (?, ?, ?)', default_courses)

    cursor.execute('SELECT COUNT(*) FROM notices')
    if cursor.fetchone()[0] == 0:
        default_notices = [
            ("Campus Network Maintenance",
             "The university IT helpdesk has scheduled network maintenance on Saturday, June 20, 2026, from 2:00 AM to 6:00 AM. Student portal will be offline during this window.",
             "2026-06-18"),
            ("Mid-Term Assessment Schedule",
             "Mid-term examinations for the Summer 2026 semester will start on July 15, 2026. Please check your course-wise schedules in the academic notice board.",
             "2026-07-01")
        ]
        cursor.executemany('INSERT INTO notices (title, content, date) VALUES (?, ?, ?)', default_notices)

    conn.commit()
    conn.close()
    print("[INFO] Database reset & initialized with default tables successfully!")


if __name__ == '__main__':
    init_db()