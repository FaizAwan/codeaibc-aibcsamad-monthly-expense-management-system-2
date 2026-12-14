"""Request-scoped user resolution.

Authentication was removed: the app now runs as a single built-in account,
so every existing route keeps working without login/session checks.
"""
from functools import wraps
import secrets
from flask import current_app, g
from .models import User, Category
from .extensions import db

DEFAULT_EMAIL = "demo@spendwise.local"


def get_default_user():
    """Return the single built-in account, creating it (and its categories) once."""
    user = User.query.filter_by(email=DEFAULT_EMAIL).first()
    if not user:
        user = User(name="Demo User", email=DEFAULT_EMAIL, role="admin")
        # No login exists any more; the password is random and never used.
        user.set_password(secrets.token_urlsafe(24))
        db.session.add(user)
        db.session.flush()
        for name, color in current_app.config["DEFAULT_CATEGORIES"]:
            db.session.add(Category(user_id=user.id, name=name, color=color))
        db.session.commit()
    return user


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.user = get_default_user()
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        # The built-in account is an admin, so admin pages remain reachable.
        if g.user.role != "admin":
            return jsonify_error()
        return view(*args, **kwargs)
    return wrapper


def jsonify_error():
    from flask import jsonify
    return jsonify(error="Administrator access required"), 403