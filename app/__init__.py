from flask import Flask
from .db import init_db


def create_app() -> Flask:
    app = Flask(__name__)

    # Initialize DB (idempotent)
    init_db()

    from .routes import employees_bp
    app.register_blueprint(employees_bp)

    @app.route('/health')
    def health():
        return {'status': 'ok'}

    return app


