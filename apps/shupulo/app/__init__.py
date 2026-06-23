import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask, jsonify, session, redirect, request
from flask_login import current_user

from .config import config
from .extensions import db, migrate, login_manager, babel, csrf, limiter


def get_locale():
    if current_user and current_user.is_authenticated and current_user.preferred_lang:
        return current_user.preferred_lang
    return session.get("lang", "en")


def create_app(config_name="default"):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config[config_name])

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    babel.init_app(app, locale_selector=get_locale)
    csrf.init_app(app)
    limiter.init_app(app)

    # Register blueprints
    from .blueprints.auth import bp as auth_bp
    from .blueprints.board import bp as board_bp
    from .blueprints.messages import bp as messages_bp
    from .blueprints.admin import bp as admin_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(board_bp)
    app.register_blueprint(messages_bp, url_prefix="/messages")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Language switcher
    @app.route("/set-lang/<lang>")
    def set_lang(lang):
        if lang in app.config["LANGUAGES"]:
            session["lang"] = lang
            if current_user.is_authenticated:
                current_user.preferred_lang = lang
                db.session.commit()
        return redirect(request.referrer or "/")

    # Health check endpoint (used by load balancers, uptime monitors, and Docker HEALTHCHECK)
    @app.route("/health")
    def health():
        return jsonify(status="ok")

    # Expose get_locale and current lang to all templates
    @app.context_processor
    def inject_locale():
        return {"get_locale": get_locale}

    # Unread message count available in all templates
    @app.context_processor
    def inject_unread_count():
        if current_user.is_authenticated:
            from .models.message import Message
            count = Message.query.filter_by(
                recipient_id=current_user.id, is_read=False
            ).count()
            return {"unread_count": count}
        return {"unread_count": 0}

    # nl2br filter for templates
    import markupsafe

    @app.template_filter("nl2br")
    def nl2br_filter(s):
        escaped = markupsafe.escape(s)
        return markupsafe.Markup(str(escaped).replace("\n", "<br>\n"))

    # Security headers
    @app.after_request
    def add_security_headers(response):
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if not app.debug:
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        return response

    # Production logging
    log_file = app.config.get("LOG_FILE")
    if log_file and not app.debug:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=5)
        handler.setLevel(app.config.get("LOG_LEVEL", logging.WARNING))
        app.logger.addHandler(handler)

    # Custom error pages
    from flask import render_template as _rt

    @app.errorhandler(404)
    def not_found(e):
        return _rt("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return _rt("errors/403.html"), 403

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return _rt("errors/500.html"), 500

    return app
