




import os
import sqlite3
import json
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    abort,
    flash
)

from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import (
    create_database,
    create_student_account,
    create_teacher_account,
    get_user_by_email,
    get_user_by_id,
    add_student,
    save_assessment_result,
    get_learning_progress,
    get_learning_analytics,
    get_student_rewards,
    complete_lesson_with_reward,
    complete_dynamic_lesson_with_reward,

    create_course,
    get_courses_by_teacher,
    get_all_courses,
    get_course_by_id,

    create_lesson,
    get_lessons_by_course,
    get_all_lessons,
    get_lesson_by_id,
    update_lesson,
    delete_lesson,

    create_exercise,
    get_exercises_by_lesson,
    create_question,
    get_questions_by_exercise,
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================



app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "SECRET_KEY environment variable is not configured."
    )

DATABASE = "elearning.db"

ALLOWED_LESSONS = [
    "Lesson 01",
    "Lesson 02",
    "Lesson 03",
    "Lesson 04",
    "Lesson 05"
]

ALLOWED_LEVELS = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

create_database()


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# FLASK LOGIN CONFIGURATION
# ==========================================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


class User(UserMixin):

    def __init__(self, user_data):

        self.id = str(user_data["id"])
        self.full_name = user_data["full_name"]
        self.email = user_data["email"]
        self.role = user_data["role"]

    @property
    def student_id(self):

        connection = get_db_connection()

        try:
            student = connection.execute("""
                SELECT id
                FROM students
                WHERE user_id = ?
            """, (self.id,)).fetchone()

            return student["id"] if student else None

        finally:
            connection.close()


@login_manager.user_loader
def load_user(user_id):

    user_data = get_user_by_id(user_id)

    if user_data:
        return User(user_data)

    return None


# ==========================================
# ROLE PROTECTION
# ==========================================

def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if not current_user.is_authenticated:
                return redirect(url_for("login"))

            if current_user.role not in allowed_roles:
                abort(403)

            return function(*args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# COURSE OWNERSHIP PROTECTION
# ==========================================

def get_authorized_course(course_id):

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    if current_user.role == "admin":
        return course

    if current_user.role == "teacher":

        if str(course["teacher_id"]) != str(current_user.id):
            abort(403)

        return course

    abort(403)


def get_authorized_lesson(lesson_id):

    lesson = get_lesson_by_id(lesson_id)

    if lesson is None:
        abort(404)

    get_authorized_course(lesson["course_id"])

    return lesson


# ==========================================
# STUDENT FUNCTIONS
# ==========================================

def get_all_students():

    connection = get_db_connection()

    try:
        students = connection.execute("""
            SELECT id, student_name
            FROM students
            ORDER BY student_name
        """).fetchall()

        return students

    finally:
        connection.close()


def get_selected_student_id():

    if current_user.role == "student":

        student_id = current_user.student_id

        if student_id is None:
            abort(404)

        return student_id, [{
            "id": student_id,
            "student_name": current_user.full_name
        }]

    students = get_all_students()

    if not students:
        return None, students

    student_id = request.args.get(
        "student_id",
        type=int
    )

    if student_id is None:
        student_id = students[0]["id"]

    valid_ids = [
        student["id"]
        for student in students
    ]

    if student_id not in valid_ids:
        return None, students

    return student_id, students


# ==========================================
# HOME
# ==========================================

@app.route("/")
@login_required
def home():

    if current_user.role == "admin":

        courses = get_all_courses()

    elif current_user.role == "teacher":

        courses = get_courses_by_teacher(
            current_user.id
        )

    elif current_user.role == "student":

        courses = get_all_courses()

    else:
        abort(403)

    return render_template(
        "index.html",
        courses=courses
    )


# ==========================================
# STUDENT REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not full_name or not email or not password:
            return "Please complete all fields.", 400

        if len(password) < 8:
            return "Password must contain at least 8 characters.", 400

        if password != confirm_password:
            return "Passwords do not match.", 400

        if get_user_by_email(email):
            return "This email is already registered.", 400

        password_hash = generate_password_hash(password)

        try:
            create_student_account(
                full_name,
                email,
                password_hash
            )

        except sqlite3.IntegrityError:
            return "This email is already registered.", 400

        return redirect(url_for("login"))

    return render_template("register.html")


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        user_data = get_user_by_email(email)

        if (
            user_data
            and check_password_hash(
                user_data["password_hash"],
                password
            )
        ):

            user = User(user_data)
            login_user(user)

            return redirect(url_for("home"))

        return "Invalid email or password.", 401

    return render_template("login.html")


# ==========================================
# CREATE TEACHER ACCOUNT
# ADMIN ONLY
# ==========================================

@app.route(
    "/admin/create-teacher",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def create_teacher():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not full_name or not email or not password:
            flash("Please complete all fields.", "error")
            return redirect(url_for("create_teacher"))

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "error"
            )
            return redirect(url_for("create_teacher"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("create_teacher"))

        if get_user_by_email(email):
            flash(
                "This email is already registered.",
                "error"
            )
            return redirect(url_for("create_teacher"))

        password_hash = generate_password_hash(password)

        try:
            create_teacher_account(
                full_name,
                email,
                password_hash
            )

        except sqlite3.IntegrityError:
            flash(
                "This email is already registered.",
                "error"
            )
            return redirect(url_for("create_teacher"))

        flash(
            "Teacher account created successfully!",
            "success"
        )

        return redirect(url_for("create_teacher"))

    return render_template("create_teacher.html")


# ==========================================
# TEACHER DASHBOARD
# ==========================================

@app.route("/teacher/dashboard")
@login_required
@role_required("teacher")
def teacher_dashboard():

    connection = get_db_connection()

    try:

        student_count = connection.execute("""
            SELECT COUNT(*) AS total
            FROM students
        """).fetchone()["total"]

        assessment_count = connection.execute("""
            SELECT COUNT(*) AS total
            FROM assessment_results
        """).fetchone()["total"]

        recent_students = connection.execute("""
            SELECT id, student_name, learning_level
            FROM students
            ORDER BY id DESC
            LIMIT 5
        """).fetchall()

    finally:
        connection.close()

    courses = get_courses_by_teacher(current_user.id)

    return render_template(
        "teacher_dashboard.html",
        student_count=student_count,
        assessment_count=assessment_count,
        recent_students=recent_students,
        courses=courses
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    return redirect(url_for("login"))


# ==========================================
# GET STUDENTS API
# ==========================================

@app.route("/get_students")
@login_required
def get_students():

    if current_user.role == "student":

        student_id = current_user.student_id

        if student_id is None:
            return jsonify([])

        connection = get_db_connection()

        try:
            students = connection.execute("""
                SELECT id, student_name
                FROM students
                WHERE id = ?
            """, (student_id,)).fetchall()

        finally:
            connection.close()

    else:

        if current_user.role not in ("admin", "teacher"):
            abort(403)

        students = get_all_students()

    return jsonify([
        {
            "id": student["id"],
            "name": student["student_name"]
        }
        for student in students
    ])


# ==========================================
# LEARNING PROGRESS
# ==========================================

@app.route("/learning_progress")
@login_required
def learning_progress():

    student_id, students = get_selected_student_id()

    if not students:
        return "No students found.", 404

    if student_id is None:
        return "Invalid student selection.", 404

    completed, total, progress = get_learning_progress(
        student_id
    )

    return render_template(
        "learning_progress.html",
        completed=completed,
        total=total,
        progress=progress,
        student_id=student_id,
        students=students
    )


# ==========================================
# LEARNING ANALYTICS
# ==========================================

@app.route("/learning_analytics")
@login_required
def learning_analytics():

    student_id, students = get_selected_student_id()

    if not students or student_id is None:
        return "Student not found.", 404

    analytics = get_learning_analytics(student_id)

    average_performance = (
        analytics["average_score"] / 5
    ) * 100

    return render_template(
        "learning_analytics.html",
        analytics=analytics,
        average_performance=average_performance,
        student_id=student_id
    )


# ==========================================
# STUDENT REWARDS
# ==========================================

@app.route("/rewards")
@login_required
def rewards():

    student_id, students = get_selected_student_id()

    if not students or student_id is None:
        return "Student not found.", 404

    total_points, total_achievements = get_student_rewards(
        student_id
    )

    return render_template(
        "rewards.html",
        total_points=total_points,
        total_achievements=total_achievements,
        student_id=student_id
    )


# ==========================================
# PYTHON COURSE - LEGACY PAGE
# ==========================================

@app.route("/python_course")
@login_required
def python_course():

    if current_user.role == "student":

        student_id = current_user.student_id

        if student_id is None:
            abort(404)

        students = [{
            "id": student_id,
            "student_name": current_user.full_name
        }]

        selected_student_id = student_id

    else:

        if current_user.role not in ("admin", "teacher"):
            abort(403)

        students = get_all_students()

        selected_student_id = request.args.get(
            "student_id",
            type=int
        )

        valid_ids = [
            student["id"]
            for student in students
        ]

        if selected_student_id not in valid_ids:
            selected_student_id = None

    return render_template(
        "python_course.html",
        students=students,
        selected_student_id=selected_student_id
    )


# ==========================================
# COURSE MANAGEMENT
# ==========================================

@app.route("/courses")
@login_required
@role_required("teacher", "admin")
def courses():

    if current_user.role == "admin":
        course_list = get_all_courses()
    else:
        course_list = get_courses_by_teacher(current_user.id)

    return render_template(
        "courses.html",
        courses=course_list
    )


# ==========================================
# CREATE COURSE
# ==========================================

@app.route(
    "/courses/create",
    methods=["GET", "POST"]
)
@login_required
@role_required("teacher")
def add_course():

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not title:
            flash("Course title is required.", "error")
            return redirect(url_for("add_course"))

        create_course(
            title,
            description,
            current_user.id
        )

        flash("Course created successfully!", "success")

        return redirect(url_for("courses"))

    return render_template("add_course.html")


# ==========================================
# MANAGE COURSE LESSONS
# ==========================================

@app.route("/courses/<int:course_id>/lessons")
@login_required
@role_required("teacher", "admin")
def manage_lessons(course_id):

    course = get_authorized_course(course_id)

    lessons = get_lessons_by_course(course_id)

    return render_template(
        "manage_lessons.html",
        course=course,
        lessons=lessons
    )


# ==========================================
# ADD LESSON
# ==========================================

@app.route(
    "/courses/<int:course_id>/lessons/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("teacher", "admin")
def add_lesson_route(course_id):

    course = get_authorized_course(course_id)

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        content = request.form.get(
            "content", ""
        ).strip()

        learning_level = request.form.get(
            "learning_level",
            "Beginner"
        )

        try:
            lesson_order = int(
                request.form.get("lesson_order", 1)
            )
        except (ValueError, TypeError):
            return "Invalid lesson order.", 400

        if not title:
            flash("Lesson title is required.", "error")
            return redirect(
                url_for("add_lesson_route", course_id=course_id)
            )

        if learning_level not in ALLOWED_LEVELS:
            return "Invalid learning level.", 400

        if lesson_order < 1:
            return "Lesson order must be positive.", 400

        create_lesson(
            course_id,
            title,
            content,
            learning_level,
            lesson_order
        )

        flash("Lesson added successfully!", "success")

        return redirect(
            url_for("manage_lessons", course_id=course_id)
        )

    return render_template(
        "add_lesson.html",
        course=course
    )


# ==========================================
# EDIT LESSON
# ==========================================

@app.route(
    "/lessons/<int:lesson_id>/edit",
    methods=["GET", "POST"]
)
@login_required
@role_required("teacher", "admin")
def edit_lesson_route(lesson_id):

    lesson = get_authorized_lesson(lesson_id)

    course_id = lesson["course_id"]

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        content = request.form.get(
            "content", ""
        ).strip()

        learning_level = request.form.get(
            "learning_level",
            "Beginner"
        )

        try:
            lesson_order = int(
                request.form.get("lesson_order", 1)
            )
        except (ValueError, TypeError):
            return "Invalid lesson order.", 400

        if not title:
            flash("Lesson title is required.", "error")
            return redirect(
                url_for("edit_lesson_route", lesson_id=lesson_id)
            )

        if learning_level not in ALLOWED_LEVELS:
            return "Invalid learning level.", 400

        if lesson_order < 1:
            return "Lesson order must be positive.", 400

        update_lesson(
            lesson_id,
            title,
            content,
            learning_level,
            lesson_order
        )

        flash("Lesson updated successfully!", "success")

        return redirect(
            url_for("manage_lessons", course_id=course_id)
        )

    return render_template(
        "edit_lesson.html",
        lesson=lesson
    )


# ==========================================
# DELETE LESSON
# ==========================================

@app.route(
    "/lessons/<int:lesson_id>/delete",
    methods=["POST"]
)
@login_required
@role_required("teacher", "admin")
def delete_lesson_route(lesson_id):

    lesson = get_authorized_lesson(lesson_id)

    course_id = lesson["course_id"]

    delete_lesson(lesson_id)

    flash("Lesson deleted successfully!", "success")

    return redirect(
        url_for("manage_lessons", course_id=course_id)
    )


# ==========================================
# VIEW COURSE CONTENT
# ==========================================

@app.route("/courses/<int:course_id>/view")
@login_required
def view_course(course_id):

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    if current_user.role == "teacher":

        if str(course["teacher_id"]) != str(current_user.id):
            abort(403)

    elif current_user.role not in ("student", "admin"):
        abort(403)

    lessons = get_lessons_by_course(course_id)

    return render_template(
        "course_view.html",
        course=course,
        lessons=lessons
    )


# ==========================================
# VIEW INDIVIDUAL LESSON
# STUDENT, COURSE OWNER OR ADMIN
# ==========================================

@app.route("/lessons/<int:lesson_id>/view")
@login_required
def view_lesson(lesson_id):

    lesson = get_lesson_by_id(lesson_id)

    if lesson is None:
        abort(404)

    course = get_course_by_id(lesson["course_id"])

    if course is None:
        abort(404)

    if current_user.role == "teacher":

        if str(course["teacher_id"]) != str(current_user.id):
            abort(403)

    elif current_user.role not in ("student", "admin"):
        abort(403)

    # Retrieve exercises for this lesson
    exercises = get_exercises_by_lesson(lesson_id)

    return render_template(
        "lesson_view.html",
        lesson=lesson,
        course=course,
        exercises=exercises
    )


# ==========================================
# CREATE EXERCISE
# ==========================================

@app.route(
    "/lessons/<int:lesson_id>/exercises/create",
    methods=["GET", "POST"]
)
@login_required
@role_required("teacher", "admin")
def create_exercise_route(lesson_id):

    lesson = get_authorized_lesson(lesson_id)

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not title:
            flash("Exercise title is required.", "error")
            return redirect(
                url_for(
                    "create_exercise_route",
                    lesson_id=lesson_id
                )
            )

        exercise_id = create_exercise(
            lesson_id,
            title,
            description
        )

        flash(
            "Exercise created successfully! Now add your questions.",
            "success"
        )

        return redirect(
            url_for(
                "add_question_route",
                exercise_id=exercise_id
            )
        )

    return render_template(
        "add_exercise.html",
        lesson=lesson
    )


# ==========================================
# STUDENT TAKE EXERCISE AND SUBMIT ANSWERS
# ==========================================

@app.route(
    "/student/exercises/<int:exercise_id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("student")
def take_exercise_route(exercise_id):

    connection = get_db_connection()

    try:
        exercise = connection.execute("""
            SELECT *
            FROM exercises
            WHERE id = ?
        """, (exercise_id,)).fetchone()

    finally:
        connection.close()

    if exercise is None:
        abort(404)

    if request.method == "GET":

        questions = get_questions_by_exercise(
            exercise_id,
            include_answers=False
        )

        for question in questions:

            question["options"] = json.loads(
                question["options"]
            ) if question["options"] else []

        return render_template(
            "take_exercise.html",
            exercise=exercise,
            questions=questions
        )

    questions = get_questions_by_exercise(
        exercise_id,
        include_answers=True
    )

    total_questions = len(questions)

    if total_questions == 0:
        return "This exercise has no questions.", 400

    correct_count = 0

    for question in questions:

        selected_answer = request.form.get(
            f"question_{question['id']}",
            ""
        )

        options = json.loads(
            question["options"]
        ) if question["options"] else []

        if (
            selected_answer in options
            and selected_answer == question["correct_answer"]
        ):
            correct_count += 1

    percentage = (
        correct_count / total_questions
    ) * 100

    score = int((percentage / 20) + 0.5)

    if percentage < 50:
        learning_level = "Beginner"

    elif percentage < 80:
        learning_level = "Intermediate"

    else:
        learning_level = "Advanced"

    student_id = current_user.student_id

    if student_id is None:
        return "Student account not linked.", 404

    save_assessment_result(
        student_id,
        exercise["title"],
        score,
        learning_level
    )

    return render_template(
        "exercise_result.html",
        exercise=exercise,
        correct_count=correct_count,
        total_questions=total_questions,
        percentage=round(percentage, 1),
        score=score,
        learning_level=learning_level
    )


# ==========================================
# ADD QUESTION TO EXERCISE
# ==========================================

@app.route(
    "/exercises/<int:exercise_id>/questions/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("teacher", "admin")
def add_question_route(exercise_id):

    connection = get_db_connection()

    try:

        exercise = connection.execute("""
            SELECT
                exercises.*,
                lessons.course_id
            FROM exercises
            JOIN lessons
                ON exercises.lesson_id = lessons.id
            WHERE exercises.id = ?
        """, (exercise_id,)).fetchone()

    finally:
        connection.close()

    if exercise is None:
        abort(404)

    lesson = get_authorized_lesson(
        exercise["lesson_id"]
    )

    if request.method == "POST":

        question_text = request.form.get(
            "question_text", ""
        ).strip()

        option_a = request.form.get(
            "option_a", ""
        ).strip()

        option_b = request.form.get(
            "option_b", ""
        ).strip()

        option_c = request.form.get(
            "option_c", ""
        ).strip()

        option_d = request.form.get(
            "option_d", ""
        ).strip()

        correct_answer = request.form.get(
            "correct_answer", ""
        ).strip()

        options = [
            option_a,
            option_b,
            option_c,
            option_d
        ]

        if (
            not question_text
            or any(not option for option in options)
        ):
            flash(
                "Please complete all question fields.",
                "error"
            )

            return redirect(
                url_for(
                    "add_question_route",
                    exercise_id=exercise_id
                )
            )

        if correct_answer not in options:
            flash(
                "Select a valid correct answer.",
                "error"
            )

            return redirect(
                url_for(
                    "add_question_route",
                    exercise_id=exercise_id
                )
            )

        create_question(
            exercise_id,
            question_text,
            correct_answer,
            "multiple_choice",
            json.dumps(options)
        )

        flash(
            "Question added successfully!",
            "success"
        )

        return redirect(
            url_for(
                "add_question_route",
                exercise_id=exercise_id
            )
        )

    return render_template(
        "add_question.html",
        exercise=exercise,
        lesson=lesson
    )


# ==========================================
# COMPLETE LEGACY LESSON
# ==========================================

@app.route(
    "/complete_lesson/<lesson_name>",
    methods=["POST"]
)
@login_required
@role_required("student")
def complete_lesson(lesson_name):

    if lesson_name not in ALLOWED_LESSONS:
        return "Invalid lesson.", 400

    student_id = current_user.student_id

    if student_id is None:
        return "Student account not linked.", 404

    complete_lesson_with_reward(
        student_id,
        lesson_name
    )

    return redirect(
        url_for("learning_progress")
    )


# ==========================================
# COMPLETE DYNAMIC LESSON
# ==========================================

@app.route(
    "/complete_dynamic_lesson/<int:lesson_id>",
    methods=["POST"]
)
@login_required
@role_required("student")
def complete_dynamic_lesson(lesson_id):

    student_id = current_user.student_id

    if student_id is None:
        return "Student account not linked.", 404

    lesson = get_lesson_by_id(lesson_id)

    if lesson is None:
        abort(404)

    reward_added = complete_dynamic_lesson_with_reward(
        student_id,
        lesson_id
    )

    if reward_added:
        flash(
            "Lesson completed! You earned 10 points.",
            "success"
        )

    else:
        flash(
            "You have already completed this lesson.",
            "info"
        )

    return redirect(
        url_for("view_lesson", lesson_id=lesson_id)
    )


# ==========================================
# DISPLAY STUDENTS
# ==========================================

@app.route("/students")
@login_required
@role_required("admin", "teacher")
def students():

    connection = get_db_connection()

    try:
        students_data = connection.execute("""
            SELECT *
            FROM students
            ORDER BY id DESC
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "students.html",
        students=students_data
    )


# ==========================================
# ADD STUDENT FORM
# ==========================================

@app.route(
    "/add_student_form",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "teacher")
def add_student_form():

    if request.method == "POST":

        student_name = request.form.get(
            "student_name", ""
        ).strip()

        try:
            score = int(
                request.form.get("score")
            )

        except (ValueError, TypeError):
            return "Invalid score.", 400

        learning_level = request.form.get(
            "learning_level",
            ""
        )

        if not student_name or not 0 <= score <= 5:
            return "Invalid student information.", 400

        if learning_level not in ALLOWED_LEVELS:
            return "Invalid learning level.", 400

        add_student(
            student_name,
            score,
            learning_level
        )

        return redirect(
            url_for("students")
        )

    return render_template(
        "add_student.html"
    )


# ==========================================
# DELETE STUDENT
# ==========================================

@app.route(
    "/delete_student/<int:student_id>",
    methods=["POST"]
)
@login_required
@role_required("admin", "teacher")
def delete_student(student_id):

    connection = get_db_connection()

    try:

        connection.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,)
        )

        connection.commit()

    except sqlite3.IntegrityError:

        connection.rollback()

        return (
            "This student has related learning records "
            "and cannot be deleted yet.",
            400
        )

    finally:
        connection.close()

    return redirect(
        url_for("students")
    )


# ==========================================
# EDIT STUDENT
# ==========================================

@app.route(
    "/edit_student/<int:student_id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "teacher")
def edit_student(student_id):

    connection = get_db_connection()

    if request.method == "POST":

        student_name = request.form.get(
            "student_name",
            ""
        ).strip()

        try:
            score = int(
                request.form.get("score")
            )

        except (ValueError, TypeError):
            connection.close()
            return "Invalid score.", 400

        learning_level = request.form.get(
            "learning_level",
            ""
        )

        if (
            not student_name
            or not 0 <= score <= 5
            or learning_level not in ALLOWED_LEVELS
        ):
            connection.close()
            return "Invalid student information.", 400

        connection.execute("""
            UPDATE students
            SET student_name = ?,
                score = ?,
                learning_level = ?
            WHERE id = ?
        """, (
            student_name,
            score,
            learning_level,
            student_id
        ))

        connection.commit()
        connection.close()

        return redirect(
            url_for("students")
        )

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    connection.close()

    if student is None:
        return "Student not found.", 404

    return render_template(
        "edit_student.html",
        student=student
    )


# ==========================================
# SAVE ASSESSMENT
# LEGACY API
# ==========================================

@app.route(
    "/save_assessment",
    methods=["POST"]
)
@login_required
@role_required("student")
def save_assessment():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Missing assessment data"
        }), 400

    quiz_name = data.get("quiz_name")
    score = data.get("score")
    learning_level = data.get("learning_level")

    if (
        not quiz_name
        or not learning_level
        or score is None
    ):
        return jsonify({
            "message": "Missing assessment data"
        }), 400

    try:
        score = int(score)

    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid assessment score"
        }), 400

    if learning_level not in ALLOWED_LEVELS:
        return jsonify({
            "message": "Invalid learning level"
        }), 400

    if not 0 <= score <= 5:
        return jsonify({
            "message": "Score must be between 0 and 5"
        }), 400

    student_id = current_user.student_id

    if student_id is None:
        return jsonify({
            "message": "Student account not linked"
        }), 404

    save_assessment_result(
        student_id,
        quiz_name,
        score,
        learning_level
    )

    return jsonify({
        "message": "Assessment saved successfully!"
    })


# ==========================================
# ASSESSMENT RESULTS
# ADMIN AND TEACHER
# ==========================================

@app.route("/assessment_results")
@login_required
@role_required("admin", "teacher")
def assessment_results():

    connection = get_db_connection()

    try:
        results = connection.execute("""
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
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "assessment_results.html",
        results=results
    )


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(403)
def forbidden(error):

    return (
        "You do not have permission to access this page.",
        403
    )


@app.errorhandler(404)
def page_not_found(error):

    return "Page not found.", 404


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=False)

