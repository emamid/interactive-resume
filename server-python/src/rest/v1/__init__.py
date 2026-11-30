# Equivalent to server/src/rest/v1/index.ts.
# Each register_blueprint call is router.use(prefix, router). employers, myself, and the
# other names are the Blueprint routers created in the files next to this one.

from flask import Blueprint

from src.rest.v1.employers import employers
from src.rest.v1.myself import myself
from src.rest.v1.project_tags import project_tags
from src.rest.v1.projects import projects
from src.rest.v1.tags import tags

v1 = Blueprint("v1", __name__)
v1.register_blueprint(employers, url_prefix="/employers")
v1.register_blueprint(myself, url_prefix="/myself")
v1.register_blueprint(projects, url_prefix="/projects")
v1.register_blueprint(project_tags, url_prefix="/project-tags")
v1.register_blueprint(tags, url_prefix="/tags")
