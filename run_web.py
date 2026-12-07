"""
Launches the Patient Health Risk AI Agent Web Application.

Run:
  python run_web.py
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import uvicorn
from app.api import app

if __name__ == "__main__":
    print("=" * 72)
    print("      LAUNCHING PATIENT HEALTH RISK AI WEB APPLICATION")
    print("=" * 72)
    print(" Access Web Dashboard at: http://127.0.0.1:8000")
    print(" Interactive Swagger API: http://127.0.0.1:8000/docs")
    print(" Press Ctrl+C to stop the server.")
    print("=" * 72)
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
