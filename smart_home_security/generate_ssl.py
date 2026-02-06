from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.x509 import CertificateBuilder, Name, NameAttribute
from cryptography.x509.oid import NameOID
from datetime import datetime, timedelta
import cryptography.hazmat.primitives.serialization as serialization

# Create RSA private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=4096
)

# Create self-signed certificate
subject = issuer = Name([
    NameAttribute(NameOID.COUNTRY_NAME, u"US"),
    NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"California"),
    NameAttribute(NameOID.LOCALITY_NAME, u"San Francisco"),
    NameAttribute(NameOID.ORGANIZATION_NAME, u"My Smart Home Security"),
    NameAttribute(NameOID.COMMON_NAME, u"localhost"),
])

certificate = CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(
    private_key.public_key()
).serial_number(1000).not_valid_before(datetime.utcnow()).not_valid_after(
    datetime.utcnow() + timedelta(days=365)
).add_extension(
    cryptography.x509.SubjectAlternativeName([cryptography.x509.DNSName(u"localhost")]),
    critical=False
).sign(private_key, hashes.SHA256())

# Save private key and certificate to files
with open("server.key", "wb") as key_file:
    key_file.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    ))

with open("server.crt", "wb") as cert_file:
    cert_file.write(certificate.public_bytes(serialization.Encoding.PEM))

print("Self-signed certificate and private key generated!")
