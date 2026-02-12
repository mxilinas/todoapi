from todoapi.extensions import db
from flask import Flask
import os

import todoapi.tasks as tasks
import todoapi.users as users
import todoapi.auth as auth

from todoapi.extensions import jwt, db, migrate


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"

    # Set the secret key through environment variable in production.
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "fallback-secret")
    app.config["JWT_TOKEN_LOCATION"] = ["headers"]
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize database and authentication manager.
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Create database tables
    with app.app_context():
        db.create_all()

    app.register_blueprint(auth.blueprint, url_prefix="/api/auth")
    app.register_blueprint(tasks.blueprint, url_prefix="/api/tasks")
    app.register_blueprint(users.blueprint, url_prefix="/api/users")

    return app
