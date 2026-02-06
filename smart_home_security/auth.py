import hashlib
import secrets
import mysql.connector
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

# Set up MySQL database connection
db_connection = mysql.connector.connect(
    host="localhost",  # or your database host
    user="root",  # your database username
    password="ashima@123",  # your database password
    database="smart_home_security",  # your database name
    port=3306
)
db_cursor = db_connection.cursor()

# Define roles and permissions (ACL) for Smart Home System
acl = {
    'admin': ['register', 'login', 'assign_roles', 'view_logs', 'manage_devices', 'manage_settings'],
    'user': ['login', 'change_password', 'logout', 'view_devices'],
    'guest': ['view_devices']
}

# Firewall setup
allowed_ips = ['192.168.1.1', '192.168.1.2']  # Example of allowed IPs
blocked_ips = ['192.168.1.3', '192.168.1.4']  # Example of blocked IPs

def check_ip(ip):
    """Check if an IP is allowed or blocked."""
    if ip in allowed_ips:
        print(f"Access granted for IP: {ip}")
        return True
    elif ip in blocked_ips:
        print(f"Access denied for IP: {ip}")
        return False
    else:
        print(f"IP {ip} not found in any list. Access granted by default.")
        return True

def hash_password(password):
    """Hash the password using SHA-512."""
    return hashlib.sha512(password.encode()).hexdigest()

def generate_reset_token():
    """Generate a unique reset token."""
    return secrets.token_urlsafe(16)

def assign_role(username, role):
    """Assign a role to a user in the database."""
    query = "UPDATE users SET role = %s WHERE username = %s"
    db_cursor.execute(query, (role, username))
    db_connection.commit()
    print(f"Role {role} assigned to {username}.")

def check_role(username):
    """Check the role of a user in the database."""
    query = "SELECT role FROM users WHERE username = %s"
    db_cursor.execute(query, (username,))
    result = db_cursor.fetchone()
    return result[0] if result else "user"

def check_permission(username, action):
    """Check if a user has permission for an action based on their role."""
    role = check_role(username)
    if role and action in acl.get(role, []):
        return True
    return False

# Register a new user
def register_user():
    """Register a new user."""
    username = input("Enter username: ")
    password = input("Enter password: ")
    role = input("Enter role (admin/user/guest): ").strip().lower()

    # Validate password length
    if len(password) < 6:
        print("Password must be at least 6 characters long.")
        return

    # Check if the user already exists
    db_cursor.execute("SELECT username FROM users WHERE username = %s", (username,))
    if db_cursor.fetchone():
        print("User already exists!")
        return

    # If role is invalid, assign 'user' as default
    if role not in ['admin', 'user', 'guest']:
        print("Invalid role! Assigning 'user' by default.")
        role = 'user'

    # Hash the password
    hashed_password = hash_password(password)
    
    # Insert user into the database
    query = "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)"
    db_cursor.execute(query, (username, hashed_password, role))
    db_connection.commit()
    print(f"User {username} with role {role} registered successfully!")

# Login an existing user
def login_user(ip):
    """Log in an existing user."""
    # Check firewall before proceeding
    if not check_ip(ip):
        return  # If IP is blocked, deny access

    username = input("Enter username to login: ")
    password = input("Enter password: ")

    # Check if the user exists and the password matches
    db_cursor.execute("SELECT password FROM users WHERE username = %s", (username,))
    result = db_cursor.fetchone()

    if result and result[0] == hash_password(password):
        print(f"Login successful for {username}!")
        role = check_role(username)
        print(f"Your role is: {role}")
        
        # Call specific functions based on the role
        if role == "admin":
            admin_functions(username)
        elif role == "user":
            user_functions(username)
        elif role == "guest":
            guest_functions(username)
    else:
        print("Invalid username or password.")

# Example function to test different roles and actions
def admin_functions(username):
    """Admin functions to manage users, roles, and devices."""
    print("\nAdmin functions:")
    print("1. Assign Roles")
    print("2. View Logs")
    print("3. Manage Devices")
    print("4. Manage Settings")
    
    choice = input("Choose an option: ")
    if choice == '1' and check_permission(username, 'assign_roles'):
        user_to_assign = input("Enter username to assign role: ")
        role = input("Enter role (admin/user/guest): ")
        assign_role(user_to_assign, role)
    elif choice == '2' and check_permission(username, 'view_logs'):
        print("Viewing logs...")
    elif choice == '3' and check_permission(username, 'manage_devices'):
        manage_devices(username)
    elif choice == '4' and check_permission(username, 'manage_settings'):
        print("Managing settings...")
    else:
        print("Invalid option or insufficient permissions.")

def user_functions(username):
    """Normal user functions to interact with the system."""
    print("\nUser functions:")
    print("1. Change Password")
    print("2. View Devices")
    print("3. Logout")
    
    choice = input("Choose an option: ")
    if choice == '1':
        new_password = input("Enter new password: ")
        if len(new_password) < 6:
            print("Password must be at least 6 characters long.")
        else:
            hashed_password = hash_password(new_password)
            query = "UPDATE users SET password = %s WHERE username = %s"
            db_cursor.execute(query, (hashed_password, username))
            db_connection.commit()
            print(f"Password for {username} has been updated.")
    elif choice == '2' and check_permission(username, 'view_devices'):
        print("Viewing devices...")
        # Example device management: Just a placeholder to view devices.
        view_devices(username)
    elif choice == '3':
        print(f"Logging out {username}...")
    else:
        print("Invalid option.")

def guest_functions(username):
    """Guest functions to only view devices."""
    print("\nGuest functions:")
    print("1. View Devices")
    print("2. Logout")
    
    choice = input("Choose an option: ")
    if choice == '1' and check_permission(username, 'view_devices'):
        print("Viewing devices...")
        # Example device management: Just a placeholder to view devices.
        view_devices(username)
    elif choice == '2':
        print(f"Logging out {username}...")
    else:
        print("Invalid option.")

def manage_devices(username):
    """Manage smart devices (only for admin users)."""
    if check_permission(username, 'manage_devices'):
        print("\nManaging devices:")
        device_action = input("Enter device action (add/remove/list): ").strip().lower()
        if device_action == 'add':
            device_name = input("Enter device name: ")
            query = "INSERT INTO devices (device_name, status) VALUES (%s, 'active')"
            db_cursor.execute(query, (device_name,))
            db_connection.commit()
            print(f"Device {device_name} added successfully!")
        elif device_action == 'remove':
            device_name = input("Enter device name to remove: ")
            query = "DELETE FROM devices WHERE device_name = %s"
            db_cursor.execute(query, (device_name,))
            db_connection.commit()
            print(f"Device {device_name} removed successfully!")
        elif device_action == 'list':
            print("Listing all devices...")
            db_cursor.execute("SELECT device_name, status FROM devices")
            devices = db_cursor.fetchall()
            for device, status in devices:
                print(f"Device: {device}, Status: {status}")
        else:
            print("Invalid action.")
    else:
        print("You do not have permission to manage devices.")

def view_devices(username):
    """View smart devices (for user and guest)."""
    print("Listing all devices...")
    db_cursor.execute("SELECT device_name, status FROM devices")
    devices = db_cursor.fetchall()
    for device, status in devices:
        print(f"Device: {device}, Status: {status}")

# Forgot Password functionality
def forgot_password():
    """Handle forgot password functionality."""
    username = input("Enter your username to reset your password: ")
    
    # Check if the username exists in the database
    db_cursor.execute("SELECT username FROM users WHERE username = %s", (username,))
    if db_cursor.fetchone():
        reset_token = generate_reset_token()
        print(f"A reset token has been generated: {reset_token}")
        print("Please use the reset token to reset your password.")
        # Here, you could send the token via email, but for now, we'll just print it
    else:
        print("Username not found.")

# Reset Password functionality
def reset_password():
    """Reset the user's password using a reset token."""
    username = input("Enter your username: ")
    reset_token = input("Enter the reset token: ")
    new_password = input("Enter your new password: ")

    if len(new_password) < 6:
        print("Password must be at least 6 characters long.")
        return
    
    # Assuming we store the reset token somewhere for validation (e.g., in a real scenario, we would store it in the database or a session)
    # Check if the reset token matches what was sent
    if reset_token:
        hashed_password = hash_password(new_password)
        query = "UPDATE users SET password = %s WHERE username = %s"
        db_cursor.execute(query, (hashed_password, username))
        db_connection.commit()
        print("Your password has been reset successfully!")
    else:
        print("Invalid reset token.")

# Example usage of the new functions in the main loop
def main():
    print("Welcome to the Smart Home System!")
    
    # Run an action based on the role
    while True:
        action = input("Choose action (register/login/forgot_password/exit): ").strip().lower()
        if action == "register":
            register_user()
        elif action == "login":
            ip = input("Enter your IP address: ")  # Firewall check
            login_user(ip)
        elif action == "forgot_password":
            forgot_password()
        elif action == "exit":
            break
        else:
            print("Invalid action.")

if __name__ == "__main__":
    main()

# Close the database connection
db_cursor.close()
db_connection.close()
