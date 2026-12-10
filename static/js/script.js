

let score = 0;
let selectedStudentId = null;

let currentQuestion = 0;
let currentDifficulty = "medium";
let questionAnswered = false;
let quizQuestions = [];
let questionIndexes = {
    easy: 0,
    medium: 0,
    hard: 0
};

const TOTAL_QUESTIONS = 5;


// Question bank

const questionBank = {

    easy: [
        {
            question: "Which function displays output in Python?",
            options: [
                "A. input()",
                "B. print()",
                "C. display()"
            ],
            correct: 1,
            explanation: "print() is used to display output."
        },
        {
            question: "Which data type stores whole numbers?",
            options: [
                "A. int",
                "B. str",
                "C. bool"
            ],
            correct: 0,
            explanation: "int represents integer numbers."
        },
        {
            question: "What is the correct way to create a variable?",
            options: [
                "A. x == 10",
                "B. x = 10",
                "C. int x"
            ],
            correct: 1,
            explanation: "The assignment operator = assigns a value."
        },
        {
            question: "What is the result of 5 + 3?",
            options: [
                "A. 8",
                "B. 53",
                "C. 2"
            ],
            correct: 0,
            explanation: "5 + 3 equals 8."
        },
        {
            question: "Which value represents True or False?",
            options: [
                "A. String",
                "B. Boolean",
                "C. Float"
            ],
            correct: 1,
            explanation: "Boolean values are True and False."
        }
    ],

    medium: [
        {
            question: "Which keyword is used to define a function in Python?",
            options: [
                "A. function",
                "B. def",
                "C. define"
            ],
            correct: 1,
            explanation: "The def keyword defines a function."
        },
        {
            question: "What will this code display?  print(10 // 3)",
            options: [
                "A. 3",
                "B. 3.33",
                "C. 1"
            ],
            correct: 0,
            explanation: "// performs floor division."
        },
        {
            question: "Which keyword starts a conditional statement?",
            options: [
                "A. for",
                "B. if",
                "C. def"
            ],
            correct: 1,
            explanation: "The if keyword starts a conditional statement."
        },
        {
            question: "What is the output of len('Python')?",
            options: [
                "A. 5",
                "B. 6",
                "C. 7"
            ],
            correct: 1,
            explanation: "Python contains 6 characters."
        },
        {
            question: "Which data structure stores key-value pairs?",
            options: [
                "A. List",
                "B. Tuple",
                "C. Dictionary"
            ],
            correct: 2,
            explanation: "A dictionary stores data as key-value pairs."
        }
    ],

    hard: [
        {
            question: "What will this code display?  print(2 ** 3)",
            options: [
                "A. 6",
                "B. 8",
                "C. 9"
            ],
            correct: 1,
            explanation: "** is the exponentiation operator: 2 to the power of 3 is 8."
        },
        {
            question: "What is the output?  print([10, 20, 30][1])",
            options: [
                "A. 10",
                "B. 20",
                "C. 30"
            ],
            correct: 1,
            explanation: "List indexing starts at 0, so index 1 contains 20."
        },
        {
            question: "What does this function return?  def add(a, b): return a + b",
            options: [
                "A. The sum of a and b",
                "B. The difference",
                "C. Nothing"
            ],
            correct: 0,
            explanation: "The return statement sends back a + b."
        },
        {
            question: "What will this code display?  print(17 % 5)",
            options: [
                "A. 3",
                "B. 2",
                "C. 5"
            ],
            correct: 1,
            explanation: "% returns the remainder. The remainder of 17 divided by 5 is 2."
        },
        {
            question: "What is the output?  numbers = [1, 2, 3]; numbers.append(4); print(len(numbers))",
            options: [
                "A. 3",
                "B. 4",
                "C. 5"
            ],
            correct: 1,
            explanation: "append() adds 4 to the list, so its length becomes 4."
        }
    ]
};


// Load students from Flask database

async function loadStudents() {

    const studentSelect =
        document.getElementById("studentSelect");

    const startQuizBtn =
        document.getElementById("startQuizBtn");

    if (!studentSelect || !startQuizBtn) {
        console.error("Student selection elements were not found.");
        return;
    }

    try {

        const response = await fetch("/get_students");

        if (!response.ok) {
            throw new Error("Could not retrieve students.");
        }

        const students = await response.json();

        studentSelect.innerHTML =
            '<option value="">Choose a student</option>';

        students.forEach(student => {

            const option = document.createElement("option");

            option.value = student.id;
            option.textContent = student.name;

            studentSelect.appendChild(option);

        });

        startQuizBtn.disabled = students.length === 0;

        if (students.length === 0) {

            studentSelect.innerHTML =
                '<option value="">No students found</option>';

            startQuizBtn.disabled = true;

        }

    } catch (error) {

        console.error("Error loading students:", error);

        studentSelect.innerHTML =
            '<option value="">Failed to load students</option>';

        startQuizBtn.disabled = true;

    }

}


// Initialize dashboard

document.addEventListener("DOMContentLoaded", function () {

    console.log("Elevate Adaptive Assessment Engine is ready!");

    loadStudents();

    const studentSelect =
        document.getElementById("studentSelect");

    const startQuizBtn =
        document.getElementById("startQuizBtn");

    if (studentSelect) {

        studentSelect.addEventListener("change", function () {

            selectedStudentId = this.value || null;

            if (startQuizBtn) {
                startQuizBtn.disabled = !selectedStudentId;
            }

        });

    }

    if (startQuizBtn) {
        startQuizBtn.addEventListener("click", startQuiz);
    }

    const welcomeBtn =
        document.getElementById("welcomeBtn");

    if (welcomeBtn) {

        welcomeBtn.addEventListener("click", function () {

            const message =
                document.getElementById("welcomeMessage");

            if (message) {
                message.textContent =
                    "Welcome! Your learning journey starts here.";
            }

        });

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


// Start adaptive assessment

function startQuiz() {

    if (!selectedStudentId) {

        alert("Please select a student first!");
        return;

    }

    score = 0;
    currentQuestion = 0;
    currentDifficulty = "medium";
    questionAnswered = false;

    questionIndexes = {
        easy: 0,
        medium: 0,
        hard: 0
    };

    quizQuestions = [];

    const studentSelect =
        document.getElementById("studentSelect");

    const startQuizBtn =
        document.getElementById("startQuizBtn");

    studentSelect.disabled = true;
    startQuizBtn.disabled = true;

    showNextQuestion();

}


// Get a question from the selected difficulty

function getAdaptiveQuestion() {

    const questions =
        questionBank[currentDifficulty];

    const index =
        questionIndexes[currentDifficulty] % questions.length;

    questionIndexes[currentDifficulty]++;

    return questions[index];

}


// Display next question

function showNextQuestion() {

    if (currentQuestion >= TOTAL_QUESTIONS) {

        finishAssessment();
        return;

    }

    questionAnswered = false;

    const question =
        getAdaptiveQuestion();

    quizQuestions.push(question);

    const quizArea =
        document.getElementById("quizArea");

    quizArea.innerHTML = `

        <h3>Question ${currentQuestion + 1} of ${TOTAL_QUESTIONS}</h3>

        <p>
            Difficulty:
            <strong>${currentDifficulty.toUpperCase()}</strong>
        </p>

        <p>${question.question}</p>

        <div id="answerOptions"></div>

        <p id="quizFeedback"></p>

        <p id="scoreDisplay">
            Score: ${score} / ${TOTAL_QUESTIONS}
        </p>

        <button id="nextQuestionBtn"
                class="primary-button"
                style="display:none;">
            Next Question →
        </button>

        <div id="assessmentResult"></div>

    `;

    const optionsContainer =
        document.getElementById("answerOptions");

    question.options.forEach((option, index) => {

        const button =
            document.createElement("button");

        button.type = "button";
        button.textContent = option;
        button.className = "answer-button";

        button.addEventListener("click", function () {

            checkAdaptiveAnswer(index, question, optionsContainer);

        });

        optionsContainer.appendChild(button);

    });

}


// Check answer and adapt difficulty

function checkAdaptiveAnswer(
    selectedAnswer,
    question,
    optionsContainer
) {

    if (questionAnswered) {
        return;
    }

    questionAnswered = true;

    const feedback =
        document.getElementById("quizFeedback");

    const nextButton =
        document.getElementById("nextQuestionBtn");

    const answerButtons =
        optionsContainer.querySelectorAll("button");

    answerButtons.forEach(button => {
        button.disabled = true;
    });

    if (selectedAnswer === question.correct) {

        score++;

        feedback.textContent =
            "Correct! Excellent work!";

        feedback.style.color = "#249b70";

        // Move to a harder difficulty

        if (currentDifficulty === "easy") {

            currentDifficulty = "medium";

        } else if (currentDifficulty === "medium") {

            currentDifficulty = "hard";

        }

    } else {

        feedback.textContent =
            "Incorrect. " + question.explanation;

        feedback.style.color = "#dc5353";

        // Move to an easier difficulty

        if (currentDifficulty === "hard") {

            currentDifficulty = "medium";

        } else if (currentDifficulty === "medium") {

            currentDifficulty = "easy";

        }

    }

    document.getElementById("scoreDisplay").textContent =
        "Score: " + score + " / " + TOTAL_QUESTIONS;

    currentQuestion++;

    nextButton.style.display = "inline-block";

    if (currentQuestion >= TOTAL_QUESTIONS) {

        nextButton.textContent = "Finish Assessment";

    }

    nextButton.addEventListener("click", function () {

        showNextQuestion();

    }, { once: true });

}


// Calculate level and save assessment

async function finishAssessment() {

    let level;
    let recommendation;

    if (score <= 1) {

        level = "Beginner";

        recommendation =
            "Start with Python fundamentals, variables, data types, and basic programming exercises.";

    } else if (score <= 3) {

        level = "Intermediate";

        recommendation =
            "Continue practicing Python functions, conditions, loops, and data structures.";

    } else {

        level = "Advanced";

        recommendation =
            "Excellent performance! Continue with advanced Python concepts and practical projects.";

    }

    const quizArea =
        document.getElementById("quizArea");

    quizArea.innerHTML = `

        <h3>Assessment Completed!</h3>

        <p>Your Score: ${score} / ${TOTAL_QUESTIONS}</p>

        <p>Learning Level: <strong>${level}</strong></p>

        <p>Recommendation: ${recommendation}</p>

        <p id="databaseStatus">Saving your result...</p>

    `;

    try {

        const response = await fetch("/save_assessment", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                student_id: Number(selectedStudentId),

                quiz_name: "Adaptive Python Quiz",

                score: score,

                learning_level: level

            })

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.message || "Unable to save result."
            );

        }

        document.getElementById("databaseStatus").textContent =
            "Database: " + result.message;

    } catch (error) {

        document.getElementById("databaseStatus").textContent =
            "Saving failed: " + error.message;

        console.error("Assessment saving error:", error);

    } finally {

        const studentSelect =
            document.getElementById("studentSelect");

        const startQuizBtn =
            document.getElementById("startQuizBtn");

        if (studentSelect) {
            studentSelect.disabled = false;
        }

        if (startQuizBtn) {
            startQuizBtn.disabled = !selectedStudentId;
        }

    }

}

