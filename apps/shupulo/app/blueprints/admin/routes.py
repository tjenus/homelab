from flask import render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from flask_babel import gettext as _
from . import bp
from .forms import CategoryForm, SetRoleForm, BanForm
from ...extensions import db
from ...models.user import User
from ...models.post import Post
from ...models.category import Category
from ...utils.decorators import moderator_required, admin_required


@bp.route("/")
@login_required
@moderator_required
def dashboard():
    user_count = User.query.count()
    post_count = Post.query.count()
    return render_template("admin/dashboard.html", user_count=user_count,
                           post_count=post_count, title=_("Admin Dashboard"))


@bp.route("/posts")
@login_required
@moderator_required
def posts():
    all_posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template("admin/posts.html", posts=all_posts, title=_("Manage Posts"))


@bp.route("/posts/<int:post_id>/delete", methods=["POST"])
@login_required
@moderator_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash(_("Post deleted."), "success")
    return redirect(url_for("admin.posts"))


@bp.route("/users")
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.username).all()
    role_form = SetRoleForm()
    ban_form = BanForm()
    return render_template("admin/users.html", users=all_users, role_form=role_form,
                           ban_form=ban_form, title=_("Manage Users"))


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@login_required
@admin_required
def set_role(user_id):
    user = User.query.get_or_404(user_id)
    form = SetRoleForm()
    if form.validate_on_submit():
        if user.id == current_user.id:
            flash(_("You cannot change your own role."), "warning")
        else:
            user.role = form.role.data
            db.session.commit()
            flash(_(f"Role updated for {user.username}."), "success")
    return redirect(url_for("admin.users"))


@bp.route("/users/<int:user_id>/ban", methods=["POST"])
@login_required
@admin_required
def toggle_ban(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash(_("You cannot ban yourself."), "warning")
    else:
        user.is_banned = not user.is_banned
        db.session.commit()
        status = _("banned") if user.is_banned else _("unbanned")
        flash(_(f"User {user.username} {status}."), "success")
    return redirect(url_for("admin.users"))


@bp.route("/categories")
@login_required
@admin_required
def categories():
    cats = Category.query.order_by(Category.name).all()
    form = CategoryForm()
    return render_template("admin/categories.html", categories=cats, form=form,
                           title=_("Manage Categories"))


@bp.route("/categories/new", methods=["POST"])
@login_required
@admin_required
def new_category():
    form = CategoryForm()
    if form.validate_on_submit():
        cat = Category(name=form.name.data, description=form.description.data)
        db.session.add(cat)
        db.session.commit()
        flash(_("Category created."), "success")
    return redirect(url_for("admin.categories"))


@bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    if cat.posts.count() > 0:
        flash(_("Cannot delete category with existing posts."), "danger")
        return redirect(url_for("admin.categories"))
    db.session.delete(cat)
    db.session.commit()
    flash(_("Category deleted."), "success")
    return redirect(url_for("admin.categories"))
