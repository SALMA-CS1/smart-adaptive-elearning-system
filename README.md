
# Smart Adaptive E-Learning and Assessment System

A web-based learning and assessment platform built with Python, Flask, SQLite, HTML, CSS, and JavaScript.

## Overview

The **Smart Adaptive E-Learning and Assessment System** is a web-based platform designed to provide an interactive learning environment for students and an organized management environment for teachers and administrators.

Students can access educational content, complete online assessments, monitor their learning progress, and earn rewards for completing learning activities.

Teachers can manage courses, lessons, exercises, and assessment questions, while administrators can manage users and oversee the platform.

The project demonstrates the development of a web-based information system using a client-server architecture, database management, and backend/frontend integration.

## Features

- **User Authentication:** Secure user registration and login with password hashing.
- **Role-Based Access Control:** Different permissions for administrators, teachers, and students.
- **Student Management:** Add, view, edit, and manage student records.
- **Course Management:** Create and manage educational courses.
- **Lesson Management:** Create, edit, and organize course lessons.
- **Online Assessments:** Create exercises, add questions, and evaluate student answers.
- **Adaptive Learning:** Determine student learning levels based on assessment performance.
- **Learning Progress Tracking:** Monitor students' lesson completion.
- **Learning Analytics:** Present learning performance and assessment statistics.
- **Gamification System:** Award points for completing learning activities.
- **Interactive Dashboard:** Provide role-specific access to learning and management activities.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| Flask-Login | User authentication and session management |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Interactive functionality |

## Project Structure

```text
Smart_Adaptive_ELearning/
│
├── app.py
├── database.py
├── create_admin.py
├── requirements.txt
├── .gitignore
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── create_teacher.html
    ├── teacher_dashboard.html
    ├── courses.html
    ├── add_course.html
    ├── manage_lessons.html
    ├── add_lesson.html
    ├── edit_lesson.html
    ├── course_view.html
    ├── lesson_view.html
    ├── add_exercise.html
    ├── add_question.html
    ├── take_exercise.html
    ├── exercise_result.html
    ├── add_student.html
    ├── edit_student.html
    ├── students.html
    ├── assessment_results.html
    ├── learning_analytics.html
    ├── learning_progress.html
    ├── rewards.html
    └── python_course.html
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/SALMA-CS1/smart-adaptive-elearning-system.git
```

### 2. Navigate to the project directory

```bash
cd smart-adaptive-elearning-system
```

### 3. Install dependencies

Make sure Python is installed, then run:

```bash
pip install -r requirements.txt
```

### 4. Configure the Secret Key

The application requires a secret key for session security.

On Windows Command Prompt (CMD), configure it before starting the application:

```cmd
set SECRET_KEY=your-own-secret-key
```

Use a private secret key and never publish it in the repository.

### 5. Run the application

```bash
python app.py
```

### 6. Open the application

Visit the following address in your browser:

```text
http://127.0.0.1:5000
```

## Database

The application uses SQLite to store user accounts, student information, courses, lessons, exercises, assessment results, learning progress, and rewards.

The database is initialized automatically when the application starts.

Database files are excluded from Git using `.gitignore`.

## Project Goals

This project was developed as part of an **Information Systems Practice** course to apply concepts related to:

- Information system development.
- Client-server architecture.
- Database design and management.
- Backend and frontend integration.
- User authentication and authorization.
- Web application development.
- Software testing and implementation.

## Future Improvements

- More advanced personalized learning recommendations.
- Improved adaptive assessment algorithms.
- Expanded learning analytics and reporting.
- Enhanced user interface and accessibility.
- Deployment to a production hosting environment.

## Author

**Computer Science and Technology Student**

GitHub: [SALMA-CS1](https://github.com/SALMA-CS1)




