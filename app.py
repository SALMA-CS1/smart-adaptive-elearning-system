from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from database import create_database, add_student, save_assessment_result, save_lesson_progress, get_learning_progress, get_learning_analytics, get_student_rewards, complete_lesson_with_reward
app = Flask(__name__)
create_database()


@app.route("/")
def home():
    return render_template("index.html")
@app.route("/learning_progress")
def learning_progress():

    completed, total, progress = get_learning_progress(3)

    return render_template(
        "learning_progress.html",
        completed=completed,
        total=total,
        progress=progress
    )
@app.route("/learning_analytics")
def learning_analytics():

    analytics = get_learning_analytics(3)

    average_performance = (analytics["average_score"] / 2) * 100

    return render_template(
        "learning_analytics.html",
        analytics=analytics,
        average_performance=average_performance
    )
@app.route("/rewards")
def rewards():

    total_points, total_achievements = get_student_rewards(3)

    return render_template(
        "rewards.html",
        total_points=total_points,
        total_achievements=total_achievements
    )
@app.route("/complete_lesson/<lesson_name>", methods=["POST"])
def complete_lesson(lesson_name):

    complete_lesson_with_reward(3, lesson_name)

    return redirect(url_for("learning_progress"))

@app.route("/python_course")
def python_course():
    return render_template("python_course.html")
@app.route("/add_student")
def add_student_route():

    add_student("Flask Test Student", 3, "Advanced")

    return "Student added successfully through Flask!"
@app.route("/students")
def students():

    connection = sqlite3.connect("elearning.db")

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")

    students_data = cursor.fetchall()

    connection.close()

    return render_template(
        "students.html",
        students=students_data
        
    )
@app.route("/add_student_form", methods=["GET", "POST"])
def add_student_form():

    if request.method == "POST":

        student_name = request.form["student_name"]
        score = int(request.form["score"])
        learning_level = request.form["learning_level"]

        add_student(student_name, score, learning_level)

        return redirect(url_for("students"))

    return render_template("add_student.html")
@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):

    connection = sqlite3.connect("elearning.db")

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("students"))

@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    if request.method == "POST":

        student_name = request.form["student_name"]
        score = int(request.form["score"])
        learning_level = request.form["learning_level"]

        cursor.execute("""
            UPDATE students
            SET student_name = ?, score = ?, learning_level = ?
            WHERE id = ?
        """, (student_name, score, learning_level, student_id))

        connection.commit()
        connection.close()

        return redirect(url_for("students"))

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    )

    student = cursor.fetchone()
    connection.close()

    if student is None:
        return "Student not found", 404

    return render_template("edit_student.html", student=student)
@app.route("/save_assessment", methods=["POST"])
def save_assessment():

    data = request.get_json()

    student_id = data.get("student_id")
    quiz_name = data.get("quiz_name")
    score = data.get("score")
    learning_level = data.get("learning_level")

    if not all([student_id, quiz_name, learning_level]) or score is None:
        return jsonify({"message": "Missing assessment data"}), 400

    try:
        student_id = int(student_id)
        score = int(score)

        connection = sqlite3.connect("elearning.db")
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM students WHERE id = ?",
            (student_id,)
        )

        student = cursor.fetchone()
        connection.close()

        if student is None:
            return jsonify({"message": "Student not found"}), 404

        save_assessment_result(
            student_id,
            quiz_name,
            score,
            learning_level
        )

        return jsonify({"message": "Assessment saved successfully!"})

    except (ValueError, TypeError):
        return jsonify({"message": "Invalid assessment data"}), 400
@app.route("/assessment_results")
def assessment_results():

    connection = sqlite3.connect("elearning.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            assessment_results.id,
            students.student_name,
            assessment_results.quiz_name,
            assessment_results.score,
            assessment_results.learning_level
        FROM assessment_results
        JOIN students
        ON assessment_results.student_id = students.id
        ORDER BY assessment_results.id DESC
    """)

    results = cursor.fetchall()

    connection.close()

    return render_template(
        "assessment_results.html",
        results=results
    )
if __name__ == "__main__":
    app.run(debug=True)
