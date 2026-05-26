import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=== 1. Installing dependencies ===")
subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"],
               capture_output=True)

print("=== 2. Parsing files ===")
result = subprocess.run([sys.executable, "manage.py", "ingest"],
                        capture_output=True, text=True)
print(result.stdout)
if result.stderr:
    print(result.stderr)

print("=== 3. Rulings in DB ===")
result = subprocess.run([sys.executable, "manage.py", "show"],
                        capture_output=True, text=True)
print(result.stdout)

print("=== 4. Starting FastAPI server ===")
print("Open http://localhost:8000/docs in browser")
subprocess.run([sys.executable, "-m", "uvicorn", "src.main:app",
                "--host", "0.0.0.0", "--port", "8000"])
