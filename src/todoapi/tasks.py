from flask import request, jsonify, Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from todoapi.models import Task
from todoapi.extensions import db

blueprint = Blueprint("tasks", __name__)


@blueprint.route("/me", methods=["POST"])
@jwt_required()
def add_task():
    """
    Add a new task for the user.
    Expects: { title : "myTask" }
    """
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    user_id = get_jwt_identity()

    if db.session.execute(
        db.select(Task).filter_by(title=data["title"], user_id=user_id)
    ).first():
        return jsonify({"error": "title must be unique"}), 400

    new_task = Task(title=data["title"], user_id=user_id)

    db.session.add(new_task)
    db.session.commit()

    return jsonify({"id": new_task.id, "title": new_task.title}), 201


@blueprint.route("/me", methods=["DELETE"])
@jwt_required()
def delete_task():
    """
    Delete the given task.
    Request JSON: { "task_id" : 2 }
    """
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data or "task_id" not in data:
        return jsonify({"error": "task_id is required"}), 400

    task_id = data["task_id"]

    task = db.session.execute(
        db.select(Task).filter_by(id=task_id, user_id=user_id)
    ).scalar_one_or_none()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message": "task deleted"}), 200


@blueprint.route("/me", methods=["PUT"])
@jwt_required()
def complete_task():
    """
    Mark the given task as completed.
    Request JSON: { "task_id" : 3 }
    """
    user_id = get_jwt_identity()

    data = request.get_json()

    if not data or "task_id" not in data:
        return jsonify({"error": "task_id is required"}), 400

    task_id = data["task_id"]

    task = db.session.execute(
        db.select(Task).filter_by(id=task_id, user_id=user_id)
    ).scalar_one_or_none()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    task.completed = True
    db.session.commit()

    return jsonify({"message": "task completed"}), 200
