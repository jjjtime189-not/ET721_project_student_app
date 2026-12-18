from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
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
            return redirect(url_for('dashboard'))
        else:
            flash("invalid email or password")
            conn.close()
    return render_template("login.html")
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username = session['username'])
    return redirect(url_for('login'))
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/imgup')
def imgup():
    session.clear()
    return redirect(url_for('imageuploader'))
@app.route('/tdlist')
def tdlist():
    session.clear()
    return redirect(url_for('todo_list'))
@app.route('/blg')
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
def imageuploader():
    conn = get_image_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("select * from images order by uploaded_at desc")
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('imageuploader.html', images=images)
@app.route('/upload',methods=['POST'])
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
        cursor.execute('INSERT INTO images(filename) VALUES (%s)', (filename,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'message':'Image uploaded successfully'})
    return jsonify({'error':'Invalid file type!'}), 400
@app.route('/delete/<int:id>', methods=['DELETE'])
def delete_images(id):
    conn = get_image_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT filename FROM images WHERE id = %s', (id,))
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
def todo_list():
    try:
        with get_todo_db_connection() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT id, task FROM tasks")
                tasks = cursor.fetchall()
    except mysql.connector.Error:
        tasks = []
    return render_template("todo_list.html", tasks=tasks)
@app.route("/get_tasks", methods=["GET"])
def get_tasks():
    try:
        with get_todo_db_connection() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT id, task FROM tasks")
                tasks = cursor.fetchall()
        return jsonify(tasks)
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500
@app.route("/add_task", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    task = data.get("task", "").strip()
    if task:
        try:
            with get_todo_db_connection() as db:
                with db.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO tasks (task) VALUES (%s)",
                        (task,),
                    )
                    db.commit()
                    task_id = cursor.lastrowid
            return jsonify({"status": "success", "id": task_id, "task": task})
        except mysql.connector.Error as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"status": "error"}), 400
@app.route("/delete_task", methods=["POST"])
def delete_task():
    data = request.get_json(silent=True) or {}
    task_id = data.get("id")
    if not task_id:
        return jsonify({"status": "error"}), 400
    try:
        with get_todo_db_connection() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM tasks WHERE id = %s",
                    (task_id,),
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
def baseBlog():
    return render_template('indexBlog.html')
@app.route('/blogs', methods=['GET','POST'])
def blogs():
    conn = get_blog_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT blog.id, users.username, blog.title, blog.content, blog.created_at FROM blog JOIN users ON blog.user_id = users.userid")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('blogs.html', blogs=data)
@app.route('/add_blog', methods=['GET', 'POST'])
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

if __name__ =='__main__':
    app.run(debug=True)
