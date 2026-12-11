from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def role_required(*roles: str):
    """Ensure the authenticated JWT user holds one of the allowed roles."""
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user_role = claims.get("role", "farmer")
            if user_role not in roles:
                return jsonify({"error": "Insufficient permissions for this resource"}), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper
