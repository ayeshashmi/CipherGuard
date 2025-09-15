from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend

class EmailCrypto:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

    def generate_keys(self, username: str):
        try:
            private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            public_key = private_key.public_key()
            private_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            with open(self.data_dir / f"{username}_private.pem", "wb") as f:
                f.write(private_pem)
            public_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            with open(self.data_dir / f"{username}_public.pem", "wb") as f:
                f.write(public_pem)
            return True, "Keys generated successfully"
        except Exception as e:
            return False, f"Key generation failed: {str(e)}"

    def encrypt(self, recipient: str, plaintext: bytes) -> bytes:
        public_key_path = self.data_dir / f"{recipient}_public.pem"
        if not public_key_path.exists():
            raise ValueError(f"No public key found for {recipient}")
        with open(public_key_path, "rb") as f:
            public_key = serialization.load_pem_public_key(f.read())
        ciphertext = public_key.encrypt(
            plaintext,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )
        return ciphertext

    def decrypt(self, username: str, ciphertext: bytes) -> bytes:
        private_key_path = self.data_dir / f"{username}_private.pem"
        if not private_key_path.exists():
            raise ValueError(f"No private key found for {username}")
        with open(private_key_path, "rb") as f:
            private_key = serialization.load_pem_private_key(f.read(), password=None)
        plaintext = private_key.decrypt(
            ciphertext,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )
        return plaintext