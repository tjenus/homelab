from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from flask_babel import gettext as _
from . import bp
from .forms import MessageForm
from ...extensions import db, limiter
from ...models.message import Message
from ...models.user import User


@bp.route("/")
@login_required
def inbox():
    messages = (
        Message.query.filter_by(recipient_id=current_user.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    return render_template("messages/inbox.html", messages=messages, title=_("Inbox"))


@bp.route("/sent")
@login_required
def sent():
    messages = (
        Message.query.filter_by(sender_id=current_user.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    return render_template("messages/sent.html", messages=messages, title=_("Sent"))


@bp.route("/compose", methods=["GET", "POST"])
@login_required
@limiter.limit("20 per minute", key_func=lambda: str(current_user.id))
def compose():
    form = MessageForm()
    # Pre-fill recipient from query param (e.g. ?to=username)
    if request.method == "GET" and request.args.get("to"):
        form.recipient.data = request.args.get("to")
    if form.validate_on_submit():
        recipient = User.query.filter_by(username=form.recipient.data).first()
        msg = Message(
            body=form.body.data,
            sender_id=current_user.id,
            recipient_id=recipient.id,
        )
        db.session.add(msg)
        db.session.commit()
        flash(_("Message sent."), "success")
        return redirect(url_for("messages.sent"))
    return render_template("messages/compose.html", form=form, title=_("New Message"))


@bp.route("/<int:message_id>")
@login_required
def view_message(message_id):
    msg = Message.query.get_or_404(message_id)
    if msg.recipient_id != current_user.id and msg.sender_id != current_user.id:
        abort(403)
    if msg.recipient_id == current_user.id and not msg.is_read:
        msg.is_read = True
        db.session.commit()
    return render_template("messages/view.html", msg=msg, title=_("Message"))


@bp.route("/<int:message_id>/delete", methods=["POST"])
@login_required
def delete_message(message_id):
    msg = Message.query.get_or_404(message_id)
    if msg.recipient_id != current_user.id and msg.sender_id != current_user.id:
        abort(403)
    db.session.delete(msg)
    db.session.commit()
    flash(_("Message deleted."), "success")
    return redirect(url_for("messages.inbox"))
