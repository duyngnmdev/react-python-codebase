from __future__ import annotations

import sys
from pathlib import Path

# Ensure `backend/` is on sys.path so `import app...` works regardless of pytest rootdir detection.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
