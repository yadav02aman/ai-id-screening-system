import os
import sys
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text

db = SQLAlchemy()

def init_db(app):
    """
    Initializes SQLAlchemy with the Flask application.
    Defaults to MySQL (mysql+pymysql://root:root@localhost/id_screening_db?charset=utf8mb4).
    Tests connection before registering with Flask; if MySQL server is unreachable,
    cleanly configures local SQLite so the system remains immediately operational
    and reports clear diagnostic guidance.
    """
    default_mysql_uri = "mysql+pymysql://root:root@localhost/id_screening_db?charset=utf8mb4"
    desired_uri = os.environ.get("DATABASE_URL", default_mysql_uri).strip()
    active_uri = desired_uri

    # Test the desired URI connection
    try:
        test_engine = create_engine(desired_uri, connect_args={"connect_timeout": 3} if "mysql" in desired_uri else {})
        with test_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print(f"[DB HEALTH CHECK] [OK] Successfully connected to target database: {desired_uri.split('@')[-1]}")
    except Exception as e:
        print(f"[DB HEALTH CHECK] [WARNING] Target database ({desired_uri.split('@')[-1]}) is unreachable.")
        print(f"                  Reason: {e}")
        if "mysql" in desired_uri.lower():
            # Clean dedicated SQLite file for universal document screening
            active_uri = "sqlite:///universal_screening_v2.db"
            print(f"[DB HEALTH CHECK] [INFO] Activating fallback database for seamless local execution: {active_uri}")

    app.config["SQLALCHEMY_DATABASE_URI"] = active_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Single registration on Flask app
    db.init_app(app)

    # Automatically create tables
    with app.app_context():
        try:
            db.create_all()
            print("[DB HEALTH CHECK] [OK] Tables verified and created via db.create_all().")
        except Exception as e:
            print(f"[DB HEALTH CHECK] [ERROR] Table creation failure: {e}")
