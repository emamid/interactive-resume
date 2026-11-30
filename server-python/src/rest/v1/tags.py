# Equivalent to server/src/rest/v1/tags.ts.
#
# Blueprint is Flask's Express Router. def starts a function (JavaScript `function`).
# @tags.get(...) is a decorator on the def under it, the same as router.get(path, handler).
# <tag_id> is the :id path parameter, passed in as the argument. tag_id: str is a type note.

from flask import Blueprint, abort, jsonify

from src.db.queries import get_tag, get_tags

tags = Blueprint("tags", __name__)


@tags.get("/")
def list_tags():
    return jsonify(get_tags())


@tags.get("/<tag_id>")
def read_tag(tag_id: str):
    tag = get_tag(tag_id)
    if tag:
        return jsonify(tag)
    # Same next() as the other :id routes. See employers.py.
    abort(404)
