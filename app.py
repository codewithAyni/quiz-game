from flask import Flask, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "quiz_secret"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="tahoor@ayna"
)

cursor = db.cursor(buffered=True)

cursor.execute("CREATE DATABASE IF NOT EXISTS quiz_app")
cursor.execute("USE quiz_app")

# USERS
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(50)
)
""")

# QUESTIONS
cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    option4 TEXT,
    answer TEXT,
    type VARCHAR(20)
)
""")

# REPORTS
cursor.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    quiz_type VARCHAR(20),
    score INT,
    total INT,
    status VARCHAR(20),
    quiz_time DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# HEADER
TAILWIND_HEADER = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<script src="https://cdn.tailwindcss.com"></script>
<title>Quiz App</title>

<style>
body{
    background: linear-gradient(rgba(15,23,42,0.85), rgba(15,23,42,0.85)),
    url('https://images.unsplash.com/photo-1523240795612-9a054b0db644');
    background-size: cover;
}
.glass{
    background: rgba(255,255,255,0.10);
    backdrop-filter: blur(14px);
}
</style>
</head>

<body class="min-h-screen flex items-center justify-center p-6">

<div class="glass p-8 rounded-3xl w-full max-w-6xl text-white">

<div class="text-center text-cyan-300 font-bold mb-3">
Made by Qurat ul Ain & Tahoor Fatima
</div>
"""

TAILWIND_FOOTER = "</div></body></html>"

# ================= LOGIN (FIXED UI ONLY) =================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        u = request.form["username"]
        p = request.form["password"]

        if u == "root" and p == "tahoor@ayna":
            session["admin"] = True
            session["user"] = u
            return redirect(url_for("menu"))

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (u, p))

        if cursor.fetchone():
            session["admin"] = False
            session["user"] = u
            return redirect(url_for("menu"))

        return "Invalid Login"

    return TAILWIND_HEADER + """
    <div class="text-center">

        <h1 class="text-4xl font-bold mb-6">Login</h1>

        <form method="POST" class="space-y-4 max-w-md mx-auto">

            <input name="username"
            placeholder="Enter Username"
            class="w-full p-3 rounded-lg text-black">

            <input name="password"
            type="password"
            placeholder="Enter Password"
            class="w-full p-3 rounded-lg text-black">

            <button class="w-full bg-cyan-500 hover:bg-cyan-600 py-3 rounded-lg font-bold">
                Login
            </button>

        </form>

        <a href="/register" class="block mt-4 text-cyan-300 hover:text-white">
            Create New Account
        </a>

    </div>
    """ + TAILWIND_FOOTER


# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        u = request.form["username"]
        p = request.form["password"]

        cursor.execute("INSERT INTO users(username,password) VALUES(%s,%s)", (u, p))
        db.commit()

        return redirect(url_for("login"))

    return TAILWIND_HEADER + """
    <div class="text-center">

        <h1 class="text-4xl font-bold mb-6">Register</h1>

        <form method="POST" class="space-y-4 max-w-md mx-auto">

            <input name="username" class="w-full p-3 rounded-lg text-black" placeholder="Username">
            <input name="password" class="w-full p-3 rounded-lg text-black" placeholder="Password">

            <button class="w-full bg-green-500 hover:bg-green-600 py-3 rounded-lg font-bold">
                Register
            </button>

        </form>

    </div>
    """ + TAILWIND_FOOTER


# ================= MENU =================
@app.route("/menu")
def menu():

    admin = session.get("admin", False)

    html = TAILWIND_HEADER + f"""
    <div class="text-center mb-6">
        <h1 class="text-4xl font-bold">Welcome {session.get("user")}</h1>
    </div>

    <div class="grid md:grid-cols-2 gap-4 text-center">

        <a href="/quiz/MCQ" class="bg-blue-500 p-4 rounded-lg font-bold">
            Start MCQ Quiz
        </a>

        <a href="/quiz/TF" class="bg-purple-500 p-4 rounded-lg font-bold">
            Start True/False Quiz
        </a>

    </div>
    """

    if admin:
        html += """
        <div class="text-center mt-6 space-x-2">

            <a href="/add/MCQ" class="bg-cyan-500 px-4 py-2 rounded">Add MCQ</a>
            <a href="/add/TF" class="bg-cyan-500 px-4 py-2 rounded">Add TF</a>
            <a href="/report" class="bg-yellow-500 px-4 py-2 rounded">Reports</a>

        </div>
        """

    html += """
    <div class="text-center mt-6">
        <a href="/logout" class="bg-red-500 px-4 py-2 rounded">Logout</a>
    </div>
    """ + TAILWIND_FOOTER

    return html


# ================= ADD QUESTION =================
@app.route("/add/<qtype>", methods=["GET","POST"])
def add_question(qtype):

    if not session.get("admin"):
        return "Access Denied"

    if request.method == "POST":

        q = request.form["question"]
        o1 = request.form["o1"]
        o2 = request.form["o2"]
        o3 = request.form.get("o3","")
        o4 = request.form.get("o4","")
        ans = request.form["answer"]

        cursor.execute("""
        INSERT INTO questions(question,option1,option2,option3,option4,answer,type)
        VALUES(%s,%s,%s,%s,%s,%s,%s)
        """, (q,o1,o2,o3,o4,ans,qtype))

        db.commit()
        return redirect(url_for("menu"))

    return TAILWIND_HEADER + f"""
    <div class="text-center">
        <h1 class="text-2xl font-bold mb-4">Add {qtype} Question</h1>

        <form method="POST" class="space-y-2 max-w-md mx-auto">

            <input name="question" class="w-full p-2 text-black">
            <input name="o1" class="w-full p-2 text-black">
            <input name="o2" class="w-full p-2 text-black">
            <input name="o3" class="w-full p-2 text-black">
            <input name="o4" class="w-full p-2 text-black">
            <input name="answer" class="w-full p-2 text-black">

            <button class="w-full bg-green-500 py-2 font-bold">
                Save Question
            </button>

        </form>
    </div>
    """ + TAILWIND_FOOTER


# ================= QUIZ =================
@app.route("/quiz/<qtype>", methods=["GET","POST"])
def quiz(qtype):

    cursor.execute("SELECT * FROM questions WHERE type=%s", (qtype,))
    questions = cursor.fetchall()

    if not questions:
        return "No Questions Found"

    idx_key = f"idx_{qtype}"
    score_key = f"score_{qtype}"

    if idx_key not in session:
        session[idx_key] = 0
        session[score_key] = 0

    index = session[idx_key]

    if request.method == "POST":
        ans = request.form.get("answer")
        if ans == questions[index][6]:
            session[score_key] += 1
        session[idx_key] += 1
        index = session[idx_key]

    if index >= len(questions):

        score = session[score_key]
        total = len(questions)

        status = "Pass" if score >= total/2 else "Fail"

        cursor.execute("""
        INSERT INTO reports(username,quiz_type,score,total,status)
        VALUES(%s,%s,%s,%s,%s)
        """, (session["user"], qtype, score, total, status))

        db.commit()

        session.pop(idx_key)
        session.pop(score_key)

        return TAILWIND_HEADER + f"""
        <div class="text-center">
            <h1 class="text-4xl font-bold mb-4">Quiz Completed</h1>

            <div class="bg-white/10 p-6 rounded-xl">
                <h2 class="text-5xl font-bold">{score}/{total}</h2>
                <p class="text-xl mt-2">{status}</p>
            </div>

            <a href="/menu"
            class="inline-block mt-6 bg-cyan-500 hover:bg-cyan-600 px-6 py-3 rounded-lg font-bold">
                Back to Menu
            </a>
        </div>
        """ + TAILWIND_FOOTER

    q = questions[index]
    opts = [q[2], q[3], q[4], q[5]]

    html_opts = ""
    for o in opts:
        if o:
            html_opts += f"""
            <label class="block p-2 bg-white/10 rounded mb-2">
                <input type="radio" name="answer" value="{o}">
                {o}
            </label>
            """

    return TAILWIND_HEADER + f"""
    <h2 class="text-2xl font-bold mb-4">{q[1]}</h2>

    <form method="POST">

        {html_opts}

        <button class="w-full mt-4 bg-green-500 hover:bg-green-600 py-3 rounded-lg font-bold">
            Next Question →
        </button>

    </form>
    """ + TAILWIND_FOOTER


# ================= REPORT (PROFESSIONAL FIX) =================
@app.route("/report")
def report():

    if not session.get("admin"):
        return "Access Denied"

    cursor.execute("""
    SELECT username, quiz_type, score, total, status, quiz_time
    FROM reports
    ORDER BY quiz_time DESC
    """)

    data = cursor.fetchall()

    rows = ""

    for r in data:

        badge = "PASS" if r[4] == "Pass" else "FAIL"
        color = "green" if r[4] == "Pass" else "red"

        rows += f"""
        <tr>
            <td>{r[0]}</td>
            <td>{r[1]}</td>
            <td>{r[2]}/{r[3]}</td>
            <td style="color:{color};font-weight:bold;">{badge}</td>
            <td>{r[5]}</td>
        </tr>
        """

    return TAILWIND_HEADER + f"""
    <div class="text-center mb-4">
        <h1 class="text-3xl font-bold">Professional Quiz Report</h1>
    </div>

    <table class="w-full text-center bg-white/10 rounded-lg overflow-hidden">
        <thead>
            <tr class="bg-cyan-500 text-black">
                <th>User</th>
                <th>Quiz Type</th>
                <th>Score</th>
                <th>Status</th>
                <th>Date & Time</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """ + TAILWIND_FOOTER


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)