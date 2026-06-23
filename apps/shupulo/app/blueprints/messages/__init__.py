from flask import Blueprint

bp = Blueprint("messages", __name__)

from . import routes  # noqa: F401, E402
