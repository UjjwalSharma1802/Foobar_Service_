from app.database.db import db
from sqlalchemy import text
from flask import current_app


def get_schema():
    schema = current_app.config.get("DB_SCHEMA")

    if not schema:
        raise Exception("DB_SCHEMA not set")

    return schema


def store_otp(email, otp):
    schema = get_schema()

    try:
        query = text(f"""
        INSERT INTO "{schema}"."otp_verification" (email, otp)
        VALUES (:email, :otp)
        """)

        db.session.execute(query, {"email": email, "otp": otp})
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        print("STORE OTP ERROR:", str(e))


def get_otp(email):
    schema = get_schema()

    try:
        query = text(f"""
        SELECT otp
        FROM "{schema}"."otp_verification"
        WHERE email = :email
        ORDER BY id DESC
        LIMIT 1
        """)

        result = db.session.execute(query, {"email": email}).fetchone()

        if result:
            return result[0]

        return None

    except Exception as e:
        print("GET OTP ERROR:", str(e))
        return None


def delete_otp(email):
    schema = get_schema()

    try:
        query = text(f"""
        DELETE FROM "{schema}"."otp_verification"
        WHERE email = :email
        """)

        db.session.execute(query, {"email": email})
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        print("DELETE OTP ERROR:", str(e))


def verify_otp(email, otp):
    db_otp = get_otp(email)

    if not db_otp:
        return {"status": "error", "message": "OTP not found"}

    if str(db_otp) != str(otp):
        return {"status": "error", "message": "Invalid OTP"}

    delete_otp(email)

    return {"status": "success", "message": "OTP verified"}