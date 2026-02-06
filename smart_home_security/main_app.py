from flask import Flask, render_template, request, redirect, session
import mysql.connector
from flask_session import Session
import hashlib

app = Flask(__name__)
app.secret_key = 'smart_home_key'
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

# Database config
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ashima@123',
    'database': 'smart_home_security',
    'port': 3306
}

def hash_password(password):
    return hashlib.sha512(password.encode()).hexdigest()

def get_client_ip():
    """Detect client IP address from request headers."""
    return request.headers.get('X-Forwarded-For', request.remote_addr)

def is_ip_blocked(ip):
    """Check if the IP address is blocked in the firewall."""
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM firewall_rules WHERE ip_address = %s AND status = 'blocked'", (ip,))
        return cursor.fetchone() is not None
    except:
        return False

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
    client_ip = get_client_ip()

    if is_ip_blocked(client_ip):
        return f"❌ Access denied for IP: {client_ip} (Blocked by Firewall)"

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
                return redirect('/dashboard')
            else:
                message = '❌ Invalid credentials.'
        except Exception as e:
            message = f'❌ Error: {e}'

    return render_template('login.html', message=message)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')

    username = session['username']
    role = session['role']
    client_ip = get_client_ip()

    device_status = []

    if role in ['guest', 'user']:
            try:
                conn = mysql.connector.connect(**db_config)
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT device_name, status FROM devices ORDER BY device_name ASC")
                device_status = cursor.fetchall()
            except Exception as e:
                print(f"Error loading devices: {e}")


    return render_template(
        'user_dashboard.html',
        username=username,
        role=role,
        client_ip=client_ip,
        device_status=device_status
    )


@app.route('/device-logs', methods=['GET'])
def device_logs():
    if 'username' not in session:
        return redirect('/login')

    if session['role'] == 'guest':
        return "Access denied: Guests cannot view device logs."

    selected_device = request.args.get("device")
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if selected_device and selected_device != "All":
            cursor.execute("SELECT * FROM device_logs WHERE device_name = %s ORDER BY timestamp DESC", (selected_device,))
        else:
            cursor.execute("SELECT * FROM device_logs ORDER BY timestamp DESC")
        logs = cursor.fetchall()

        cursor.execute("SELECT DISTINCT device_name FROM device_logs")
        devices = [row['device_name'] for row in cursor.fetchall()]

        return render_template(
            'dashboard.html',
            logs=logs,
            devices=devices,
            selected_device=selected_device or "All",
            username=session['username'],
            role=session['role']
        )
    except Exception as e:
        return f"❌ Database error: {e}"

@app.route('/admin-tools', methods=['GET', 'POST'])
def admin_tools():
    if 'username' not in session or session['role'] != 'admin':
        return "❌ Access denied. Admins only."

    message = ''
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            selected_user = request.form['username']
            new_role = request.form['role']
            cursor.execute("UPDATE users SET role = %s WHERE username = %s", (new_role, selected_user))
            conn.commit()
            message = f"✅ Role for '{selected_user}' updated to '{new_role}'"

        cursor.execute("SELECT username, role FROM users")
        users = cursor.fetchall()

    except Exception as e:
        message = f"❌ Error: {e}"
        users = []

    return render_template("admin_tools.html", users=users, message=message)

@app.route('/manage-devices', methods=['GET', 'POST'])
def manage_devices():
    if 'username' not in session or session['role'] != 'admin':
        return "❌ Access denied. Admins only."

    message = ''
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            device_name = request.form['device_name']
            status = request.form['status']
            cursor.execute("INSERT INTO devices (device_name, status) VALUES (%s, %s)", (device_name, status))
            conn.commit()
            message = f"✅ Device '{device_name}' added successfully."

        cursor.execute("SELECT * FROM devices ORDER BY id ASC")
        devices = cursor.fetchall()

    except Exception as e:
        message = f"❌ Error: {e}"
        devices = []

    return render_template("manage_devices.html", devices=devices, message=message)

@app.route('/update-device-status', methods=['POST'])
def update_device_status():
    if 'username' not in session or session['role'] != 'admin':
        return "❌ Access denied. Admins only."

    try:
        device_id = request.form['device_id']
        new_status = request.form['new_status']

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("UPDATE devices SET status = %s WHERE id = %s", (new_status, device_id))
        conn.commit()
        return redirect('/manage-devices')
    except Exception as e:
        return f"❌ Error updating device status: {e}"

@app.route('/firewall', methods=['GET', 'POST'])
def firewall():
    if 'username' not in session or session['role'] != 'admin':
        return "❌ Access denied. Admins only."

    message = ''
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            ip = request.form['ip_address']
            status = request.form['status']
            cursor.execute("INSERT INTO firewall_rules (ip_address, status) VALUES (%s, %s)", (ip, status))
            conn.commit()
            message = f"✅ {ip} added to {status} list."

        cursor.execute("SELECT * FROM firewall_rules ORDER BY id DESC")
        rules = cursor.fetchall()
    except Exception as e:
        message = f"❌ Error: {e}"
        rules = []

    return render_template("firewall.html", rules=rules, message=message)

@app.route('/blockchain')
def view_blockchain():
    if 'username' not in session or session['role'] != 'admin':
        return "❌ Access denied. Admins only."

    try:
        from blockchain import Blockchain
        blockchain = Blockchain()
        blockchain.load_from_file("blockchain.json")
        blocks = blockchain.to_dict()
        return render_template("blockchain.html", blocks=blocks)
    except Exception as e:
        return f"❌ Failed to load blockchain: {e}"
import secrets  # add this at the top

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        try:
            token = secrets.token_urlsafe(16)
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET reset_token = %s WHERE username = %s", (token, username))
            conn.commit()
            message = f"🔐 Use this token to reset your password: {token}"
        except Exception as e:
            message = f"❌ Error: {e}"
    return render_template("forgot_password.html", message=message)
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        token = request.form['token']
        new_password = hash_password(request.form['new_password'])

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = %s AND reset_token = %s", (username, token))
            if cursor.fetchone():
                cursor.execute("UPDATE users SET password = %s, reset_token = NULL WHERE username = %s", (new_password, username))
                conn.commit()
                message = "✅ Password reset successful!"
            else:
                message = "❌ Invalid token or username."
        except Exception as e:
            message = f"❌ Error: {e}"

    return render_template("reset_password.html", message=message)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
