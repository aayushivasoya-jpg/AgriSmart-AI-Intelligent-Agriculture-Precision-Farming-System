import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from .config import Config
from .db import db
from .routes import ALL_BLUEPRINTS
from .seed import seed_initial_data

jwt = JWTManager()


def create_app(config_override: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}}, supports_credentials=True)
    jwt.init_app(app)
    db.init_app(app)

    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)

    with app.app_context():
        db.init_schema()
        seed_initial_data()

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "AgriSmart AI API", "db_mode": db.mode}), 200

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(413)
    def too_large(_err):
        return jsonify({"error": "Uploaded file exceeds 10 MB limit"}), 413

    @app.errorhandler(500)
    def server_error(err):
        return jsonify({"error": f"Internal server error: {err}"}), 500

    return app
