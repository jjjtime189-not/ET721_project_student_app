from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
app = Flask(__name__)
app.secret_key = "dev_secret_key"
db_config ={
    'host' : 'localhost',
    'user' : 'flaskuser',
    'password' : 'password123',
    'database' : 'flask_auth'
}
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
@app. route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username = session['username'])
    return redirect(url_for('login'))
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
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
if __name__ == "__main__":
    app.run(debug=True)