"""
CipherGuard - Public Key Encryption Simulation

Run instructions:
1) Create a virtual environment (recommended):
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   .\.venv\Scripts\activate  # Windows PowerShell

2) Install dependencies:
   pip install -r requirements.txt

3) Run the app:
   python main.py

Files:
- main.py            : App entry
- ui_main.py         : PyQt UI
- auth.py            : Signup/Signin/Logout user system
- crypto_email.py    : Email RSA encrypt/decrypt
- crypto_vpn.py      : VPN handshake (RSA->AES) + AES encrypt/decrypt
- crypto_signature.py: RSA sign & verify
- utils.py           : helpers (file IO, key storage, logging)
- data/users.json    : example users db
- data/keys/         : store keys

NOTE: This is a learning/demo project. Do NOT use for production secrets.