import json
from datetime import datetime
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
import mysql.connector
from blockchain import Blockchain  # 🔗 NEW: import blockchain logic

# === Helper: Load public key based on device name ===
def load_device_public_key(device_name):
    path = f"keys/{device_name}_public.pem"
    with open(path, "rb") as key_file:
        return serialization.load_pem_public_key(key_file.read())

# === Load hub's private key for decryption ===
with open("keys/hub_private.pem", "rb") as key_file:
    hub_private_key = serialization.load_pem_private_key(key_file.read(), password=None)

# === Load or create blockchain ===
blockchain = Blockchain()
blockchain.load_from_file("blockchain.json")

# === Ask for the input message file ===
file_choice = input("Enter message file to load (e.g. smart_lock_secure_message.json / thermostat_secure_message.json): ").strip()

# === Load message file ===
with open(file_choice, "r") as f:
    data = json.load(f)
    encrypted_message = bytes.fromhex(data["encrypted_message"])
    signature = bytes.fromhex(data["signature"])

# === Connect to MySQL ===
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="ashima@123",
    database="smart_home_security",
    port=3306
)
cursor = db.cursor(dictionary=True)

# === Decrypt the message ===
try:
    decrypted_message = hub_private_key.decrypt(
        encrypted_message,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    parsed = json.loads(decrypted_message)
    original_device_name = parsed["device"]
    device_name = original_device_name.lower().replace(" ", "_")
    print(f"🔍 Message received from: {original_device_name}")

    # === Check if device exists ===
    cursor.execute("SELECT * FROM devices WHERE device_name = %s", (original_device_name,))
    device_entry = cursor.fetchone()

    if not device_entry:
        cursor.execute("INSERT INTO devices (device_name, status) VALUES (%s, 'active')", (original_device_name,))
        db.commit()
        print(f"🆕 New device '{original_device_name}' added.")
    elif device_entry['status'] == 'inactive':
        print(f"🚫 Device '{original_device_name}' is inactive. Ignoring message.")
        exit()

    # === Verify Signature ===
    public_key = load_device_public_key(device_name)
    public_key.verify(
        signature,
        decrypted_message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    print("✅ Signature verified.")
    print("📨 Message content:")
    print(json.dumps(parsed, indent=4))

    # === Log to MySQL ===
    cursor.execute("INSERT INTO device_logs (device_name, message) VALUES (%s, %s)", (original_device_name, json.dumps(parsed)))
    db.commit()
    print("🗃️ Logged to database.")

    # === Add to blockchain ===
    blockchain.add_block(parsed)
    blockchain.save_to_file("blockchain.json")
    print("🔗 Added to blockchain.")

except Exception as e:
    print("❌ Verification or decryption failed!")
    print("Reason:", e)
    try:
        parsed = json.loads(decrypted_message)
        device_name = parsed.get("device", None)
        if device_name:
            cursor.execute("UPDATE devices SET status = 'inactive' WHERE device_name = %s", (device_name,))
            db.commit()
            print(f"🚫 Device '{device_name}' marked as inactive due to failed verification.")
    except:
        pass
