from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def append_log(log_file: Path, text: str):
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{text}\n")