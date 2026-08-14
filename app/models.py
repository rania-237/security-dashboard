from datetime import datetime, timezone

import bcrypt
from flask_login import UserMixin

from app import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationship with login logs
    login_logs = db.relationship(
        "LoginLog",
        back_populates="user",
        lazy=True
    )

    def set_password(self, password):
        """Hash and store the user's password."""
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password):
        """Check whether the provided password is correct."""
        return bcrypt.checkpw(
            password.encode("utf-8"),
            self.password_hash.encode("utf-8")
        )

    def __repr__(self):
        return f"<User {self.username}>"


class LoginLog(db.Model):
    __tablename__ = "login_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    username_attempted = db.Column(
        db.String(80),
        nullable=False
    )

    success = db.Column(
        db.Boolean,
        nullable=False
    )

    ip_address = db.Column(
        db.String(45),
        nullable=True
    )

    user_agent = db.Column(
        db.Text,
        nullable=True
    )

    timestamp = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationship with user
    user = db.relationship(
        "User",
        back_populates="login_logs"
    )

    def __repr__(self):
        return (
            f"<LoginLog "
            f"{self.username_attempted} "
            f"{'SUCCESS' if self.success else 'FAILED'}>"
        )