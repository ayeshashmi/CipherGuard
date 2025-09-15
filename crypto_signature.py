from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
import os

class SignatureCrypto:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

    def generate_keys(self, username: str):
        """Generate RSA key pair for a user and save to files."""
        try:
            private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())
            public_key = private_key.public_key()

            # Save private key
            private_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            with open(self.data_dir / f"{username}_private.pem", "wb") as f:
                f.write(private_pem)

            # Save public key
            public_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            with open(self.data_dir / f"{username}_public.pem", "wb") as f:
                f.write(public_pem)

            return True, "Keys generated successfully"
        except Exception as e:
            return False, f"Key generation failed: {str(e)}"

    def sign_message(self, username: str, message: bytes) -> bytes:
        """Sign a message with the user's private key."""
        private_key_path = self.data_dir / f"{username}_private.pem"
        if not private_key_path.exists():
            raise ValueError(f"No private key found for {username}")

        with open(private_key_path, "rb") as f:
            private_key = serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())

        message_hash = hashes.Hash(hashes.SHA256(), backend=default_backend())
        message_hash.update(message)
        digest = message_hash.finalize()

        signature = private_key.sign(
            digest,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256()
        )
        return signature

    def verify_signature(self, target: str, message: bytes, signature: bytes) -> bool:
        """Verify a signature with the target's public key."""
        public_key_path = self.data_dir / f"{target}_public.pem"
        if not public_key_path.exists():
            raise ValueError(f"No public key found for {target}")

        with open(public_key_path, "rb") as f:
            public_key = serialization.load_pem_public_key(f.read(), backend=default_backend())

        message_hash = hashes.Hash(hashes.SHA256(), backend=default_backend())
        message_hash.update(message)
        digest = message_hash.finalize()

        try:
            public_key.verify(
                signature,
                digest,
                padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False