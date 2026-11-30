# Equivalent to server/src/db/queries/index.ts.
# `from module import get_all as get_employers` is `export { getByID as getEmployer }`:
# the function is defined under one name and imported under another.
# __all__ lists those public names. It is the surface another file gets from this folder.

from src.db.queries.employer import get_all as get_employers
from src.db.queries.employer import get_by_id as get_employer
from src.db.queries.myself import get_only as get_myself
from src.db.queries.project import get_all as get_projects
from src.db.queries.project import get_by_id as get_project
from src.db.queries.project_tag import get_all as get_project_tags
from src.db.queries.tag import get_all as get_tags
from src.db.queries.tag import get_by_id as get_tag

__all__ = [
    "get_employer",
    "get_employers",
    "get_myself",
    "get_project",
    "get_projects",
    "get_project_tags",
    "get_tag",
    "get_tags",
]
