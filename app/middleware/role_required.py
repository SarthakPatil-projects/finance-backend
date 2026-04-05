from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models import User

def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def decorated(*args, **kwargs):
            verify_jwt_in_request()
            user_id = int(get_jwt_identity())
            user = User.query.get(user_id)

            if not user:
                return jsonify({"error": "User not found"}), 404

            if not user.is_active:
                return jsonify({"error": "Your account is deactivated"}), 403

            if user.role not in roles:
                return jsonify({"error": f"Access denied. Required role: {list(roles)}"}), 403

            return fn(*args, **kwargs)
        return decorated
    return wrapper