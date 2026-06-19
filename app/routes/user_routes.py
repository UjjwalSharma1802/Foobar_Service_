from flask import Blueprint, request, jsonify

from app.handlers.user_handler import UserHandler
from app.services.jwt_service import jwt_required

user_bp = Blueprint("users", __name__)

@user_bp.get("")
@jwt_required
def get_all_users():
    return UserHandler.get_all_users()


@user_bp.get("/<int:user_id>")
@jwt_required
def get_user_by_id(user_id):
    return UserHandler.get_user_by_id(user_id)


@user_bp.get("/search/username/<username>")
@jwt_required
def search_by_username(username):
    return UserHandler.get_user_by_username(username)


@user_bp.get("/search/email/<email>")
@jwt_required
def search_by_email(email):
    return UserHandler.get_user_by_email(email)


@user_bp.post("")
def create_user():
    return UserHandler.create_user()


@user_bp.post("/login")
def login():
    return UserHandler.login_user()


@user_bp.delete("/<int:user_id>")
@jwt_required
def delete_user(user_id):
    return UserHandler.delete_user(user_id)

@user_bp.post("/send-otp")
def send_otp():
    data = request.get_json()

    if not data or "email" not in data:
        return jsonify({
            "status": "error",
            "message": "Email is required"
        }), 400

    return UserHandler.send_otp(data["email"])


@user_bp.post("/verify-otp")
def verify_otp():
    data = request.get_json()

    if not data or "email" not in data or "otp" not in data:
        return jsonify({
            "status": "error",
            "message": "Email and OTP are required"
        }), 400

    return UserHandler.verify_otp(
        data["email"],
        data["otp"]
    )