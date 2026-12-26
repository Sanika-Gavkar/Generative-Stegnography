from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.exceptions import InvalidSignature

# =========================
# GENERATE KEYS
# =========================

def generate_keys():

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    with open("private_key.pem", "wb") as f:

        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    with open("public_key.pem", "wb") as f:

        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

# =========================
# LOAD KEYS
# =========================

def load_public_key():

    with open("public_key.pem", "rb") as f:

        return serialization.load_pem_public_key(f.read())

def load_private_key():

    with open("private_key.pem", "rb") as f:

        return serialization.load_pem_private_key(
            f.read(),
            password=None
        )

# =========================
# ENCRYPT MESSAGE
# =========================

def encrypt_message(message):

    public_key = load_public_key()

    encrypted = public_key.encrypt(
        message.encode(),
        padding.OAEP(
            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    return encrypted

# =========================
# DECRYPT MESSAGE
# =========================

def decrypt_message(encrypted_message):

    private_key = load_private_key()

    decrypted = private_key.decrypt(
        encrypted_message,
        padding.OAEP(
            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    return decrypted.decode()

# =========================
# SIGN MESSAGE
# =========================

def sign_message(message_bytes):

    private_key = load_private_key()

    signature = private_key.sign(
        message_bytes,
        padding.PSS(
            mgf=padding.MGF1(
                hashes.SHA256()
            ),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return signature

# =========================
# VERIFY SIGNATURE
# =========================

def verify_signature(message_bytes, signature):

    public_key = load_public_key()

    try:

        public_key.verify(
            signature,
            message_bytes,
            padding.PSS(
                mgf=padding.MGF1(
                    hashes.SHA256()
                ),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except InvalidSignature:

        return False