# backend/src/app/__init__.py
from flask import Flask
from .data import load_transactions

def create_app():
    app = Flask(__name__)

    load_transactions()

    from .routes_transactions import bp as tx_bp
    from .routes_stats import bp as stats_bp

    app.register_blueprint(tx_bp)
    app.register_blueprint(stats_bp)

    # optional frontend serving
    try:
        from .routes_frontend import bp as frontend_bp
        app.register_blueprint(frontend_bp)
    except ImportError:
        pass

    return app
