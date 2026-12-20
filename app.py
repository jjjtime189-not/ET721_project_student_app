from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory
import mysql.connector
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from werkzeug.utils import secure_filename
app = Flask(__name__)
app.secret_key = "dev_secret_key"
db_config ={
    'host' : 'localhost',
    'user' : 'flaskuser',
    'password' : 'password123',
    'database' : 'flask_auth'
}
#login
def get_db_connetion():
    return mysql.connector.connect(**db_config)

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view

def ensure_column(conn, table, column, definition):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM information_schema.columns "
        "WHERE table_schema = %s AND table_name = %s AND column_name = %s",
        (conn.database, table, column),
    )
    exists = cursor.fetchone()[0]
    if not exists:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
        conn.commit()
    cursor.close()

def ensure_todo_schema():
    conn = get_todo_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS tasks ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "task VARCHAR(255) NOT NULL, "
        "category VARCHAR(50) NOT NULL DEFAULT 'academic', "
        "completed BOOLEAN NOT NULL DEFAULT FALSE)"
    )
    conn.commit()
    cursor.close()
    ensure_column(conn, "tasks", "user_id", "INT NULL")
    ensure_column(conn, "tasks", "category", "VARCHAR(50) NOT NULL DEFAULT 'academic'")
    ensure_column(conn, "tasks", "completed", "BOOLEAN NOT NULL DEFAULT FALSE")
    conn.close()

def ensure_image_schema():
    conn = get_image_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS images ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "filename VARCHAR(255) NOT NULL, "
        "uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.commit()
    cursor.close()
    ensure_column(conn, "images", "user_id", "INT NULL")
    conn.close()

def ensure_blog_schema():
    conn = get_blog_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS blog_comments ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "blog_id INT NOT NULL, "
        "user_id INT NOT NULL, "
        "content TEXT NOT NULL, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS blog_likes ("
        "blog_id INT NOT NULL, "
        "user_id INT NOT NULL, "
        "PRIMARY KEY (blog_id, user_id))"
    )
    conn.commit()
    cursor.close()
    conn.close()
@app.route('/')
def home():
    return redirect(url_for('login'))
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db_connetion()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("select * from users where email = %s", (email,))
        user = cursor.fetchone()
        if user and check_password_hash(user['password'], password):
            session['username'] = user['username']
            session['user_id'] = user['userid']
            cursor.close()
            conn.close()
            return redirect(url_for('dashboard'))
        else:
            flash("invalid email or password")
            cursor.close()
            conn.close()
    return render_template("login.html")
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session['username'])
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/imgup')
@login_required
def imgup():
    return redirect(url_for('imageuploader'))
@app.route('/tdlist')
@login_required
def tdlist():
    return redirect(url_for('todo_list'))
@app.route('/blg')
@login_required
def blg():
    return redirect(url_for('baseBlog'))
@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password' ]
        hashed_password = generate_password_hash(password)
        conn = get_db_connetion()
        cursor = conn. cursor()
        try:
            cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, hashed_password))
            conn.commit()
            flash("Account created successfully!")
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash("Error creating account.")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    return render_template('signup.html')

#IMAGE UPLOADER

app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
allowed_extensions = {'png','jpg','jpeg','gif'}
db_config_img = {
    'host':'localhost',
    'user':'flaskuser',
    'password':'password123',
    'database':'image_app'
}
def get_image_db_connection():
    return mysql.connector.connect(**db_config_img)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in allowed_extensions
@app.route('/imageuploader')
@login_required
def imageuploader():
    conn = get_image_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM images WHERE user_id = %s OR user_id IS NULL "
        "ORDER BY uploaded_at DESC",
        (session['user_id'],),
    )
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('imageuploader.html', images=images)
@app.route('/upload',methods=['POST'])
@login_required
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error':'No file found'}), 400
    file =request.files['image']
    if file.filename=="":
        return jsonify({'error':'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        conn = get_image_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO images(filename, user_id) VALUES (%s, %s)',
            (filename, session['user_id']),
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'message':'Image uploaded successfully'})
    return jsonify({'error':'Invalid file type!'}), 400
@app.route('/delete/<int:id>', methods=['DELETE'])
@login_required
def delete_images(id):
    conn = get_image_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            'SELECT filename FROM images WHERE id = %s AND user_id = %s',
            (id, session['user_id']),
        )
        image = cursor.fetchone()
        if image is None:
            return jsonify({'error': 'Image not found'}), 404
        cursor.execute('DELETE FROM images WHERE id = %s', (id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)
    return jsonify({'message': 'Image deleted successfully'})

@app.route('/download/<int:id>')
@login_required
def download_image(id):
    conn = get_image_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT filename FROM images WHERE id = %s AND user_id = %s',
        (id, session['user_id']),
    )
    image = cursor.fetchone()
    cursor.close()
    conn.close()
    if image is None:
        return jsonify({'error': 'Image not found'}), 404
    return send_from_directory(
        app.config['UPLOAD_FOLDER'],
        image['filename'],
        as_attachment=True,
    )

#TO DO LIST

db_config3 = {
    "host": "127.0.0.1",
    "user": "flaskuser",
    "password": "password123",
    "database": "todo_db",
}
def get_todo_db_connection():
    return mysql.connector.connect(**db_config3)
@app.route("/todo_list")
@login_required
def todo_list():
    try:
        with get_todo_db_connection() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT id, task, category, completed FROM tasks "
                    "WHERE user_id = %s OR user_id IS NULL "
                    "ORDER BY id DESC",
                    (session['user_id'],),
                )
                tasks = cursor.fetchall()
    except mysql.connector.Error:
        tasks = []
    return render_template("todo_list.html", tasks=tasks)
@app.route("/get_tasks", methods=["GET"])
@login_required
def get_tasks():
    try:
        with get_todo_db_connection() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT id, task, category, completed FROM tasks "
                    "WHERE user_id = %s OR user_id IS NULL "
                    "ORDER BY id DESC",
                    (session['user_id'],),
                )
                tasks = cursor.fetchall()
        return jsonify(tasks)
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/update_task", methods=["POST"])
@login_required
def update_task():
    data = request.get_json(silent=True) or {}
    task_id = data.get("id")
    task = str(data.get("task", "")).strip()
    category = str(data.get("category", "")).strip().lower()
    if category not in {"academic", "personal", "deadline"}:
        category = "academic"
    if not task_id or not task:
        return jsonify({"status": "error"}), 400
    try:
        with get_todo_db_connection() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "UPDATE tasks SET task = %s, category = %s "
                    "WHERE id = %s AND user_id = %s",
                    (task, category, task_id, session['user_id']),
                )
                db.commit()
        return jsonify({"status": "success"})
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/toggle_task", methods=["POST"])
@login_required
def toggle_task():
    data = request.get_json(silent=True) or {}
    task_id = data.get("id")
    if not task_id:
        return jsonify({"status": "error"}), 400
    try:
        with get_todo_db_connection() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "UPDATE tasks SET completed = NOT completed "
                    "WHERE id = %s AND user_id = %s",
                    (task_id, session['user_id']),
                )
                db.commit()
        return jsonify({"status": "success"})
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500
@app.route("/add_task", methods=["POST"])
@login_required
def add_task():
    data = request.get_json(silent=True) or {}
    task = data.get("task", "").strip()
    category = data.get("category", "academic").strip().lower()
    if category not in {"academic", "personal", "deadline"}:
        category = "academic"
    if task:
        try:
            with get_todo_db_connection() as db:
                with db.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO tasks (task, category, completed, user_id) "
                        "VALUES (%s, %s, FALSE, %s)",
                        (task, category, session['user_id']),
                    )
                    db.commit()
                    task_id = cursor.lastrowid
            return jsonify({
                "status": "success",
                "id": task_id,
                "task": task,
                "category": category,
                "completed": False,
            })
        except mysql.connector.Error as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"status": "error"}), 400
@app.route("/delete_task", methods=["POST"])
@login_required
def delete_task():
    data = request.get_json(silent=True) or {}
    task_id = data.get("id")
    if not task_id:
        return jsonify({"status": "error"}), 400
    try:
        with get_todo_db_connection() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM tasks WHERE id = %s AND user_id = %s",
                    (task_id, session['user_id']),
                )
                db.commit()
        return jsonify({"status": "deleted"})
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500

# BLOG

db_config_blog = {
    "host": "127.0.0.1",
    "user": "flaskuser",
    "password": "password123",
    "database": "flask_auth",
}
def get_blog_db_connection():
    return mysql.connector.connect(**db_config_blog)
@app.route('/baseBlog')
@login_required
def baseBlog():
    return render_template('indexBlog.html')
@app.route('/blogs', methods=['GET','POST'])
@login_required
def blogs():
    conn = get_blog_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT blog.id, users.username, blog.title, blog.content, blog.created_at, "
        "(SELECT COUNT(*) FROM blog_likes WHERE blog_likes.blog_id = blog.id) AS like_count, "
        "(SELECT COUNT(*) FROM blog_likes "
        "WHERE blog_likes.blog_id = blog.id AND blog_likes.user_id = %s) AS liked "
        "FROM blog JOIN users ON blog.user_id = users.userid "
        "ORDER BY blog.created_at DESC",
        (session['user_id'],),
    )
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('blogs.html', blogs=data)
@app.route('/add_blog', methods=['GET', 'POST'])
@login_required
def add_blog():
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))

    if request.method == 'GET':
        return redirect(url_for('baseBlog'))

    title = request.form['title']
    content = request.form['content']
    conn = get_blog_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT userid FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user:
            session.clear()
            return redirect(url_for('login'))
        user_id = user[0]
        cursor.execute("INSERT INTO blog(user_id, title, content) VALUES(%s, %s, %s)", (user_id, title, content))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('blogs'))

@app.route('/blog/<int:blog_id>/comments')
@login_required
def blog_comments(blog_id):
    conn = get_blog_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT blog_comments.id, users.username, blog_comments.content, "
        "blog_comments.created_at "
        "FROM blog_comments JOIN users ON blog_comments.user_id = users.userid "
        "WHERE blog_id = %s ORDER BY blog_comments.created_at ASC",
        (blog_id,),
    )
    comments = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(comments)

@app.route('/blog/<int:blog_id>/comment', methods=['POST'])
@login_required
def add_blog_comment(blog_id):
    content = request.form.get('content', '').strip()
    if not content:
        return jsonify({'error': 'Comment cannot be empty'}), 400
    conn = get_blog_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO blog_comments(blog_id, user_id, content) VALUES (%s, %s, %s)",
        (blog_id, session['user_id'], content),
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'status': 'success'})

@app.route('/blog/<int:blog_id>/like', methods=['POST'])
@login_required
def toggle_blog_like(blog_id):
    conn = get_blog_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM blog_likes WHERE blog_id = %s AND user_id = %s",
        (blog_id, session['user_id']),
    )
    liked = cursor.fetchone() is not None
    if liked:
        cursor.execute(
            "DELETE FROM blog_likes WHERE blog_id = %s AND user_id = %s",
            (blog_id, session['user_id']),
        )
    else:
        cursor.execute(
            "INSERT INTO blog_likes(blog_id, user_id) VALUES (%s, %s)",
            (blog_id, session['user_id']),
        )
    conn.commit()
    cursor.execute(
        "SELECT COUNT(*) FROM blog_likes WHERE blog_id = %s",
        (blog_id,),
    )
    like_count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return jsonify({'liked': not liked, 'like_count': like_count})

with app.app_context():
    ensure_todo_schema()
    ensure_image_schema()
    ensure_blog_schema()

if __name__ =='__main__':
    app.run(debug=True)
