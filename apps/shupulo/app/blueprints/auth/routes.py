from pathlib import Path
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_babel import gettext as _
from sqlalchemy.orm import joinedload
from . import bp
from .forms import RegisterForm, LoginForm, EditProfileForm
from ...extensions import db, limiter
from ...models.user import User
from ...models.post import Post
from ...utils.uploads import save_avatar
from ...utils.geocoding import geocode


@bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per minute")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("board.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(_("Account created! You can now log in."), "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form, title=_("Register"))


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("board.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user is None or not user.check_password(form.password.data):
            flash(_("Invalid email or password."), "danger")
            return redirect(url_for("auth.login"))
        if user.is_banned:
            flash(_("Your account has been banned."), "danger")
            return redirect(url_for("auth.login"))
        login_user(user, remember=form.remember.data)
        next_page = request.args.get("next")
        return redirect(next_page or url_for("board.index"))
    return render_template("auth/login.html", form=form, title=_("Log in"))


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("board.index"))


@bp.route("/profile/<username>")
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get("page", 1, type=int)
    posts = (
        Post.query
        .options(joinedload(Post.author), joinedload(Post.category))
        .filter_by(user_id=user.id)
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=20)
    )
    return render_template("auth/profile.html", profile_user=user, posts=posts,
                           title=user.username)


@bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    form = EditProfileForm()
    if form.validate_on_submit():
        current_user.bio = form.bio.data or None
        current_user.preferred_lang = form.preferred_lang.data

        new_location = form.location.data.strip() if form.location.data else ""
        location_changed = new_location != (current_user.location or "")
        current_user.location = new_location or None

        if location_changed:
            if new_location:
                coords = geocode(new_location)
                if coords:
                    current_user.latitude, current_user.longitude = coords
                else:
                    current_user.latitude = None
                    current_user.longitude = None
                    flash(_("Location saved but could not be geocoded — proximity search won't work for this address."), "warning")
            else:
                current_user.latitude = None
                current_user.longitude = None

        if form.avatar.data and form.avatar.data.filename:
            old_avatar = current_user.avatar
            current_user.avatar = save_avatar(form.avatar.data)
            if old_avatar:
                old_path = Path(current_app.config["UPLOAD_FOLDER"]) / old_avatar
                if old_path.exists():
                    old_path.unlink()

        db.session.commit()
        flash(_("Profile updated."), "success")
        return redirect(url_for("auth.settings"))

    if request.method == "GET":
        form.bio.data = current_user.bio
        form.location.data = current_user.location or ""
        form.preferred_lang.data = current_user.preferred_lang or "en"

    return render_template("auth/settings.html", form=form, title=_("Edit Profile"))
