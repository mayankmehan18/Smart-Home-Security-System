# generate_keys.py
import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_rsa_keys(entity_name):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    # Save private key
    with open(f"keys/{entity_name}_private.pem", "wb") as private_pem:
        private_pem.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # Save public key
    with open(f"keys/{entity_name}_public.pem", "wb") as public_pem:
        public_pem.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print(f"✅ Keys generated for {entity_name}")

if __name__ == "__main__":
    os.makedirs("keys", exist_ok=True)
    for name in ["hub", "smart_lock", "thermostat"]:  
        generate_rsa_keys(name)

