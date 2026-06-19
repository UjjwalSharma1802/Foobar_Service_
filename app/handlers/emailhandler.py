from flask import jsonify, request
from app.services.emailservices import EmailService


class EmailHandler:

    @staticmethod
    def send_email():
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "status": "error",
                "message": "Request body must be JSON"
            }), 400

        to_email = data.get("to_email")
        subject = data.get("subject")
        body = data.get("body")

        result = EmailService.send_email(
            to_email,
            subject,
            body
        )

        return jsonify(result), 200 if result["status"] == "success" else 400