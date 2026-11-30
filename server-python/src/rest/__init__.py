# Equivalent to server/src/rest/index.ts.
# Blueprint is Flask's Express Router, the object this file exports and index.ts mounts at /api/rest.
# The first argument, "rest", is the router's name. __name__ is this file's module name.
# Flask uses that name to tell routers apart. register_blueprint is router.use('/v1', v1).

from flask import Blueprint

from src.rest.v1 import v1

rest = Blueprint("rest", __name__)
rest.register_blueprint(v1, url_prefix="/v1")
