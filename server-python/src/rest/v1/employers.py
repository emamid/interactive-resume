# Equivalent to server/src/rest/v1/employers.ts.
#
# Blueprint is Flask's Express Router: a group of routes you mount at a prefix.
# def starts a function, the way `function listEmployers()` does in JavaScript.
# The indented lines under def are the function body. Python uses that indent
# instead of braces.
# A line that starts with @ is a decorator. It applies to the def right under it.
# @employers.get("/") is router.get('/', list_employers).

from flask import Blueprint, abort, jsonify

from src.db.queries import get_employer, get_employers

employers = Blueprint("employers", __name__)


@employers.get("/")
def list_employers():
    # router.get('/', getEmployers) then response.json(employers).
    # jsonify is response.json: it sets Content-Type: application/json and writes the body.
    return jsonify(get_employers())


@employers.get("/<employer_id>")
def read_employer(employer_id: str):
    # router.get('/:id', getEmployer). <employer_id> is :id, and it becomes the argument.
    # employer_id: str is a type note, like (employerId: string). Python does not check it when the server runs.
    employer = get_employer(employer_id)
    if employer:
        return jsonify(employer)
    # next() with no error falls through to the app's 404 handler.
    # A Flask view cannot return None the way Express calls next(). abort(404) raises
    # NotFound, and the handler in main.py writes the same { url, originalURL } body.
    abort(404)
