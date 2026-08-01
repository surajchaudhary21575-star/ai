from flask import Flask
from flask import session
from app.config import Config
from app.database import init_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    init_db(app)

    from app.routes import register_routes
    register_routes(app)

    return app
