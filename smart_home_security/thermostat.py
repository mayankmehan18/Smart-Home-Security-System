import json
import random
from datetime import datetime
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

# Load thermostat's private key for signing
with open("keys/thermostat_private.pem", "rb") as key_file:
    private_key = serialization.load_pem_private_key(key_file.read(), password=None)

# Load hub's public key for encryption
with open("keys/hub_public.pem", "rb") as key_file:
    hub_public_key = serialization.load_pem_public_key(key_file.read())

# Simulate temperature reading
data = {
    "device": "Thermostat",
    "temperature": round(random.uniform(20.0, 30.0), 2),
    "timestamp": str(datetime.now())
}

message = json.dumps(data).encode()

# Encrypt the message with hub's public key
encrypted_message = hub_public_key.encrypt(
    message,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

# Sign the original message with thermostat's private key
signature = private_key.sign(
    message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# Save the encrypted message and signature
with open("thermostat_secure_message.json", "w") as f:
    json.dump({
        "message_type": "thermostat",
        "encrypted_message": encrypted_message.hex(),
        "signature": signature.hex()
    }, f)

print("🌡️ Encrypted and signed thermostat data saved.")
