"""First-run setup and local launch for Antigravity on Windows, Linux or macOS."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import venv

os.chdir(Path(__file__).resolve().parent)
npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
if not npm:
    sys.exit("Install Node.js 24 and reopen your terminal.")
python = Path(".venv/Scripts/python.exe" if os.name=="nt" else ".venv/bin/python")
if not python.exists():
    venv.create(".venv", with_pip=True)
def run(*args):
    subprocess.run(args, check=True)
run(python, "-m", "pip", "install", "-r", "requirements.txt")
if not Path("node_modules/.bin/esbuild").exists() and not Path("node_modules/.bin/esbuild.cmd").exists():
    run(npm, "ci", "--no-audit", "--no-fund")
run(npm, "run", "build")
run(python, "-m", "unittest", "-v")
run(python, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8765")
