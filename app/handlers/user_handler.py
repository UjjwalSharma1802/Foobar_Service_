from flask import jsonify, request

from app.services.emailservices import EmailService
from app.services.user_service import UserService
from app.services.otpservices import store_otp, verify_otp


class UserHandler:

    @staticmethod
    def get_all_users():
        result = UserService.get_all_users()
        return jsonify(result), 200 if result["status"] == "success" else 400


    @staticmethod
    def get_user_by_id(user_id):
        result = UserService.get_user_by_id(user_id)
        return jsonify(result), 200 if result["status"] == "success" else 404


    @staticmethod
    def get_user_by_username(username):
        result = UserService.get_user_by_username(username)
        return jsonify(result), 200 if result["status"] == "success" else 404


    @staticmethod
    def get_user_by_email(email):
        result = UserService.get_user_by_email(email)
        return jsonify(result), 200 if result["status"] == "success" else 404


    @staticmethod
    def create_user():
        data = request.get_json(silent=True)

        result = UserService.create_user(data)

        return jsonify(result), 201 if result["status"] == "success" else 400


    @staticmethod
    def login_user():
        data = request.get_json(silent=True)

        result = UserService.login_user(data)

        return jsonify(result), 200 if result["status"] == "success" else 401


    @staticmethod
    def delete_user(user_id):
        result = UserService.delete_user(user_id)

        return jsonify(result), 200 if result["status"] == "success" else 404

    @staticmethod
    def send_otp(email):
        try:
            otp = EmailService.generate_otp()

            store_otp(email, otp)

            subject = "Your OTP Code"
            body = f"Your OTP is {otp}. Do not share it with anyone."

            result = EmailService.send_email(email, subject, body)

            return jsonify(result), 200 if result["status"] == "success" else 400

        except Exception as e:
            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500


    @staticmethod
    def verify_otp(email, otp):
        try:
            result = verify_otp(email, otp)

            return jsonify(result), 200 if result["status"] == "success" else 400

        except Exception as e:
            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500