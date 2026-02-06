from flask import Flask, render_template, request, redirect, session
import mysql.connector
from flask_session import Session
import hashlib

app = Flask(__name__)
app.secret_key = 'smart_home_key'  # Secret key for session encryption
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

# MySQL config
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ashima@123',
    'database': 'smart_home_security',
    'port': 3306
}

def hash_password(password):
    return hashlib.sha512(password.encode()).hexdigest()

@app.route('/')
def index():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        role = request.form['role']

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                message = '⚠️ Username already exists!'
            else:
                cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
                conn.commit()
                message = '✅ Registration successful! You can now login.'

        except Exception as e:
            message = f'❌ Error: {e}'

    return render_template('register.html', message=message)

@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
            user = cursor.fetchone()
            if user:
                session['username'] = user['username']
                session['role'] = user['role']
                return redirect('/user-dashboard')
            else:
                message = '❌ Invalid credentials.'
        except Exception as e:
            message = f'❌ Error: {e}'

    return render_template('login.html', message=message)

@app.route('/user-dashboard')
def user_dashboard():
    if 'username' not in session:
        return redirect('/login')

    username = session['username']
    role = session['role']
    return render_template('user_dashboard.html', username=username, role=role)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
