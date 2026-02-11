from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, update
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt import JWT, jwt_required, current_identity, _jwt
import os


# Initialize App

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "fallback-secret")


# Setup JWT Authentication

def authenticate(username, password):
    user = db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()
    if user and user.check_password(password):
        return user

def identity(payload):
    user_id = payload["identity"]
    return db.session.get(User, user_id)

def create_access_token(user_id):
    token  = _jwt.encode(
        { "identity": user_id },
        app.config["SECRET_KEY"], algorithm="HS256"
     )
    return token

jwt = JWT(app, authenticate, identity)


# Setup Database

class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)

db = SQLAlchemy(model_class=Base)

db.init_app(app)

## Define Models

class User(db.Model):
    __tablename__ = "users"
    username: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str] = mapped_column()
    tasks: Mapped[list["Task"]] = relationship()

    def set_password(self, password: str):
        self.hashed_password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.hashed_password, password)


class Task(db.Model):
    __tablename__ = "tasks"
    title: Mapped[str] = mapped_column(unique=True)
    completed: Mapped[bool] = mapped_column(default=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

# Create tables
with app.app_context(): db.create_all()


# Define API endpoints

## User Endpoints

def is_login_request_invalid(data):
    return not data or ("username" not in data) or ("password" not in data)

@app.route("/api/users/register", methods=["POST"])
def register_user():
    '''
    Register a new user.
    Request JSON: { "username" : "michael", "password" : "xnde243" }
    '''
    data = request.get_json()
    if is_login_request_invalid(data):
        return jsonify({"error" : "Username and password are required"}), 400

    if db.session.execute(db.select(User).filter_by(username=data["username"])).first():
        return jsonify({"error": "Username already exists"}), 400

    new_user = User(username=data["username"])
    new_user.set_password(data["password"])

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"id": new_user.id, "username": new_user.username}), 201

@app.route("/api/users/login", methods=["POST"])
def login():
    data = request.get_json()
    if is_login_request_invalid(data):
        return jsonify({"error" : "Username and password are required"}), 400

    # Find the user
    user = db.session.execute(db.select(User).filter_by(username=[data["username"]])).scalar_one_or_none()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid username or password"}), 401

    token_user = authenticate(data["username"], data["password"])

    token = create_access_token(token_user)

    return jsonify({ "access_token": token })


@app.route("/api/users/me", methods=["GET"])
@jwt_required()
def get_user():
    '''
    Get the data for a single user.
    TODO: Require user authentication.
    TODO: Return tasks.
    '''
    user = db.get_or_404(User, current_identity.id)
    return jsonify({"id": user.id, "username": user.username})


@app.route("/api/users/me", methods=["DELETE"])
@jwt_required()
def delete_user():
    # TODO: Require user authentication.
    user = db.get_or_404(User, current_identity.id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message" : "user deleted"})

## Task endpoints

@app.route("/api/tasks/me", methods=["POST"])
@jwt_required()
def add_task(name):
    '''
    Add a new task for the user.
    Expects: { title : "myTask" }
    '''
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    user = current_identity
    if db.session.execute(db.select(Task).filter_by(
        title=data["title"], user_id=user.id)).first():
        return jsonify({"error": "title must be unique"}), 400

    new_task = Task(title=data["title"], user_id=current_identity.id)

    db.session.add(new_task)
    db.session.commit()

    return jsonify({"id": new_task.id, "title": new_task.title}), 201

@app.route("/api/tasks/me", methods=["DELETE"])
@jwt_required()
def delete_task():
    '''
    Delete the given task.
    Request JSON: { "task_id" : 2 }
    '''
    user = current_identity
    data = request.get_json()

    if not data or "task_id" not in data:
        return jsonify({"error": "task_id is required"}), 400

    task_id = data["task_id"]

    task = db.session.execute(
        db.select(Task).filter_by(id=task_id, user_id=user.id)
    ).scalar_one_or_none()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message" : "task deleted"})

@app.route("/api/tasks/me", methods=["PUT"])
@jwt_required()
def complete_task():
    '''
    Mark the given task as completed.
    Request JSON: { "task_id" : 3 }
    '''
    user = current_identity
    data = request.get_json()

    if not data or "task_id" not in data:
        return jsonify({"error": "task_id is required"}), 400

    task_id = data["task_id"]

    task = db.session.execute(
        db.select(Task).filter_by(id=task_id, user_id=user.id)
    ).scalar_one_or_none()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    task.completed = True
    db.session.commit()

    return jsonify({"message" : "task completed"})
