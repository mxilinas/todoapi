from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, update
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
    completed: Mapped[bool] = mapped_column(default=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

with app.app_context(): db.create_all() # Create tables

# Define API endpoints

## User Endpoints
 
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

## Task endpoints

@app.route("/api/tasks/", methods=["POST"])
def add_task(name, user_id):
    '''
    Add a new task for the given user.
    Expects: { user_id: "3", title : "myTask" }
    '''
    data = request.get_json()

    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    if db.session.execute(db.select(Task).filter_by(title=data["title"])).first():
        return jsonify({"error": "title must be unique"}), 400

    # TODO: Require authentication from that user.

    new_task = Task(
        title=data["title"],
        user_id=int(data["user_id"])
    )

    db.session.add(new_task)
    db.session.commit()

    return jsonify({"id": new_task.id, "title": new_task.title}), 201

@app.route("/api/tasks/", methods=["DELETE"])
def delete_task(task_id):
    # TODO: Require user authentication.
    task = db.get_or_404(Task, task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message" : "task deleted"})

@app.route("/api/tasks/", methods=["PUT"])
def complete_task(task_id):
    '''
    Mark the given task as completed.
    Request: { task_id : "3" }
    '''
    task = db.get_or_404(Task, task_id)

    # TODO: Require user authentication.

    db.session.execute((
        update(Task)
        .where(Task.id == task_id)
        .values(completed=True)
    ))

    db.session.commit()

    return jsonify({"message" : "task deleted"})
