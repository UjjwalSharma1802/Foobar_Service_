import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
    handlers=[
        RotatingFileHandler(
            'logs/app.log',
            maxBytes=5000000,
            backupCount=3,
            encoding='utf-8'
        ),
        logging.StreamHandler()
    ]
)

from app.config.config import config
from app.database.db import db, bcrypt, init_automap
from app.routes.foobar_routes import foobar_bp
from app.routes.user_routes import user_bp


def create_app():

    app = Flask(__name__)

    env = os.getenv("FLASK_ENV", "development")
    app.config.from_object(config[env])

    db.init_app(app)
    bcrypt.init_app(app)

    app.register_blueprint(foobar_bp, url_prefix="/api")
    app.register_blueprint(user_bp, url_prefix="/api/users")

    with app.app_context():
        try:
            init_automap(app)

            print("APP STARTED")
            print("DB SCHEMA:", app.config.get("DB_SCHEMA"))
            print("DB URI:", app.config.get("SQLALCHEMY_DATABASE_URI"))

            logging.info("Database connected successfully")

        except Exception as e:
            logging.error(f"Database connection failed: {str(e)}", exc_info=True)
            logging.warning("Check PostgreSQL and .env configuration")

    return app