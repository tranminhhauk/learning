from flask import Flask
from config import Config
from .extensions import db, migrate
from .routes import main_bp
from .services import build_services


def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    from . import models
    app.extensions["services"] = build_services()
    app.register_blueprint(main_bp)

    return app