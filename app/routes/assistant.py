from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..services.ai_assistant_service import ask_assistant
from ..utils.validators import validate_required_str

assistant_bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")


@assistant_bp.post("/chat")
@jwt_required()
def chat():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        message = validate_required_str(data, "message", "Message")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    user = db.query_one("SELECT full_name, location, farm_size_hectares FROM users WHERE id = ?", (user_id,))
    context = (
        f"Farmer: {user['full_name']}, Location: {user.get('location', 'Unknown')}, "
        f"Farm Size: {user.get('farm_size_hectares', 2.5)} ha"
        if user else ""
    )

    db.execute(
        "INSERT INTO chat_messages (user_id, role, message, provider) VALUES (?, 'user', ?, 'user')",
        (user_id, message),
    )

    language = str(data.get("language", "English")).strip() or "English"
    res = ask_assistant(message, current_app.config.get("GEMINI_API_KEY", ""), context=context, language=language)
    msg_id = db.execute(
        "INSERT INTO chat_messages (user_id, role, message, provider) VALUES (?, 'assistant', ?, ?)",
        (user_id, res["reply"], res["provider"]),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "AI_CHAT", "assistant", f"Provider: {res['provider']}"),
    )
    saved = db.query_one("SELECT * FROM chat_messages WHERE id = ?", (msg_id,))
    return jsonify({"reply": saved}), 200


@assistant_bp.get("/history")
@jwt_required()
def chat_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM chat_messages WHERE user_id = ? ORDER BY id ASC LIMIT 60",
        (user_id,),
    )
    return jsonify({"history": rows}), 200


@assistant_bp.delete("/history")
@jwt_required()
def clear_chat():
    user_id = int(get_jwt_identity())
    db.execute("DELETE FROM chat_messages WHERE user_id = ?", (user_id,))
    return jsonify({"message": "Chat history cleared"}), 200
