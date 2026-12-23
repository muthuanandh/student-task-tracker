
from flask import Flask, request, redirect, render_template_string
import sqlite3
import os

app = Flask(__name__)

# Database folder and file
DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "tasks.db")


# Create database table
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)


# Home page: Add and display tasks
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        task = request.form.get("task", "").strip()

        if task:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    "INSERT INTO tasks (title) VALUES (?)",
                    (task,)
                )

        return redirect("/")

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Task Tracker</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 650px;
                margin: 40px auto;
                padding: 0 16px;
                background: #f4f6f9;
            }
            h1 { color: #243b53; }
            form.add { display: flex; gap: 8px; }
            input[name="task"] {
                flex: 1;
                min-width: 0;
                padding: 10px;
            }
            button {
                padding: 9px 12px;
                cursor: pointer;
            }
            li {
                background: white;
                padding: 12px;
                margin: 10px 0;
                border-radius: 6px;
                overflow-wrap: anywhere;
            }
            .task-row {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
            }
            .actions { display: flex; gap: 6px; }
            .completed {
                text-decoration: line-through;
                color: #777;
            }
        </style>
    </head>
    <body>
        <h1>Student Task Tracker</h1>

        <form class="add" method="post">
            <input name="task" placeholder="Enter a task" required>
            <button type="submit">Add Task</button>
        </form>

        <h2>My Tasks ({{ tasks|length }})</h2>

        {% if tasks %}
        <ul>
            {% for task in tasks %}
            <li>
                <div class="task-row">
                    <span class="{{ 'completed' if task['completed'] else '' }}">
                        {{ task['title'] }}
                    </span>

                    <div class="actions">
                        <form method="post" action="/toggle/{{ task['id'] }}">
                            <button type="submit">
                                {{ 'Undo' if task['completed'] else 'Complete' }}
                            </button>
                        </form>

                        <form method="post" action="/delete/{{ task['id'] }}"
                              onsubmit="return confirm('Delete this task?')">
                            <button type="submit">Delete</button>
                        </form>
                    </div>
                </div>
            </li>
            {% endfor %}
        </ul>
        {% else %}
        <p>No tasks yet. Add your first task above!</p>
        {% endif %}
    </body>
    </html>
    """, tasks=tasks)


# Mark a task complete or undo completion
@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            UPDATE tasks
            SET completed = CASE
                WHEN completed = 0 THEN 1 ELSE 0
            END
            WHERE id = ?
        """, (task_id,))

    return redirect("/")


# Delete a task
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
