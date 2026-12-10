

import sqlite3
from contextlib import contextmanager


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE = "elearning.db"


@contextmanager
def get_connection():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==========================================
# CREATE DATABASE AND TABLES
# ==========================================

def create_database():

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('admin', 'teacher', 'student')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                learning_level TEXT DEFAULT 'Beginner'
            )
        """)

        student_columns = [
            column["name"]
            for column in cursor.execute(
                "PRAGMA table_info(students)"
            ).fetchall()
        ]

        if "user_id" not in student_columns:
            cursor.execute("""
                ALTER TABLE students
                ADD COLUMN user_id INTEGER REFERENCES users(id)
            """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_students_user_id
            ON students(user_id)
            WHERE user_id IS NOT NULL
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assessment_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                quiz_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                learning_level TEXT,
                FOREIGN KEY (student_id)
                    REFERENCES students(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lesson_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                lesson_name TEXT NOT NULL,
                completed INTEGER DEFAULT 1,
                FOREIGN KEY (student_id)
                    REFERENCES students(id),
                UNIQUE(student_id, lesson_name)
            )
        """)

        # Safe migration: add lesson_id without deleting old records.
        progress_columns = [
            column["name"]
            for column in cursor.execute(
                "PRAGMA table_info(lesson_progress)"
            ).fetchall()
        ]

        if "lesson_id" not in progress_columns:
            cursor.execute("""
                ALTER TABLE lesson_progress
                ADD COLUMN lesson_id INTEGER REFERENCES lessons(id)
            """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_lesson_progress_dynamic
            ON lesson_progress(student_id, lesson_id)
            WHERE lesson_id IS NOT NULL
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_rewards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                points INTEGER DEFAULT 0,
                achievement TEXT,
                FOREIGN KEY (student_id)
                    REFERENCES students(id),
                UNIQUE(student_id, achievement)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                teacher_id INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (teacher_id)
                    REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                learning_level TEXT DEFAULT 'Beginner',
                lesson_order INTEGER DEFAULT 1,
                FOREIGN KEY (course_id)
                    REFERENCES courses(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                FOREIGN KEY (lesson_id)
                    REFERENCES lessons(id)
            )
        """)

        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exercise_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                question_type TEXT DEFAULT 'multiple_choice',
                options TEXT,
                correct_answer TEXT NOT NULL,
                FOREIGN KEY (exercise_id)
                    REFERENCES exercises(id)
            )
        """)

        # Safe migration: add options to existing questions table.
        question_columns = [
            column["name"]
            for column in cursor.execute(
                "PRAGMA table_info(questions)"
            ).fetchall()
        ]

        if "options" not in question_columns:
            cursor.execute("""
                ALTER TABLE questions
                ADD COLUMN options TEXT
            """)

            

    print("Database and tables created successfully!")


# ==========================================
# USER ACCOUNT FUNCTIONS
# ==========================================

def create_user(full_name, email, password_hash, role):

    if role not in ("admin", "teacher", "student"):
        raise ValueError("Invalid user role.")

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            full_name,
            email.lower().strip(),
            password_hash,
            role
        ))

        return cursor.lastrowid


def get_user_by_email(email):

    with get_connection() as connection:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email.lower().strip(),)).fetchone()

        return dict(user) if user else None


def get_user_by_id(user_id):

    with get_connection() as connection:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        return dict(user) if user else None


def create_student_account(full_name, email, password_hash):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, 'student')
        """, (
            full_name,
            email.lower().strip(),
            password_hash
        ))

        user_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO students
            (student_name, score, learning_level, user_id)
            VALUES (?, 0, 'Beginner', ?)
        """, (
            full_name,
            user_id
        ))

        return user_id


def create_teacher_account(full_name, email, password_hash):

    return create_user(
        full_name,
        email,
        password_hash,
        "teacher"
    )


# ==========================================
# STUDENT FUNCTIONS
# ==========================================

def add_student(student_name, score, learning_level):

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO students
            (student_name, score, learning_level)
            VALUES (?, ?, ?)
        """, (
            student_name,
            score,
            learning_level
        ))

    print("Student saved successfully!")


def save_assessment_result(
    student_id,
    quiz_name,
    score,
    learning_level
):

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO assessment_results
            (student_id, quiz_name, score, learning_level)
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            quiz_name,
            score,
            learning_level
        ))

    print("Assessment result saved successfully!")


# ==========================================
# LESSON PROGRESS
# ==========================================

def save_lesson_progress(student_id, lesson_name):

    with get_connection() as connection:

        connection.execute("""
            INSERT OR IGNORE INTO lesson_progress
            (student_id, lesson_name, completed)
            VALUES (?, ?, 1)
        """, (
            student_id,
            lesson_name
        ))


def save_dynamic_lesson_progress(student_id, lesson_id):

    with get_connection() as connection:

        lesson = connection.execute("""
            SELECT id, title
            FROM lessons
            WHERE id = ?
        """, (lesson_id,)).fetchone()

        if lesson is None:
            raise ValueError("Lesson not found.")

        connection.execute("""
            INSERT OR IGNORE INTO lesson_progress
            (student_id, lesson_name, lesson_id, completed)
            VALUES (?, ?, ?, 1)
        """, (
            student_id,
            lesson["title"],
            lesson_id
        ))



def get_learning_progress(student_id):

    with get_connection() as connection:

        completed = connection.execute("""
            SELECT COUNT(*)
            FROM lesson_progress
            WHERE student_id = ?
            AND completed = 1
            AND lesson_id IS NOT NULL
        """, (student_id,)).fetchone()[0]

        total = connection.execute("""
            SELECT COUNT(*)
            FROM lessons
        """).fetchone()[0]

    progress = (
        (completed / total) * 100
        if total > 0 else 0
    )

    return completed, total, round(progress, 2)

# ==========================================
# LEARNING ANALYTICS
# ==========================================

def get_learning_analytics(student_id):

    with get_connection() as connection:

        result = connection.execute("""
            SELECT
                COUNT(*),
                AVG(score),
                MAX(score),
                MIN(score)
            FROM assessment_results
            WHERE student_id = ?
        """, (student_id,)).fetchone()

    return {
        "total_assessments": result[0],
        "average_score": round(result[1] or 0, 2),
        "highest_score": result[2] or 0,
        "lowest_score": result[3] or 0
    }


# ==========================================
# STUDENT REWARDS
# ==========================================

def add_reward_points(student_id, points, achievement):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT OR IGNORE INTO student_rewards
            (student_id, points, achievement)
            VALUES (?, ?, ?)
        """, (
            student_id,
            points,
            achievement
        ))

        return cursor.rowcount > 0


def get_student_rewards(student_id):

    with get_connection() as connection:

        result = connection.execute("""
            SELECT
                SUM(points),
                COUNT(*)
            FROM student_rewards
            WHERE student_id = ?
        """, (student_id,)).fetchone()

    return result[0] or 0, result[1]


def complete_lesson_with_reward(student_id, lesson_name):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT OR IGNORE INTO lesson_progress
            (student_id, lesson_name, completed)
            VALUES (?, ?, 1)
        """, (
            student_id,
            lesson_name
        ))

        if cursor.rowcount > 0:

            connection.execute("""
                INSERT OR IGNORE INTO student_rewards
                (student_id, points, achievement)
                VALUES (?, 10, ?)
            """, (
                student_id,
                f"Completed {lesson_name}"
            ))

    print("Legacy lesson completion processed!")


def complete_dynamic_lesson_with_reward(student_id, lesson_id):

    with get_connection() as connection:

        lesson = connection.execute("""
            SELECT id, title
            FROM lessons
            WHERE id = ?
        """, (lesson_id,)).fetchone()

        if lesson is None:
            raise ValueError("Lesson not found.")

        cursor = connection.execute("""
            INSERT OR IGNORE INTO lesson_progress
            (student_id, lesson_name, lesson_id, completed)
            VALUES (?, ?, ?, 1)
        """, (
            student_id,
            lesson["title"],
            lesson_id
        ))

        if cursor.rowcount > 0:

            connection.execute("""
                INSERT OR IGNORE INTO student_rewards
                (student_id, points, achievement)
                VALUES (?, 10, ?)
            """, (
                student_id,
                f"Completed lesson ID {lesson_id}"
            ))

        return cursor.rowcount > 0


# ==========================================
# COURSE MANAGEMENT
# ==========================================

def create_course(title, description, teacher_id):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO courses
            (title, description, teacher_id)
            VALUES (?, ?, ?)
        """, (
            title,
            description,
            teacher_id
        ))

        return cursor.lastrowid


def get_courses_by_teacher(teacher_id):

    with get_connection() as connection:

        courses = connection.execute("""
            SELECT *
            FROM courses
            WHERE teacher_id = ?
            ORDER BY created_at DESC
        """, (teacher_id,)).fetchall()

        return [dict(course) for course in courses]


def get_all_courses():

    with get_connection() as connection:

        courses = connection.execute("""
            SELECT *
            FROM courses
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(course) for course in courses]


def get_course_by_id(course_id):

    with get_connection() as connection:

        course = connection.execute("""
            SELECT *
            FROM courses
            WHERE id = ?
        """, (course_id,)).fetchone()

        return dict(course) if course else None


# ==========================================
# LESSON MANAGEMENT
# ==========================================

def create_lesson(
    course_id,
    title,
    content,
    learning_level="Beginner",
    lesson_order=1
):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO lessons
            (course_id, title, content, learning_level, lesson_order)
            VALUES (?, ?, ?, ?, ?)
        """, (
            course_id,
            title,
            content,
            learning_level,
            lesson_order
        ))

        return cursor.lastrowid


def get_lessons_by_course(course_id):

    with get_connection() as connection:

        lessons = connection.execute("""
            SELECT *
            FROM lessons
            WHERE course_id = ?
            ORDER BY lesson_order ASC, id ASC
        """, (course_id,)).fetchall()

        return [dict(lesson) for lesson in lessons]


def get_all_lessons():

    with get_connection() as connection:

        lessons = connection.execute("""
            SELECT
                lessons.*,
                courses.title AS course_title
            FROM lessons
            JOIN courses
                ON lessons.course_id = courses.id
            ORDER BY
                courses.title ASC,
                lessons.lesson_order ASC,
                lessons.id ASC
        """).fetchall()

        return [dict(lesson) for lesson in lessons]


def get_lesson_by_id(lesson_id):

    with get_connection() as connection:

        lesson = connection.execute("""
            SELECT *
            FROM lessons
            WHERE id = ?
        """, (lesson_id,)).fetchone()

        return dict(lesson) if lesson else None


def update_lesson(
    lesson_id,
    title,
    content,
    learning_level,
    lesson_order
):

    with get_connection() as connection:

        cursor = connection.execute("""
            UPDATE lessons
            SET title = ?,
                content = ?,
                learning_level = ?,
                lesson_order = ?
            WHERE id = ?
        """, (
            title,
            content,
            learning_level,
            lesson_order,
            lesson_id
        ))

        return cursor.rowcount > 0


def delete_lesson(lesson_id):

    with get_connection() as connection:

        exercises = connection.execute("""
            SELECT id
            FROM exercises
            WHERE lesson_id = ?
        """, (lesson_id,)).fetchall()

        exercise_ids = [
            exercise["id"]
            for exercise in exercises
        ]

        if exercise_ids:

            placeholders = ",".join(
                "?" for _ in exercise_ids
            )

            connection.execute(
                f"""
                DELETE FROM questions
                WHERE exercise_id IN ({placeholders})
                """,
                exercise_ids
            )

        connection.execute("""
            DELETE FROM exercises
            WHERE lesson_id = ?
        """, (lesson_id,))

        # Remove progress for this lesson only.
        connection.execute("""
            DELETE FROM lesson_progress
            WHERE lesson_id = ?
        """, (lesson_id,))

        cursor = connection.execute("""
            DELETE FROM lessons
            WHERE id = ?
        """, (lesson_id,))

        return cursor.rowcount > 0


# ==========================================
# EXERCISE MANAGEMENT
# ==========================================

def create_exercise(lesson_id, title, description):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO exercises
            (lesson_id, title, description)
            VALUES (?, ?, ?)
        """, (
            lesson_id,
            title,
            description
        ))

        return cursor.lastrowid


def get_exercises_by_lesson(lesson_id):

    with get_connection() as connection:

        exercises = connection.execute("""
            SELECT *
            FROM exercises
            WHERE lesson_id = ?
            ORDER BY id ASC
        """, (lesson_id,)).fetchall()

        return [dict(exercise) for exercise in exercises]


# ==========================================
# QUESTION MANAGEMENT
# ==========================================


def create_question(
    exercise_id,
    question_text,
    correct_answer,
    question_type="multiple_choice",
    options=None
):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO questions
            (
                exercise_id,
                question_text,
                question_type,
                options,
                correct_answer
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            exercise_id,
            question_text,
            question_type,
            options,
            correct_answer
        ))

        return cursor.lastrowid


def get_questions_by_exercise(exercise_id, include_answers=True):

    with get_connection() as connection:

        if include_answers:
            query = """
                SELECT *
                FROM questions
                WHERE exercise_id = ?
                ORDER BY id ASC
            """
        else:
            query = """
                SELECT
                    id,
                    exercise_id,
                    question_text,
                    question_type,
                    options
                FROM questions
                WHERE exercise_id = ?
                ORDER BY id ASC
            """

        questions = connection.execute(
            query,
            (exercise_id,)
        ).fetchall()

        return [dict(question) for question in questions]
def get_exercise_details(exercise_id):
    with get_connection() as connection:

        exercise = connection.execute("""
            SELECT *
            FROM exercises
            WHERE id = ?
        """, (exercise_id,)).fetchone()

        questions = connection.execute("""
            SELECT
                id,
                question_text,
                question_type,
                options,
                correct_answer
            FROM questions
            WHERE exercise_id = ?
            ORDER BY id ASC
        """, (exercise_id,)).fetchall()

        return {
            "exercise": dict(exercise) if exercise else None,
            "questions": [dict(q) for q in questions]
        }


# ==========================================
# INITIALIZE DATABASE
# ==========================================

if __name__ == "__main__":

    create_database()

    print("Database initialization completed!")


