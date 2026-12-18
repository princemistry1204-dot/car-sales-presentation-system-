"""AutoDrive - Car Sales Prediction System.

Launches the Flask backend and the Streamlit frontend together.
Press Ctrl+C to stop both.

    python run.py
"""

import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent


def main():
    backend = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "backend" / "controller.py")],
        cwd=PROJECT_ROOT,
    )
    frontend = None
    try:
        # Give the backend a moment to come up before Streamlit starts.
        time.sleep(2)
        frontend = subprocess.Popen(
            [
                sys.executable, "-m", "streamlit", "run",
                str(PROJECT_ROOT / "frontend" / "app.py"),
                "--server.port", "8501",
            ],
            cwd=PROJECT_ROOT,
        )
        backend.wait()
    except KeyboardInterrupt:
        pass
    finally:
        for proc in (frontend, backend):
            if proc and proc.poll() is None:
                proc.terminate()


if __name__ == "__main__":
    main()
