# Equivalent to server/src/rest/v1/projects.ts.
#
# Blueprint is Flask's Express Router. def starts a function (JavaScript `function`).
# @projects.get("/<project_id>") is a decorator on the def under it: router.get('/:id', read_project).
# The name in <project_id> is the function argument. project_id: str is a type note.

from flask import Blueprint, abort, jsonify

from src.db.queries import get_project, get_projects

projects = Blueprint("projects", __name__)


@projects.get("/")
def list_projects():
    return jsonify(get_projects())


@projects.get("/<project_id>")
def read_project(project_id: str):
    project = get_project(project_id)
    if project:
        return jsonify(project)
    # next() when findByPk returns nothing, so the 404 middleware can answer.
    # abort(404) is that next(): Flask raises NotFound instead of falling through.
    abort(404)
