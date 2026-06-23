from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from flask_babel import gettext as _
from sqlalchemy.orm import joinedload
from . import bp
from .forms import PostForm, CommentForm
from ...extensions import db
from ...models.category import Category
from ...models.post import Post
from ...models.comment import Comment
from ...utils.uploads import save_image
from ...utils.geocoding import haversine_km


def _category_choices():
    return [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]


@bp.route("/")
def index():
    categories = Category.query.order_by(Category.name).all()
    page = request.args.get("page", 1, type=int)
    recent_posts = (
        Post.query
        .options(joinedload(Post.author), joinedload(Post.category))
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=20)
    )
    return render_template("board/index.html", categories=categories,
                           recent_posts=recent_posts, title=_("Home"))


@bp.route("/category/<int:category_id>")
def category(category_id):
    cat = Category.query.get_or_404(category_id)
    page = request.args.get("page", 1, type=int)
    posts = (
        Post.query
        .options(joinedload(Post.author), joinedload(Post.category))
        .filter_by(category_id=category_id)
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=20)
    )
    return render_template("board/category.html", category=cat, posts=posts,
                           title=cat.name)


@bp.route("/post/new", methods=["GET", "POST"])
@login_required
def new_post():
    form = PostForm()
    form.category_id.choices = _category_choices()
    if form.validate_on_submit():
        image_path = save_image(form.image.data)
        post = Post(
            title=form.title.data,
            body=form.body.data,
            category_id=form.category_id.data,
            user_id=current_user.id,
            image_path=image_path,
            price=form.price.data,
        )
        db.session.add(post)
        db.session.commit()
        flash(_("Post created."), "success")
        return redirect(url_for("board.post_detail", post_id=post.id))
    return render_template("board/post_form.html", form=form, title=_("New Post"))


@bp.route("/post/<int:post_id>", methods=["GET", "POST"])
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash(_("Please log in to comment."), "warning")
            return redirect(url_for("auth.login"))
        comment = Comment(
            body=form.body.data, user_id=current_user.id, post_id=post.id
        )
        db.session.add(comment)
        db.session.commit()
        flash(_("Comment added."), "success")
        return redirect(url_for("board.post_detail", post_id=post.id))
    comments = post.comments.order_by(Comment.created_at.asc()).all()
    return render_template("board/post_detail.html", post=post, comments=comments,
                           form=form, title=post.title)


@bp.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id and not current_user.is_moderator:
        abort(403)
    form = PostForm(obj=post)
    form.category_id.choices = _category_choices()
    if form.validate_on_submit():
        post.title = form.title.data
        post.body = form.body.data
        post.category_id = form.category_id.data
        post.price = form.price.data
        new_image = save_image(form.image.data)
        if new_image:
            post.image_path = new_image
        db.session.commit()
        flash(_("Post updated."), "success")
        return redirect(url_for("board.post_detail", post_id=post.id))
    return render_template("board/post_form.html", form=form, post=post,
                           title=_("Edit Post"))


@bp.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id and not current_user.is_moderator:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash(_("Post deleted."), "success")
    return redirect(url_for("board.index"))


@bp.route("/comment/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    post_id = comment.post_id
    if comment.user_id != current_user.id and not current_user.is_moderator:
        abort(403)
    db.session.delete(comment)
    db.session.commit()
    flash(_("Comment deleted."), "success")
    return redirect(url_for("board.post_detail", post_id=post_id))


@bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", 0, type=int)
    radius = request.args.get("radius", 0, type=int)

    query = Post.query.options(joinedload(Post.author), joinedload(Post.category))
    if q:
        query = query.filter(
            (Post.title.ilike(f"%{q}%")) | (Post.body.ilike(f"%{q}%"))
        )
    if category_id:
        query = query.filter(Post.category_id == category_id)

    posts = query.order_by(Post.created_at.desc()).all()

    proximity_active = False
    no_location = False
    if radius > 0:
        if current_user.is_authenticated and current_user.latitude is not None:
            posts = [
                p for p in posts
                if p.author.latitude is not None and
                   haversine_km(
                       current_user.latitude, current_user.longitude,
                       p.author.latitude, p.author.longitude
                   ) <= radius
            ]
            proximity_active = True
        else:
            no_location = True

    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "board/search.html",
        posts=posts,
        q=q,
        categories=categories,
        radius=radius,
        selected_category_id=category_id,
        proximity_active=proximity_active,
        no_location=no_location,
        title=_("Search"),
    )
