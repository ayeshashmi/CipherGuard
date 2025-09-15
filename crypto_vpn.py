from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import os

class VPNCrypto:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

    def generate_keys(self, username: str):
        """Generate RSA key pair for a user."""
        try:
            private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())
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

    def handshake_generate(self, initiator: str, peer: str):
        """Generate VPN handshake payload (RSA-encrypted AES key + encrypted data)."""
        public_key_path = self.data_dir / f"{peer}_public.pem"
        if not public_key_path.exists():
            raise ValueError(f"No public key found for {peer}")
        with open(public_key_path, "rb") as f:
            public_key = serialization.load_pem_public_key(f.read(), backend=default_backend())
        session_key = os.urandom(32)
        nonce = os.urandom(16)
        cipher = Cipher(algorithms.AES(session_key), modes.CTR(nonce), backend=default_backend())
        encryptor = cipher.encryptor()
        sample_data = b"Sample VPN data"
        ciphertext = encryptor.update(sample_data) + encryptor.finalize()
        enc_key = public_key.encrypt(
            session_key,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )
        return {"enc_key": enc_key, "nonce": nonce, "ciphertext": ciphertext}

    def handshake_receive(self, peer: str, enc_key: bytes, nonce: bytes, ciphertext: bytes):
        """Decrypt VPN handshake payload using peer's private key."""
        private_key_path = self.data_dir / f"{peer}_private.pem"
        if not private_key_path.exists():
            raise ValueError(f"No private key found for {peer}")
        with open(private_key_path, "rb") as f:
            private_key = serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())
        session_key = private_key.decrypt(
            enc_key,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )
        cipher = Cipher(algorithms.AES(session_key), modes.CTR(nonce), backend=default_backend())
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        return plaintext