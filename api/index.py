"""
Vercel Python Serverless Entrypoint
===================================
Vercel discovers `api/index.py` and runs the exported FastAPI `app` object
for all `/api/*` requests routed by `vercel.json`.
"""

import os
import sys

# Ensure project root is on sys.path when Vercel executes api/index.py
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.main import app  # noqa: E402, F401
