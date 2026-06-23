from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(
        db.Enum("user", "moderator", "admin", name="user_role"),
        nullable=False,
        default="user",
    )
    is_banned = db.Column(db.Boolean, default=False, nullable=False)
    preferred_lang = db.Column(db.String(2), nullable=True)
    avatar = db.Column(db.String(256), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(128), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    posts = db.relationship("Post", back_populates="author", lazy="dynamic",
                            foreign_keys="Post.user_id")
    comments = db.relationship("Comment", back_populates="author", lazy="dynamic",
                               foreign_keys="Comment.user_id")
    sent_messages = db.relationship("Message", back_populates="sender", lazy="dynamic",
                                    foreign_keys="Message.sender_id")
    received_messages = db.relationship("Message", back_populates="recipient",
                                        lazy="dynamic",
                                        foreign_keys="Message.recipient_id")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_moderator(self) -> bool:
        return self.role in ("moderator", "admin")


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
