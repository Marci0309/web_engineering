# backend/src/app/routes_frontend.py
from flask import Blueprint, send_from_directory
from pathlib import Path

bp = Blueprint("frontend", __name__)

# this file: backend/src/app/routes_frontend.py
# parents[2] = backend
# parents[3] = PROJECT root
BACKEND_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BACKEND_DIR.parent / "frontend"

SRC_DIR = FRONTEND_DIR / "src"
CSS_DIR = FRONTEND_DIR / "css"
JS_DIR = FRONTEND_DIR / "js"


@bp.route("/")
def index():
    return send_from_directory(SRC_DIR, "index.html")


@bp.route("/transactions.html")
def transactions_page():
    return send_from_directory(SRC_DIR, "transactions.html")


@bp.route("/stats.html")
def stats_page():
    return send_from_directory(SRC_DIR, "stats.html")


@bp.route("/css/<path:path>")
def css(path):
    return send_from_directory(CSS_DIR, path)


@bp.route("/js/<path:path>")
def js(path):
    return send_from_directory(JS_DIR, path)
