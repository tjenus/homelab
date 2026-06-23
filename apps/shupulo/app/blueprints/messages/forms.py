from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError
from flask_babel import lazy_gettext as _l
from ...models.user import User


class MessageForm(FlaskForm):
    recipient = StringField(_l("To (username)"), validators=[DataRequired(), Length(max=64)])
    body = TextAreaField(_l("Message"), validators=[DataRequired(), Length(max=5000)])
    submit = SubmitField(_l("Send"))

    def validate_recipient(self, field):
        user = User.query.filter_by(username=field.data).first()
        if user is None:
            raise ValidationError(_l("User not found."))
        if user.is_banned:
            raise ValidationError(_l("That user cannot receive messages."))
