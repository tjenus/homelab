from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from flask_babel import lazy_gettext as _l


class CategoryForm(FlaskForm):
    name = StringField(_l("Name"), validators=[DataRequired(), Length(max=64)])
    description = TextAreaField(_l("Description"), validators=[Length(max=256)])
    submit = SubmitField(_l("Save"))


class SetRoleForm(FlaskForm):
    role = SelectField(
        _l("Role"),
        choices=[("user", "User"), ("moderator", "Moderator"), ("admin", "Admin")],
    )
    submit = SubmitField(_l("Set Role"))


class BanForm(FlaskForm):
    submit = SubmitField(_l("Toggle Ban"))
