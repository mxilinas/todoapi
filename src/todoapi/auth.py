from flask import request, jsonify, Blueprint
from flask_jwt_extended import create_access_token
from todoapi.models import User
from todoapi.extensions import db

blueprint = Blueprint("auth", __name__)


def is_login_request_invalid(data):
    return not data or ("username" not in data) or ("password" not in data)


@blueprint.route("/register", methods=["POST"])
def register_user():
    """
    Register a new user.
    Request JSON: { "username": "michael", "password": "xnde243" }
    Response JSON: { "id": "334", "username": "michael" }
    """
    data = request.get_json()

    # Validate input
    if is_login_request_invalid(data):
        return jsonify({"error": "Username and password are required"}), 400

    username = data["username"]
    password = data["password"]

    # Check if user already exists
    existing_user = db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()
    if existing_user:
        return jsonify({"error": "Username already exists"}), 400

    # Create new user
    new_user = User(username=username)
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return (
        jsonify(
            {
                "id": new_user.id,
                "username": new_user.username,
            }
        ),
        201,
    )


@blueprint.route("/login", methods=["POST"])
def login():
    """
    Authenticate a user and return a JWT token.
    Request JSON: { "username": "michael", "password": "xnde243" }
    """
    data = request.get_json()
    if is_login_request_invalid(data):
        return jsonify({"error": "Username and password are required"}), 400

    username = data["username"]
    password = data["password"]

    # Find the user
    user = db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid username or password"}), 401

    access_token = create_access_token(identity=str(user.id))

    return jsonify({"access_token": access_token})
