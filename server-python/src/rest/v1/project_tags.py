# Equivalent to server/src/rest/v1/projectTags.ts.
# The URL is /project-tags because the router is mounted with that path, not the file name.
#
# Blueprint is Flask's Express Router. def starts a function (JavaScript `function`).
# @project_tags.get("/") is a decorator on the def under it: router.get('/', list_project_tags).

from flask import Blueprint, jsonify

from src.db.queries import get_project_tags

project_tags = Blueprint("project_tags", __name__)


@project_tags.get("/")
def list_project_tags():
    return jsonify(get_project_tags())
