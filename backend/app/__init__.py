
from flask import Flask

from .config import Config
from .extensions import db
from .resources import users_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    app.register_blueprint(users_bp)
    return app
