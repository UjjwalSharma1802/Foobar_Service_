from app.services.jwt_service import generate_token
import logging
from datetime import datetime
from app.database.db import bcrypt, db, get_model, model_to_dict


logger = logging.getLogger(__name__)


class UserService:

    @staticmethod
    def user_model():
        return get_model("user")
    
    @staticmethod
    def get_all_users():
        try:
            User = UserService.user_model()
            users = db.session.query(User).filter_by(is_active=True).all()
            return {
                "status": "success",
                "data": [model_to_dict(user, ["password"]) for user in users],
                "count": len(users)
            }
        except Exception as e:
            logger.error(f"get_all_users error: {str(e)}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }
    
    @staticmethod
    def get_user_by_id(user_id):
        try:
            User = UserService.user_model()
            user = db.session.query(User).filter_by(user_id=user_id, is_active=True).first()
            if not user:
                return {
                    "status": "error",
                    "message": f"User with id {user_id} not found"
                }
            return {
                "status": "success",
                "data": model_to_dict(user, ["password"])
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    @staticmethod
    def get_user_by_username(username):
        try:
            User = UserService.user_model()
            user = db.session.query(User).filter_by(username=username, is_active=True).first()
            if not user:
                return {
                    "status": "error",
                    "message": f"User with username '{username}' not found"
                }
            return {
                "status": "success",
                "data": model_to_dict(user, ["password"])
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    @staticmethod
    def get_user_by_email(email):
        try:
            User = UserService.user_model()
            user = db.session.query(User).filter_by(email=email, is_active=True).first()
            if not user:
                return {
                    "status": "error",
                    "message": f"User with email '{email}' not found"
                }
            return {
                "status": "success",
                "data": model_to_dict(user, ["password"])
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    @staticmethod
    def create_user(data):
        try:
            if not data:
                return {
                    "status": "error",
                    "message": "Request body must be JSON"
                }

            username = data.get("username")
            email = data.get("email")
            password = data.get("password")
            first_name = data.get("first_name")
            last_name = data.get("last_name")
            phone_number = data.get("phone_number") or data.get("phone_no")

            for field in ("username", "email", "password"):
                if not data.get(field):
                    return {
                        "status": "error",
                        "message": f"Missing required field: {field}"
                    }

            User = UserService.user_model()
            existing_user = db.session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                logger.warning(f"Registration failed: Username '{username}' or email '{email}' already exists")
                return {
                    "status": "error",
                    "message": "Username or email already exists"
                }
            
            hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

            new_user = User(
                username=username,
                email=email,
                password=hashed_password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                is_active=True
            )
            
            db.session.add(new_user)
            db.session.commit()
            
            logger.info(f"User '{username}' registered successfully with ID: {new_user.user_id}")
            return {
                "status": "success",
                "message": "User created successfully",
                "data": model_to_dict(new_user, ["password"])
            }
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating user '{username}': {str(e)}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }

    @staticmethod
    def login_user(data):
        try:
            if not data:
                return {
                    "status": "error",
                    "message": "Request body must be JSON"
                }

            username_or_email = data.get("username_or_email")
            password = data.get("password")

            if not username_or_email or not password:
                return {
                    "status": "error",
                    "message": "username_or_email and password are required"
                }

            User = UserService.user_model()
            user = db.session.query(User).filter(
                ((User.username == username_or_email) | (User.email == username_or_email)) &
                (User.is_active == True)
            ).first()

            if not user:
                logger.warning(
                    f"Failed login attempt: User '{username_or_email}' not found"
                )
                return {
                    "status": "error",
                    "message": "Invalid username/email or password"
                }

            if not bcrypt.check_password_hash(user.password, password):
                logger.warning(
                    f"Failed login attempt: Incorrect password for user '{user.username}'"
                )
                return {
                    "status": "error",
                    "message": "Invalid username/email or password"
                }

            token = generate_token(
                user.user_id,
                user.username
            )

            logger.info(
                f"User '{user.username}' successfully logged in (ID: {user.user_id})"
            )

            return {
                "status": "success",
                "message": "Login successful",
                "token": token,
                "data": model_to_dict(user, ["password"])
            }

        except Exception as e:
            logger.error(
                f"Database error during login for '{username_or_email}': {str(e)}",
                exc_info=True
            )
            return {
                "status": "error",
                "message": "An internal server error occurred"
            }
    
    @staticmethod
    def delete_user(user_id):
        try:
            User = UserService.user_model()
            user = db.session.query(User).filter_by(user_id=user_id).first()
            if not user:
                return {
                    "status": "error",
                    "message": f"User with id {user_id} not found"
                }
            
            user.is_active = False
            db.session.commit()
            
            logger.info(f"User ID {user_id} soft deleted")
            return {
                "status": "success",
                "message": "User deleted successfully"
            }
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting user ID {user_id}: {str(e)}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }
