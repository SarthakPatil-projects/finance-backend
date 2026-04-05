from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app import db, bcrypt
from app.models import User
from app.middleware.role_required import role_required

users_bp = Blueprint("users", __name__)

# Admin: get all users
@users_bp.route("/", methods=["GET"])
@role_required("admin")
def get_all_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users]), 200


# Admin: get one user
@users_bp.route("/<int:user_id>", methods=["GET"])
@role_required("admin")
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200


# Admin: update role or status of a user
@users_bp.route("/<int:user_id>", methods=["PUT"])
@role_required("admin")
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    if "role" in data:
        if data["role"] not in ("viewer", "analyst", "admin"):
            return jsonify({"error": "Invalid role"}), 400
        user.role = data["role"]

    if "is_active" in data:
        user.is_active = bool(data["is_active"])

    if "name" in data:
        user.name = data["name"]

    db.session.commit()
    return jsonify({"message": "User updated", "user": user.to_dict()}), 200


# Admin: delete a user
@users_bp.route("/<int:user_id>", methods=["DELETE"])
@role_required("admin")
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted successfully"}), 200


# Any logged in user: view their own profile
@users_bp.route("/me", methods=["GET"])
@role_required("viewer", "analyst", "admin")
def get_my_profile():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200