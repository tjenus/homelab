from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SubmitField, DecimalField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from flask_babel import lazy_gettext as _l


class PostForm(FlaskForm):
    title = StringField(_l("Title"), validators=[DataRequired(), Length(max=140)])
    body = TextAreaField(_l("Content"), validators=[DataRequired()])
    category_id = SelectField(_l("Category"), coerce=int, validators=[DataRequired()])
    price = DecimalField(
        _l("Price (leave blank if free / barter)"),
        places=2,
        validators=[Optional(), NumberRange(min=0, message=_l("Price must be 0 or more."))],
    )
    image = FileField(
        _l("Image (optional)"),
        validators=[FileAllowed(["png", "jpg", "jpeg", "gif", "webp"], _l("Images only."))]
    )
    submit = SubmitField(_l("Post"))


class CommentForm(FlaskForm):
    body = TextAreaField(_l("Comment"), validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField(_l("Submit"))
