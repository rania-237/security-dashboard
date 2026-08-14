import os

from flask_wtf.csrf import CSRFProtect, CSRFError
from flask import Flask, render_template
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


load_dotenv()


db = SQLAlchemy()

login_manager = LoginManager()

csrf = CSRFProtect()

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[]
)


def create_app():

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager.init_app(app)

    csrf.init_app(app)

    limiter.init_app(app)

    @app.errorhandler(429)
    def ratelimit_handler(e):
        return render_template(
            "rate_limit.html"
        ), 429

    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        return render_template(
            "csrf_error.html",
            reason=e.description
        ), 400

    # Login page
    login_manager.login_view = "main.login"

    # Import models so SQLAlchemy knows about them
    from app.models import User, LoginLog

    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()

    # Register routes
    from app.routes import main

    app.register_blueprint(main)

    return app


@login_manager.user_loader
def load_user(user_id):

    from app.models import User

    return db.session.get(
        User,
        int(user_id)
    )