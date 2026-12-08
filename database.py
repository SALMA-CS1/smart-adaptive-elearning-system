import sqlite3




def create_database():

    connection = sqlite3.connect("elearning.db")

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            learning_level TEXT DEFAULT 'Beginner'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessment_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            quiz_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            learning_level TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lesson_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            lesson_name TEXT NOT NULL,
            completed INTEGER DEFAULT 1,
            FOREIGN KEY (student_id) REFERENCES students(id),
            UNIQUE(student_id, lesson_name)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_rewards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            points INTEGER DEFAULT 0,
            achievement TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id),
            UNIQUE(student_id, achievement)
        )
    """)
    connection.commit()
    connection.close()


def add_student(student_name, score, learning_level):

    connection = sqlite3.connect("elearning.db")

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO students (student_name, score, learning_level)
        VALUES (?, ?, ?)
    """, (student_name, score, learning_level))

    connection.commit()
    connection.close()

    print("Student saved successfully!")


def save_assessment_result(student_id, quiz_name, score, learning_level):

    connection = sqlite3.connect("elearning.db")

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO assessment_results
        (student_id, quiz_name, score, learning_level)
        VALUES (?, ?, ?, ?)
    """, (student_id, quiz_name, score, learning_level))

    connection.commit()
    connection.close()

    print("Assessment result saved successfully!")
def save_lesson_progress(student_id, lesson_name):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO lesson_progress
        (student_id, lesson_name, completed)
        VALUES (?, ?, 1)
    """, (student_id, lesson_name))

    connection.commit()
    connection.close()

    print("Lesson progress saved successfully!")
def get_learning_progress(student_id):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM lesson_progress
        WHERE student_id = ? AND completed = 1
    """, (student_id,))

    completed_lessons = cursor.fetchone()[0]

    total_lessons = 5

    progress = (completed_lessons / total_lessons) * 100

    connection.close()

    return completed_lessons, total_lessons, progress
def get_learning_analytics(student_id):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            AVG(score),
            MAX(score),
            MIN(score)
        FROM assessment_results
        WHERE student_id = ?
    """, (student_id,))

    result = cursor.fetchone()

    connection.close()

    total_assessments = result[0]
    average_score = result[1] or 0
    highest_score = result[2] or 0
    lowest_score = result[3] or 0

    return {
        "total_assessments": total_assessments,
        "average_score": round(average_score, 2),
        "highest_score": highest_score,
        "lowest_score": lowest_score
    }
if __name__ == "__main__":
    create_database()
    print("Database created successfully!")

def add_reward_points(student_id, points, achievement):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO student_rewards
        (student_id, points, achievement)
        VALUES (?, ?, ?)
    """, (student_id, points, achievement))

    connection.commit()
    connection.close()

    print("Reward points saved successfully!")

def get_student_rewards(student_id):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(points), COUNT(*)
        FROM student_rewards
        WHERE student_id = ?
    """, (student_id,))

    result = cursor.fetchone()

    total_points = result[0] or 0
    total_achievements = result[1]

    connection.close()

    return total_points, total_achievements

def complete_lesson_with_reward(student_id, lesson_name):

    save_lesson_progress(student_id, lesson_name)

    achievement = f"Completed {lesson_name}"

    add_reward_points(student_id, 10, achievement)

    print("Lesson completed and reward processed successfully!")
