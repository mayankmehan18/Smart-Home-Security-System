from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

# MySQL connection settings
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ashima@123',
    'database': 'smart_home_security',
    'port': 3306
}

@app.route('/', methods=['GET'])
def dashboard():
    selected_device = request.args.get("device")
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Fetch logs
        if selected_device and selected_device != "All":
            cursor.execute("SELECT * FROM device_logs WHERE device_name = %s ORDER BY timestamp DESC", (selected_device,))
        else:
            cursor.execute("SELECT * FROM device_logs ORDER BY timestamp DESC")
        logs = cursor.fetchall()

        # Fetch distinct device names
        cursor.execute("SELECT DISTINCT device_name FROM device_logs")
        devices = [row['device_name'] for row in cursor.fetchall()]

        return render_template('dashboard.html', logs=logs, devices=devices, selected_device=selected_device or "All")

    except Exception as e:
        return f"❌ Database Error: {e}"

if __name__ == '__main__':
    app.run(debug=True)
