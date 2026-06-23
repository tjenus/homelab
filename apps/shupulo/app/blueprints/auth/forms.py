from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, ValidationError
from flask_babel import lazy_gettext as _l
from ...models.user import User


class RegisterForm(FlaskForm):
    username = StringField(_l("Username"), validators=[DataRequired(), Length(3, 64)])
    email = StringField(_l("Email"), validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField(_l("Password"), validators=[DataRequired(), Length(8)])
    password2 = PasswordField(
        _l("Repeat password"), validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField(_l("Register"))

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError(_l("Username already taken."))

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError(_l("Email already registered."))


class LoginForm(FlaskForm):
    email = StringField(_l("Email"), validators=[DataRequired(), Email()])
    password = PasswordField(_l("Password"), validators=[DataRequired()])
    remember = BooleanField(_l("Remember me"))
    submit = SubmitField(_l("Log in"))


class EditProfileForm(FlaskForm):
    bio = TextAreaField(_l("Bio"), validators=[Optional(), Length(max=500)])
    location = StringField(_l("Location"), validators=[Optional(), Length(max=128)])
    preferred_lang = SelectField(
        _l("Language"),
        choices=[("en", "English"), ("ka", "Georgian")],
    )
    avatar = FileField(
        _l("Profile Picture"),
        validators=[FileAllowed(["png", "jpg", "jpeg", "gif", "webp"], _l("Images only."))],
    )
    submit = SubmitField(_l("Save Changes"))
