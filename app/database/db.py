from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from sqlalchemy.ext.automap import automap_base
from sqlalchemy import text
from datetime import date, datetime

db = SQLAlchemy()
bcrypt = Bcrypt()

Base = automap_base()

def create_tables(app):
    schema = app.config["DB_SCHEMA"]

    with app.app_context():
        db.session.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))

        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS "{schema}"."user" (
                user_id SERIAL PRIMARY KEY,
                first_name VARCHAR(80),
                last_name VARCHAR(80),
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                phone_number VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        '''))

        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS "{schema}"."otp_verification" (
                id SERIAL PRIMARY KEY,
                email VARCHAR(120) NOT NULL,
                otp VARCHAR(10) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        '''))

        db.session.commit()

def init_automap(app):
    with app.app_context():
        create_tables(app)

        Base.prepare(
            autoload_with=db.engine,
            schema=app.config["DB_SCHEMA"]
        )

def get_model(table_name):
    return Base.classes[table_name]

def model_to_dict(obj, exclude=None):
    exclude = exclude or []
    data = {}

    for column in obj.__table__.columns:
        if column.name in exclude:
            continue

        value = getattr(obj, column.name)

        if isinstance(value, (date, datetime)):
            value = value.isoformat()

        data[column.name] = value

    return data


