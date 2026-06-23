import uuid
from pathlib import Path
from flask import current_app
from werkzeug.utils import secure_filename
from PIL import Image

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
MAX_DIMENSION = 1920
AVATAR_DIMENSION = 256


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file_storage) -> str | None:
    """Save an uploaded image, resize if oversized, return stored filename or None."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    dest = Path(current_app.config["UPLOAD_FOLDER"]) / filename

    img = Image.open(file_storage.stream)
    img = img.convert("RGB") if ext not in ("png", "gif", "webp") else img

    if max(img.size) > MAX_DIMENSION:
        img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

    # Strip EXIF by re-saving without metadata
    img.save(dest, optimize=True)
    return filename


def save_avatar(file_storage) -> str | None:
    """Save a profile picture, crop to max 256×256, return stored filename or None."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"avatar_{uuid.uuid4().hex}.{ext}"
    dest = Path(current_app.config["UPLOAD_FOLDER"]) / filename

    img = Image.open(file_storage.stream)
    if ext not in ("png", "gif", "webp"):
        img = img.convert("RGB")

    img.thumbnail((AVATAR_DIMENSION, AVATAR_DIMENSION), Image.LANCZOS)
    img.save(dest, optimize=True)
    return filename
