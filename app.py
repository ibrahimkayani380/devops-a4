import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)


def read_delay():
    try:
        with open("RESPONSE_DELAY") as f:
            return max(0.0, float(f.read().strip()))
    except (OSError, ValueError):
        return 0.0


DELAY = read_delay()

PAGE = """<!doctype html>
<html>
<head>
  <title>Task Board | FA23-BDS-062</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 640px; margin: 40px auto; }
    li { margin: 8px 0; }
    form { display: inline; }
    footer { margin-top: 32px; color: #666; }
  </style>
</head>
<body>
  <h1>Task Board</h1>
  <p>Muhammad Ibrahim | FA23-BDS-062 | DevOps Assignment 4</p>
  <form method="post" action="/add">
    <input name="title" placeholder="New task" maxlength="200" required>
    <button>Add</button>
  </form>
  <ul>
  {% for t in tasks %}
    <li>{{ t.title }}
      <form method="post" action="/delete/{{ t.id }}"><button>Delete</button></form>
    </li>
  {% else %}
    <li>No tasks yet.</li>
  {% endfor %}
  </ul>
  <footer>Served by pod: {{ pod }} | Response delay: {{ delay }}s</footer>
</body>
</html>"""


def db():
    conn = pymysql.connect(
        host=os.environ.get("DB_HOST", "mysql-service"),
        user=os.environ.get("DB_USER", "appuser"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "tasksdb"),
        connect_timeout=3,
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
    )
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(200) NOT NULL)"
        )
    return conn


@app.get("/")
def home():
    time.sleep(DELAY)
    with db() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, title FROM tasks ORDER BY id DESC LIMIT 50")
        tasks = cur.fetchall()
    return render_template_string(
        PAGE, tasks=tasks, pod=os.environ.get("HOSTNAME", "local"), delay=DELAY
    )


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()[:200]
    if title:
        with db() as conn, conn.cursor() as cur:
            cur.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return redirect("/")


@app.post("/delete/<int:task_id>")
def delete(task_id):
    with db() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return redirect("/")


@app.get("/healthz")
def healthz():
    return "ok"


@app.errorhandler(pymysql.MySQLError)
def db_error(err):
    app.logger.error("Database error: %s", err)
    return "Database is not available", 503
