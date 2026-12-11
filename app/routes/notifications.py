from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notifications_bp.get("")
@jwt_required()
def list_notifications():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 30",
        (user_id,),
    )
    for r in rows:
        r["is_read"] = bool(r["is_read"])
    unread = sum(1 for r in rows if not r["is_read"])
    return jsonify({"notifications": rows, "unread_count": unread}), 200


@notifications_bp.patch("/<int:notif_id>/read")
@jwt_required()
def mark_read(notif_id: int):
    user_id = int(get_jwt_identity())
    db.execute("UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?", (notif_id, user_id))
    return jsonify({"message": "Marked as read"}), 200


@notifications_bp.post("/read-all")
@jwt_required()
def mark_all_read():
    user_id = int(get_jwt_identity())
    db.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
    return jsonify({"message": "All notifications marked as read"}), 200
