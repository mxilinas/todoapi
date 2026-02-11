from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.orm import Mapped, mapped_column

# Initialize App

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"

# Initialize Database

class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)

db = SQLAlchemy(model_class=Base)

db.init_app(app)

# Define Models

class User(db.Model):
    __tablename__ = "users"
    username: Mapped[str] = mapped_column(unique=True)
    tasks: Mapped[list["Task"]] = relationship()
    # TODO: Add hashed_password

class Task(db.Model):
    __tablename__ = "tasks"
    title: Mapped[str] = mapped_column(unique=True)
    completed: Mapped[bool] = mapped_column()
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

with app.app_context(): db.create_all() # Create tables

# Define API endpoints

## Users

@app.route("/api/users", methods=["GET"])
def get_registered_users():
    '''
    Get all registered users.
    TODO: Require admin privileges.
    '''
    users = db.session.execute(db.select(User)).scalars().all()
    user_list = [{"id": u.id, "username": u.username} for u in users]
    return jsonify(user_list)


@app.route("/api/users", methods=["POST"])
def register_user():
    data = request.get_json()
    if not data or "username" not in data:
        return jsonify({"error" : "username required"}), 400

    if db.session.execute(db.select(User).filter_by(username=data["username"])).first():
        return jsonify({"error": "username already exists"}), 400

    new_user = User(username=data["username"])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"id": new_user.id, "username": new_user.username}), 201


@app.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    '''
    Get the data from a single user.
    TODO: Require user authentication.
    '''
    user = db.get_or_404(User, user_id)
    return jsonify({"id": user.id, "username": user.username})


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    # TODO: Require user authentication.
    user = db.get_or_404(User, user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message" : "user deleted"})
