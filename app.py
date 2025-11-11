import sqlite3
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv
import os

# Carica le variabili dal file .env
load_dotenv()

# Prendi il percorso del DB dalla variabile d'ambiente o usa un default
DB_FILE = os.getenv("DB_FILE", "data/tasks.db")

# Inizializza il database
def init_db():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)  # crea cartella se non esiste
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

app = Flask(__name__)

# -----------------------------
# Funzioni helper per DB
# -----------------------------
def get_tasks():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, task FROM tasks")
    tasks = cursor.fetchall()
    conn.close()
    return tasks

def get_task(task_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, task FROM tasks WHERE id=?", (task_id,))
    task = cursor.fetchone()
    conn.close()
    return task

def add_task_db(task_content):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task_content,))
    conn.commit()
    conn.close()

def update_task_db(task_id, new_content):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET task=? WHERE id=?", (new_content, task_id))
    conn.commit()
    conn.close()

def delete_task_db(task_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

# -----------------------------
# Routes Flask
# -----------------------------
@app.route('/')
def index():
    tasks = get_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['POST'])
def add_task():
    task_content = request.form.get('task')
    if task_content:
        add_task_db(task_content)
    return redirect('/')

@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    task = get_task(task_id)
    if not task:
        return redirect('/')

    if request.method == 'POST':
        new_content = request.form.get('task')
        if new_content:
            update_task_db(task_id, new_content)
            return redirect('/')
    return render_template('edit.html', task=task)

@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    delete_task_db(task_id)
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
