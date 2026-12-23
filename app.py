
from flask import Flask, request, redirect, render_template_string
import sqlite3
import os
from datetime import date

app = Flask(__name__)

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "tasks.db")


# Database setup and migration
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(tasks)")
        }

        if "priority" not in columns:
            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN priority TEXT NOT NULL DEFAULT 'Medium'
            """)

        if "due_date" not in columns:
            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN due_date TEXT
            """)


# Home page: Add, search, filter and display tasks
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        task_title = request.form.get("task", "").strip()
        priority = request.form.get("priority", "Medium")
        due_date = request.form.get("due_date", "").strip() or None

        if priority not in ("High", "Medium", "Low"):
            priority = "Medium"

        if due_date:
            try:
                date.fromisoformat(due_date)
            except ValueError:
                due_date = None

        if task_title:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    INSERT INTO tasks (title, priority, due_date)
                    VALUES (?, ?, ?)
                """, (task_title, priority, due_date))

        return redirect("/")

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "all")
    priority_filter = request.args.get("priority", "all")

    if status not in ("all", "pending", "completed"):
        status = "all"

    if priority_filter not in ("all", "High", "Medium", "Low"):
        priority_filter = "all"

    query = "SELECT * FROM tasks WHERE title LIKE ?"
    params = [f"%{search}%"]

    if status == "pending":
        query += " AND completed = 0"
    elif status == "completed":
        query += " AND completed = 1"

    if priority_filter != "all":
        query += " AND priority = ?"
        params.append(priority_filter)

    query += " ORDER BY id DESC"

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        tasks = conn.execute(query, params).fetchall()

        total = conn.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        completed_count = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1"
        ).fetchone()[0]

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Student Task Tracker</title>
        <style>
            * { box-sizing: border-box; }

            body {
                font-family: Arial, sans-serif;
                max-width: 760px;
                margin: 35px auto;
                padding: 0 16px;
                background: #f4f6f9;
                color: #243b53;
            }

            h1 { text-align: center; }

            .stats {
                display: flex;
                justify-content: space-around;
                gap: 10px;
                background: white;
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 20px;
            }

            .panel {
                background: white;
                padding: 18px;
                border-radius: 10px;
                margin-bottom: 20px;
            }

            input, select, button {
                padding: 10px;
                border: 1px solid #ccd3dc;
                border-radius: 5px;
                font-size: 14px;
            }

            input, select { min-width: 0; }

            .add-form {
                display: grid;
                grid-template-columns: 1fr 130px 150px auto;
                gap: 8px;
            }

            button {
                cursor: pointer;
                background: #edf2f7;
            }

            button:hover { background: #dce6f1; }

            .primary {
                background: #2457c5;
                color: white;
                border: none;
            }

            .filters {
                display: grid;
                grid-template-columns: 1fr 140px 130px auto;
                gap: 8px;
            }

            ul { padding: 0; list-style: none; }

            li {
                background: white;
                padding: 14px;
                margin: 10px 0;
                border-radius: 8px;
                border-left: 5px solid #9ca3af;
            }

            li.high { border-left-color: #dc2626; }
            li.medium { border-left-color: #d97706; }
            li.low { border-left-color: #16a34a; }

            .task-title {
                font-weight: bold;
                overflow-wrap: anywhere;
            }

            .completed {
                text-decoration: line-through;
                color: #888;
            }

            .meta {
                color: #596579;
                font-size: 13px;
                margin-top: 8px;
            }

            .overdue {
                color: #dc2626;
                font-weight: bold;
            }

            .actions {
                display: flex;
                flex-wrap: wrap;
                gap: 6px;
                margin-top: 12px;
            }

            .actions form { margin: 0; }

            @media (max-width: 620px) {
                .add-form, .filters {
                    grid-template-columns: 1fr;
                }

                .stats { font-size: 13px; }
            }
        </style>
    </head>
    <body>
        <h1>Student Task Tracker</h1>

        <div class="stats">
            <div>Total: <strong>{{ total }}</strong></div>
            <div>Completed: <strong>{{ completed_count }}</strong></div>
            <div>Pending: <strong>{{ total - completed_count }}</strong></div>
        </div>

        <section class="panel">
            <h2>Add New Task</h2>

            <form method="post" class="add-form">
                <input name="task" placeholder="Enter task name" required
                       maxlength="250">

                <select name="priority">
                    <option value="High">High</option>
                    <option value="Medium" selected>Medium</option>
                    <option value="Low">Low</option>
                </select>

                <input type="date" name="due_date"
                       aria-label="Due date">

                <button class="primary" type="submit">Add Task</button>
            </form>
        </section>

        <section class="panel">
            <h2>Search and Filter</h2>

            <form method="get" class="filters">
                <input name="search" placeholder="Search task..."
                       value="{{ search }}">

                <select name="status">
                    <option value="all"
                        {{ 'selected' if status == 'all' else '' }}>
                        All Tasks
                    </option>
                    <option value="pending"
                        {{ 'selected' if status == 'pending' else '' }}>
                        Pending
                    </option>
                    <option value="completed"
                        {{ 'selected' if status == 'completed' else '' }}>
                        Completed
                    </option>
                </select>

                <select name="priority">
                    <option value="all"
                        {{ 'selected' if priority_filter == 'all' else '' }}>
                        All Priorities
                    </option>
                    <option value="High"
                        {{ 'selected' if priority_filter == 'High' else '' }}>
                        High
                    </option>
                    <option value="Medium"
                        {{ 'selected' if priority_filter == 'Medium' else '' }}>
                        Medium
                    </option>
                    <option value="Low"
                        {{ 'selected' if priority_filter == 'Low' else '' }}>
                        Low
                    </option>
                </select>

                <button class="primary" type="submit">Apply</button>
            </form>

            <p>Showing {{ tasks|length }} task(s)</p>
        </section>

        <h2>My Tasks</h2>

        {% if tasks %}
        <ul>
            {% for task in tasks %}
            <li class="{{ task['priority']|lower }}">
                <div class="task-title
                    {{ 'completed' if task['completed'] else '' }}">
                    {{ task['title'] }}
                </div>

                <div class="meta">
                    Priority: <strong>{{ task['priority'] }}</strong>
                    <br>

                    {% if task['due_date'] %}
                        Due date: {{ task['due_date'] }}

                        {% if not task['completed']
                              and task['due_date'] < today %}
                            <span class="overdue"> — OVERDUE</span>
                        {% endif %}
                    {% else %}
                        No due date set
                    {% endif %}

                    <br>
                    Status: {{ 'Completed' if task['completed'] else 'Pending' }}
                </div>

                <div class="actions">
                    <form method="post"
                          action="/toggle/{{ task['id'] }}">
                        <button type="submit">
                            {{ 'Undo' if task['completed'] else 'Complete' }}
                        </button>
                    </form>

                    <form method="post"
                          action="/delete/{{ task['id'] }}"
                          onsubmit="return confirm('Delete this task?')">
                        <button type="submit">Delete</button>
                    </form>
                </div>
            </li>
            {% endfor %}
        </ul>
        {% else %}
            <p>No matching tasks found. Try changing your filters.</p>
        {% endif %}
    </body>
    </html>
    """,
    tasks=tasks,
    search=search,
    status=status,
    priority_filter=priority_filter,
    total=total,
    completed_count=completed_count,
    today=date.today().isoformat())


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

    return redirect(request.referrer or "/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )

    return redirect(request.referrer or "/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
