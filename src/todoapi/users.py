from flask import request, jsonify, Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from todoapi.models import User
from todoapi.extensions import db
from flask_jwt_extended import create_access_token

blueprint = Blueprint("users", __name__)


@blueprint.route("/me", methods=["GET"])
@jwt_required()
def get_user():
    """
    Get the data for a single user.
    """
    user_id = get_jwt_identity()

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    tasks = [
        {"id": t.id, "title": t.title, "completed": t.completed} for t in user.tasks
    ]

    return jsonify({"id": user.id, "username": user.username, "tasks": tasks}), 200


@blueprint.route("/me", methods=["DELETE"])
@jwt_required()
def delete_user():
    user_id = get_jwt_identity()

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "user deleted"}), 200
