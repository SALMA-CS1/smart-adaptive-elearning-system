

let score = 0;
let question1Answered = false;
let question2Answered = false;

document.addEventListener("DOMContentLoaded", function () {

    console.log("Elevate Adaptive Assessment Engine is ready!");

    const welcomeBtn = document.getElementById("welcomeBtn");

    if (welcomeBtn) {
        welcomeBtn.addEventListener("click", function () {
            document.getElementById("welcomeMessage").textContent =
                "Welcome! Your learning journey starts here.";
        });
    }

    const startQuizBtn = document.getElementById("startQuizBtn");

    if (startQuizBtn) {
        startQuizBtn.addEventListener("click", startQuiz);
    }
});


// Learning modules

function explorePython() {
    document.getElementById("pythonMessage").textContent =
        "Welcome to Python Programming! Start learning today.";
}

function exploreDatabase() {
    document.getElementById("databaseMessage").textContent =
        "Welcome to Database Systems! Learn SQL and database fundamentals.";
}

function exploreWeb() {
    document.getElementById("webMessage").textContent =
        "Welcome to Web Development! Learn HTML, CSS, and JavaScript.";
}


// Start assessment

function startQuiz() {

    score = 0;
    question1Answered = false;
    question2Answered = false;

    const quizArea = document.getElementById("quizArea");

    quizArea.innerHTML = `
        <h3>Question 1 of 2</h3>

        <p>Which keyword is used to define a function in Python?</p>

        <button onclick="checkAnswer('A')">A. function</button>
        <button onclick="checkAnswer('B')">B. def</button>
        <button onclick="checkAnswer('C')">C. define</button>

        <p id="quizFeedback"></p>
        <p id="scoreDisplay">Score: 0 / 2</p>

        <div id="question2" style="display: none;">

            <h3>Question 2 of 2</h3>

            <p>Which data type stores True or False values?</p>

            <button onclick="checkSecondAnswer('A')">A. String</button>
            <button onclick="checkSecondAnswer('B')">B. Boolean</button>
            <button onclick="checkSecondAnswer('C')">C. Integer</button>

        </div>

        <div id="assessmentResult"></div>
    `;
}


// Check first answer

function checkAnswer(answer) {

    if (question1Answered) {
        return;
    }

    question1Answered = true;

    const feedback = document.getElementById("quizFeedback");

    if (answer === "B") {
        score++;
        feedback.textContent = "Correct! Well done!";
        feedback.style.color = "#249b70";
    } else {
        feedback.textContent = "Incorrect. The correct answer is B. def.";
        feedback.style.color = "#dc5353";
    }

    document.getElementById("scoreDisplay").textContent =
        "Score: " + score + " / 2";

    document.getElementById("question2").style.display = "block";
}


// Check second answer

async function checkSecondAnswer(answer) {

    if (question2Answered) {
        return;
    }

    question2Answered = true;

    const feedback = document.getElementById("quizFeedback");

    if (answer === "B") {
        score++;
        feedback.textContent = "Correct! Excellent work!";
        feedback.style.color = "#249b70";
    } else {
        feedback.textContent = "Incorrect. The correct answer is B. Boolean.";
        feedback.style.color = "#dc5353";
    }

    document.getElementById("scoreDisplay").textContent =
        "Score: " + score + " / 2";

    finishAssessment();
}


// Calculate level and recommendation

async function finishAssessment() {

    let level;
    let recommendation;

    if (score === 0) {

        level = "Beginner";

        recommendation =
            "Start with Python fundamentals, variables, and basic data types.";

    } else if (score === 1) {

        level = "Intermediate";

        recommendation =
            "Review the topics you missed and practice Python functions and data types.";

    } else {

        level = "Advanced";

        recommendation =
            "Excellent performance! Continue with Python functions, collections, and practical projects.";
    }

    const assessmentResult =
        document.getElementById("assessmentResult");

    assessmentResult.innerHTML = `
        <h3>Assessment Completed!</h3>
        <p>Your Score: ${score} / 2</p>
        <p>Learning Level: ${level}</p>
        <p>Recommendation: ${recommendation}</p>
        <p id="databaseStatus">Saving your result...</p>
    `;

    // Save result in SQLite

    try {

        const response = await fetch("/save_assessment", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                student_id: 3,
                quiz_name: "Python Quiz",
                score: score,
                learning_level: level
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to save result.");
        }

        document.getElementById("databaseStatus").textContent =
            "Database: " + result.message;

    } catch (error) {

        document.getElementById("databaseStatus").textContent =
            "Saving failed: " + error.message;

        console.error("Assessment saving error:", error);
    }
}
