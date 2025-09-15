import json
from pathlib import Path
import bcrypt

class AuthSystem:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)
        self.users_file = self.data_dir / "users.json"
        self.current_user = None
        self._load_users()

    def _load_users(self):
        try:
            if not self.users_file.exists():
                with open(self.users_file, "w") as f:
                    json.dump({}, f)
                self.users = {}
                return

            with open(self.users_file, "r") as f:
                data = json.load(f)

            # Handle old list-based format (e.g., {"users": [...]})
            if isinstance(data, dict) and "users" in data and isinstance(data["users"], list):
                print(f"Warning: Converting list-based {self.users_file} to dictionary format")
                new_users = {}
                for user in data["users"]:
                    if isinstance(user, dict) and "username" in user:
                        username = user["username"]
                        # Map old fields to new format (assume dk is hashed password)
                        new_users[username] = {
                            "email": username,  # Assume username is email for old format
                            "password": user.get("dk", ""),  # Use dk as password
                            "full_name": ""
                        }
                self.users = new_users
                self._save_users()
            # Handle correct dictionary format
            elif isinstance(data, dict):
                self.users = data
            else:
                print(f"Error: {self.users_file} is not a dictionary or list-based format, resetting to empty dict")
                self.users = {}
                self._save_users()

        except json.JSONDecodeError:
            print(f"Error: Corrupted {self.users_file}, resetting to empty dict")
            self.users = {}
            self._save_users()
        except Exception as e:
            print(f"Error loading users: {str(e)}")
            self.users = {}
            self._save_users()

    def _save_users(self):
        try:
            with open(self.users_file, "w") as f:
                json.dump(self.users, f, indent=4)
        except Exception as e:
            print(f"Error saving users: {str(e)}")

    def signup(self, username: str, email: str, password: str, full_name: str = ""):
        try:
            # Ensure self.users is a dictionary
            if not isinstance(self.users, dict):
                print(f"Warning: self.users is not a dictionary, resetting")
                self.users = {}
                self._save_users()

            if username in self.users:
                return False, "Username already exists"
            if any(user.get("email") == email for user in self.users.values()):
                return False, "Email already exists"
            if not username or not email or not password:
                return False, "Username, email, and password are required"

            hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            self.users[username] = {
                "email": email,
                "password": hashed_password,
                "full_name": full_name
            }
            self._save_users()
            return True, "Signup successful"
        except Exception as e:
            return False, f"Signup failed: {str(e)}"

    def signin(self, login_id: str, password: str):
        try:
            # Ensure self.users is a dictionary
            if not isinstance(self.users, dict):
                print(f"Warning: self.users is not a dictionary, resetting")
                self.users = {}
                self._save_users()

            user = None
            if "@" in login_id:
                user = next((u for u in self.users.values() if u.get("email") == login_id), None)
                username = next((k for k, v in self.users.items() if v.get("email") == login_id), None)
            else:
                username = login_id
                user = self.users.get(username)

            if user and bcrypt.checkpw(password.encode("utf-8"), user["password"].encode("utf-8")):
                self.current_user = username
                return True, "Signin successful"
            return False, "Invalid credentials"
        except Exception as e:
            return False, f"Signin failed: {str(e)}"

    def logout(self):
        self.current_user = None

    def get_user_info(self, username: str):
        return self.users.get(username, {})