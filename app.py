import os
import sqlite3
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

DB_FILE = os.getenv("DB_FILE", "data/tasks.db")
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "static/uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg", "gif"}

os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_filename(filename):
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXT

def unique_filename(filename: str) -> str:
    name = secure_filename(filename)
    uid = uuid.uuid4().hex[:8]
    return f"{uid}_{name}"

def resize_image(path, max_size=800):
    try:
        img = Image.open(path)
        img.thumbnail((max_size, max_size))
        img.save(path)
    except Exception as e:
        print("Resize error:", e)

def get_db_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_conn()
    conn.execute("""
      CREATE TABLE IF NOT EXISTS tasks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          task TEXT NOT NULL,
          image TEXT
      )
    """)
    conn.commit()
    conn.close()

init_db()
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.secret_key = os.getenv("FLASK_SECRET", "supersecret")

# --------------------------
# helpers
# --------------------------
def add_task_db(task_content: str, image_filename: str | None):
    conn = get_db_conn()
    conn.execute("INSERT INTO tasks (task, image) VALUES (?, ?)", (task_content, image_filename))
    conn.commit()
    conn.close()

def update_task_db(task_id: int, new_content: str, image_filename: str | None = None):
    conn = get_db_conn()
    if image_filename is not None:
        conn.execute("UPDATE tasks SET task=?, image=? WHERE id=?", (new_content, image_filename, task_id))
    else:
        conn.execute("UPDATE tasks SET task=? WHERE id=?", (new_content, task_id))
    conn.commit()
    conn.close()

def delete_task_db(task_id: int):
    # remove image file if exists
    conn = get_db_conn()
    row = conn.execute("SELECT image FROM tasks WHERE id=?", (task_id,)).fetchone()
    if row and row["image"]:
        img_path = os.path.join(app.config["UPLOAD_FOLDER"], row["image"])
        if os.path.exists(img_path):
            try:
                os.remove(img_path)
            except Exception as e:
                print("Remove file error:", e)
    conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

# --------------------------
# routes
# --------------------------
@app.route("/")
def index():
    conn = get_db_conn()
    tasks = conn.execute("SELECT id, task, image FROM tasks ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)

@app.route("/add", methods=["POST"])
def add_task():
    task_content = request.form.get("task", "").strip()
    image_file = request.files.get("image")
    image_filename = None

    if image_file and image_file.filename and allowed_filename(image_file.filename):
        filename = unique_filename(image_file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        image_file.save(save_path)
        resize_image(save_path, max_size=800)
        image_filename = filename

    if task_content:
        add_task_db(task_content, image_filename)
        flash("Task aggiunto", "success")
    else:
        flash("Il campo task non può essere vuoto", "error")

    return redirect(url_for("index"))

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):
    conn = get_db_conn()
    row = conn.execute("SELECT id, task, image FROM tasks WHERE id=?", (task_id,)).fetchone()
    conn.close()
    if not row:
        flash("Task non trovato", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        new_text = request.form.get("task", "").strip()
        remove_image = request.form.get("remove_image")  # "on" if checked
        new_image = request.files.get("image")
        image_filename = row["image"]

        # handle new upload
        if new_image and new_image.filename and allowed_filename(new_image.filename):
            # delete old file
            if image_filename:
                old_path = os.path.join(app.config["UPLOAD_FOLDER"], image_filename)
                if os.path.exists(old_path):
                    try:
                        os.remove(old_path)
                    except Exception as e:
                        print("remove old file error:", e)
            filename = unique_filename(new_image.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            new_image.save(save_path)
            resize_image(save_path, max_size=800)
            image_filename = filename

        # handle remove image checkbox
        if remove_image and image_filename:
            old_path = os.path.join(app.config["UPLOAD_FOLDER"], image_filename)
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except Exception as e:
                    print("remove file error:", e)
            image_filename = None

        update_task_db(task_id, new_text, image_filename)
        flash("Task aggiornato", "success")
        return redirect(url_for("index"))

    # GET -> render edit page
    return render_template("edit.html", item=row)

@app.route("/delete/<int:task_id>", methods=["GET"])
def delete_task(task_id):
    delete_task_db(task_id)
    flash("Task eliminato", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    # debug True OK for dev; set False in production
    app.run(host="0.0.0.0", port=5000, debug=True)

