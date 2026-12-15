"""
User Profile Card Generator - Flask Backend
VirtualWorks Full Stack Development Internship - Task 02
"""

from __future__ import annotations

import ipaddress
import re
from typing import Any
from urllib.parse import urlparse

NAME_MAX_LENGTH = 50
BIO_MAX_LENGTH = 300
IMAGE_URL_MAX_LENGTH = 2048

_DOMAIN_LABEL_RE = re.compile(r"^[a-zA-Z0-9-]+$")
_WHITESPACE_OR_CTRL_RE = re.compile(r"[\s\x00-\x1f\x7f]")


def _is_valid_host(hostname: str | None) -> bool:
    if not hostname or _WHITESPACE_OR_CTRL_RE.search(hostname):
        return False

    if hostname == "localhost":
        return True

    # Accept valid IPv4 or IPv6 literal hostnames
    stripped = hostname.strip("[]")
    try:
        ipaddress.ip_address(stripped)
        return True
    except ValueError:
        pass

    labels = hostname.split(".")
    if len(labels) < 2:
        return False

    for label in labels:
        if not (1 <= len(label) <= 63):
            return False
        if not _DOMAIN_LABEL_RE.match(label):
            return False
        if label.startswith("-") or label.endswith("-"):
            return False

    return True


def is_safe_image_url(raw_url: Any) -> bool:
    if not isinstance(raw_url, str):
        return False

    cleaned = raw_url.strip()
    if not cleaned or len(cleaned) > IMAGE_URL_MAX_LENGTH:
        return False

    if _WHITESPACE_OR_CTRL_RE.search(cleaned):
        return False

    try:
        parsed = urlparse(cleaned)
    except ValueError:
        return False

    if parsed.scheme.lower() not in ("http", "https"):
        return False

    return _is_valid_host(parsed.hostname)


def validate_profile_payload(payload: Any) -> dict[str, Any]:
    """
    Validate incoming profile JSON payload according to FR-04.
    Returns a dictionary with `valid` (bool) and either `profile` or `error` details.
    """
    if not isinstance(payload, dict):
        return {
            "valid": False,
            "field": "request",
            "message": "Request body must be a JSON object with name, bio, and image_url.",
            "errors": {
                "request": "Request body must be a JSON object."
            },
        }

    errors: dict[str, str] = {}
    first_field: str | None = None
    first_message = ""

    def record_error(field: str, message: str) -> None:
        nonlocal first_field, first_message
        if field not in errors:
            errors[field] = message
        if first_field is None:
            first_field = field
            first_message = message

    # Validate name
    raw_name = payload.get("name")
    clean_name = ""
    if not isinstance(raw_name, str):
        record_error("name", "Name is required and must be a text string.")
    else:
        clean_name = raw_name.strip()
        if not clean_name:
            record_error("name", "Name is required and cannot be empty or spaces only.")
        elif len(clean_name) > NAME_MAX_LENGTH:
            record_error(
                "name",
                f"Name must not exceed {NAME_MAX_LENGTH} characters (currently {len(clean_name)}).",
            )

    # Validate bio
    raw_bio = payload.get("bio")
    clean_bio = ""
    if not isinstance(raw_bio, str):
        record_error("bio", "Bio is required and must be a text string.")
    else:
        clean_bio = raw_bio.strip()
        if not clean_bio:
            record_error("bio", "Bio is required and cannot be empty or spaces only.")
        elif len(clean_bio) > BIO_MAX_LENGTH:
            record_error(
                "bio",
                f"Bio must not exceed {BIO_MAX_LENGTH} characters (currently {len(clean_bio)}).",
            )

    # Validate image_url
    raw_image_url = payload.get("image_url")
    clean_image_url = ""
    if not isinstance(raw_image_url, str):
        record_error("image_url", "Profile image URL is required and must be a text string.")
    else:
        clean_image_url = raw_image_url.strip()
        if not clean_image_url:
            record_error("image_url", "Profile image URL is required.")
        elif len(clean_image_url) > IMAGE_URL_MAX_LENGTH:
            record_error(
                "image_url",
                f"Profile image URL must not exceed {IMAGE_URL_MAX_LENGTH} characters.",
            )
        elif not is_safe_image_url(clean_image_url):
            record_error(
                "image_url",
                "Profile image URL must be a valid HTTP or HTTPS URL (e.g., https://example.com/photo.jpg).",
            )

    if first_field is not None:
        return {
            "valid": False,
            "field": first_field,
            "message": first_message,
            "errors": errors,
        }

    return {
        "valid": True,
        "profile": {
            "name": clean_name,
            "bio": clean_bio,
            "image_url": clean_image_url,
        },
    }


def create_app():
    from flask import Flask, jsonify, render_template, request
    from werkzeug.exceptions import BadRequest

    flask_app = Flask(__name__)

    @flask_app.get("/")
    def index():
        return render_template("index.html")

    @flask_app.post("/profile")
    def create_profile():
        if not request.is_json:
            return (
                jsonify(
                    {
                        "success": False,
                        "field": "request",
                        "message": "Content-Type must be application/json.",
                        "errors": {"request": "Content-Type must be application/json."},
                    }
                ),
                400,
            )

        try:
            payload = request.get_json(silent=False)
        except BadRequest:
            return (
                jsonify(
                    {
                        "success": False,
                        "field": "request",
                        "message": "Invalid JSON payload in request body.",
                        "errors": {"request": "Invalid JSON payload in request body."},
                    }
                ),
                400,
            )

        validation = validate_profile_payload(payload)
        if not validation["valid"]:
            return (
                jsonify(
                    {
                        "success": False,
                        "field": validation["field"],
                        "message": validation["message"],
                        "errors": validation["errors"],
                    }
                ),
                400,
            )

        return (
            jsonify(
                {
                    "success": True,
                    "message": "Profile created successfully",
                    "profile": validation["profile"],
                }
            ),
            200,
        )

    @flask_app.errorhandler(500)
    def handle_server_error(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "field": "request",
                    "message": "An unexpected server error occurred.",
                    "errors": {"request": "An unexpected server error occurred."},
                }
            ),
            500,
        )

    return flask_app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5001, debug=True)
