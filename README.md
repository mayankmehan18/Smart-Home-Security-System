Smart Home Security System
===================================

--------------
PROJECT TITLE:
--------------
A Cybersecurity System for Securing Smart Home Ecosystems


===================================
HOW TO RUN THIS PROJECT (Step-by-Step)
===================================

INSTALL DEPENDENCIES:
-------------------------
Make sure Python 3.11+ is installed, then install dependencies using:
> pip install flask flask-session mysql-connector-python cryptography

SET UP MYSQL DATABASE:
--------------------------
Start MySQL and run these SQL commands:

-- Create database:
CREATE DATABASE smart_home_security;

-- Use database:
USE smart_home_security;

-- Create required tables:

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) UNIQUE,
    password TEXT,
    role ENUM('admin', 'user', 'guest')
);

CREATE TABLE device_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_name VARCHAR(255),
    message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE devices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_name VARCHAR(255),
    status ENUM('active', 'inactive') DEFAULT 'active'
);

CREATE TABLE firewall_rules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ip_address VARCHAR(100),
    status ENUM('allowed', 'blocked')
);

CREATE TABLE reset_tokens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255),
    token VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

GENERATE RSA KEYS:
-----------------------
Run this to generate keys for devices and the hub:
> python generate_keys.py

START THE FLASK UI:
------------------------
Run the main app:
> python main_app.py

Then visit:
http://localhost:5000

SIMULATE SMART DEVICE SENDING DATA:
---------------------------------------
Use these:
> python smart_lock.py
> python thermostat.py

Process message at the hub:
> python hub.py

===============
TECHNOLOGIES USED:
==================

- Python 3.11
- Flask Web Framework
- MySQL (via mysql-connector-python)
- Cryptography Library (RSA, Encryption, Digital Signature)
- Flask-Session for session management
- Bootstrap 5 for responsive UI
- Custom Blockchain for tamper-proof logging
- Jinja2 Templates

======================
FEATURES OVERVIEW:
======================

USER AUTHENTICATION & SESSION:
- Login/Registration with SHA-512 password hashing
- Role-based dashboard (Admin/User/Guest)
- Session tracking using Flask-Session
- Password reset system using token

ROLE-BASED ACCESS CONTROL:
- Roles: admin / user / guest
- Admins can manage user roles, devices, firewall, logs
- Users can view device status and logs
- Guests can only view device status

CRYPTOGRAPHY & SECURITY:
- Devices encrypt and sign messages using RSA
- Hub decrypts and verifies signature before accepting data
- Digital signature protects against spoofing

FIREWALL (IP FILTERING):
- Admins can allow/block IP addresses via UI
- Login checks user's IP address against firewall
- Blocked IPs cannot log in

DEVICE MANAGEMENT:
- Devices auto-added to DB when hub receives data
- Inactive devices rejected by the hub
- Admins can change device status via UI

LOGGING SYSTEM (MySQL):
- All messages logged with timestamps
- Filter logs by device from the dashboard

BLOCKCHAIN LOGGING:
- Verified logs are appended to a blockchain
- Immutable, tamper-evident history
- Admins can view the blockchain via UI

ACCESS CONTROL LIST (ACL):
- Admins can update user roles from dropdown
- Enforcement of role-based UI access

PASSWORD RESET:
- Users can generate a token to reset password
- Reset form verifies token before update

POLISHED UI:
- Fully styled with Bootstrap 5
- Responsive layout
- Clean forms, tables, buttons with proper alignment

===========================
FILE STRUCTURE:
===========================

- main_app.py            → Main Flask app (UI, auth, ACL, firewall, blockchain)
- smart_lock.py          → Simulated smart device (encrypted + signed)
- thermostat.py          → Thermostat device simulator
- hub.py                 → Hub decrypts, verifies, logs, and stores to blockchain
- blockchain.py          → Blockchain logic for tamper-proof storage
- generate_keys.py       → Creates RSA key pairs
- /templates/            → All HTML pages (UI, forms, dashboards)
- /static/style.css      → Custom styles
- /keys/                 → RSA public/private key files

===========================
OPTIONAL TESTING TIPS:
===========================

- Try modifying a smart device signature → hub will reject it
- Try blocking your IP from the firewall page → you'll be locked out
- Try sending fake/tampered messages → device will be marked inactive
- Log in as admin vs user vs guest → observe role-based features
- Simulate password reset flow via UI

===========================
FINAL NOTES:
===========================
- This project covers 10+ core security concepts from the course
- All features are fully working and testable
- User Interface provides complete visibility for evaluation
