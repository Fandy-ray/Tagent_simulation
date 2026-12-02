"""Public read and admin-only update for the active frontend edition."""

from flask import Blueprint, current_app, jsonify

from app.api.security import require_admin_token
from app.api.validators import json_body
from app.errors.api_errors import AgentAPIError
from app.repository.platform_edition import EDITIONS


public_blueprint = Blueprint("platform", __name__, url_prefix="/platform")
admin_blueprint = Blueprint("platform_admin", __name__, url_prefix="/admin/platform-edition")


@public_blueprint.get("/edition")
def get_edition():
    return jsonify({"edition": current_app.extensions["platform_edition_repository"].get()})


@admin_blueprint.put("")
def set_edition():
    require_admin_token()
    edition = json_body().get("edition")
    if edition not in EDITIONS:
        raise AgentAPIError(
            "edition must be 'simulation' or 'aerospace'.", 400, "validation_error"
        )
    saved = current_app.extensions["platform_edition_repository"].set(edition)
    return jsonify({"edition": saved})
