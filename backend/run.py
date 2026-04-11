"""Launch script for AstroVoice backend.

Sets PYTHONUTF8=1 before any IO to avoid charmap codec errors
on Windows when the agent streams emoji/unicode characters.
"""

import os
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"

# Set Swiss Ephemeris data path before any import of swisseph
# (must be set early — worker threads may not inherit set_ephe_path calls)
_ephe = Path(__file__).resolve().parent / "ephe"
os.environ["SE_EPHE_PATH"] = str(_ephe).replace("\\", "/")

for stream in (sys.stdout, sys.stderr):
    if stream and hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

import uvicorn
from app.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        log_level=settings.LOG_LEVEL.lower(),
    )
