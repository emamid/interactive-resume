# Equivalent to server/src/rest/v1/myself.ts.
#
# Blueprint is Flask's Express Router. def starts a function (JavaScript `function`).
# @myself.get("/") is a decorator on the def under it: router.get('/', read_myself).

from flask import Blueprint, jsonify

from src.db.queries import get_myself

myself = Blueprint("myself", __name__)


@myself.get("/")
def read_myself():
    return jsonify(get_myself())
