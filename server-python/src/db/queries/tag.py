# Equivalent to server/src/db/queries/Tag.ts.

from sqlalchemy import func, literal_column, select

from src.db import session_scope
from src.db.models import Employer, Project, ProjectTag, Tag
from src.db.serialize import sequelize_boolean, sequelize_date


def get_all() -> list[dict]:
    # def starts the function. -> list[dict] means it returns an array of objects.
    # Tag.findAll({ attributes: ['id', 'name'], order: [fn('lower', col('name'))] }).
    # That order is ORDER BY lower(name), a case-insensitive name sort.
    # with opens a session for the indented block and closes it when the block ends.
    with session_scope() as session:
        tags = session.scalars(select(Tag).order_by(func.lower(Tag.name))).all()
        # [ {...} for tag in tags ] is tags.map(tag => ({ ... })).
        return [{"id": tag.id, "name": tag.name} for tag in tags]


def _project_json(project: Project, link: ProjectTag, employer_name: str | None) -> dict:
    # Same through-row shape as a belongsToMany include. This route does not copy
    # superseded onto the project the way Project.getByID copies it onto each tag.
    return {
        "id": project.id,
        "name": project.name,
        "employerID": project.employer_id,
        "Employer": None if employer_name is None else {"name": employer_name},
        "ProjectTag": {
            "id": link.id,
            "projectID": link.project_id,
            "superseded": sequelize_boolean(link.superseded),
            "tagID": link.tag_id,
            "createdAt": sequelize_date(link.created_at),
            "updatedAt": sequelize_date(link.updated_at),
        },
    }


def get_by_id(tag_id: str) -> dict | None:
    # Tag.findByPk with Projects, and each project includes Employer name.
    # The include says order: [['name', 'ASC']]. Sequelize does not apply
    # order nested inside include, so the Node API follows project_tags.rowid.
    # The tag page in each client sorts these projects by name itself.
    with session_scope() as session:
        tag = session.get(Tag, tag_id)
        if tag is None:
            return None
        rows = session.execute(
            select(Project, ProjectTag, Employer.name)
            .join(ProjectTag, ProjectTag.project_id == Project.id)
            .outerjoin(Employer, Employer.id == Project.employer_id)
            .where(ProjectTag.tag_id == tag_id)
            .order_by(literal_column("project_tags.rowid"))
        ).all()
        projects = [
            _project_json(project, link, employer_name)
            for project, link, employer_name in rows
        ]
        return {
            "id": tag.id,
            "name": tag.name,
            "Projects": projects,
        }
