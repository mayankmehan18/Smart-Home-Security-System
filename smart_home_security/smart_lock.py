import json
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from datetime import datetime

# Load Smart Lock's private key for signing
with open("keys/smart_lock_private.pem", "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None,
    )

# Load Hub's public key for encryption
with open("keys/hub_public.pem", "rb") as key_file:
    hub_public_key = serialization.load_pem_public_key(key_file.read())

# Prepare the smart lock data
data = {
    "device": "Smart Lock",
    "status": "locked",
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

# Sign the original (unencrypted) message
signature = private_key.sign(
    message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# Save encrypted message and signature
with open("smart_lock_secure_message.json", "w") as f:
    json.dump({
        "encrypted_message": encrypted_message.hex(),
        "signature": signature.hex()
    }, f)

print("🔐 Encrypted and signed message saved.")
