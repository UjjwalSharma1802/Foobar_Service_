import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import jsonify, request
import dotenv
import os

dotenv.load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")


def generate_token(user_id, username):
    payload = {
        "user_id": user_id,
        "username": username,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm="HS256"
    )

    return token


def validate_token(token):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=["HS256"]
        )

        return {
            "status": "success",
            "data": payload
        }

    except jwt.ExpiredSignatureError:
        return {
            "status": "error",
            "message": "Token has expired"
        }

    except jwt.InvalidTokenError:
        return {
            "status": "error",
            "message": "Invalid token"
        }


def jwt_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({"status": "error", "message": "Token is missing"}), 401

        token = auth_header.replace("Bearer ", "")
        result = validate_token(token)

        if result["status"] != "success":
            return jsonify(result), 401

        return func(*args, **kwargs)

    return wrapper
    
