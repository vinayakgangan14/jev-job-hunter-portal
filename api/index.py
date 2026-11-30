"""
Vercel Serverless Entrypoint for JEV Global Job Hunter & Autonomous CRM.
Exposes the FastAPI 'app' instance for Vercel's Python runtime.
"""
import sys
import os

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_dir = os.path.join(root_dir, "backend")

if root_dir not in sys.path:
    sys.path.insert(0, root_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from backend.app import app
