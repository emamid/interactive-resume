# Equivalent to server/src/db/queries/Employer.ts.

from sqlalchemy import literal_column, select

from src.db import session_scope
from src.db.models import Employer, EmployerReference, Myself, Project, Reference
from src.db.render_page_content import render_page_content
from src.db.serialize import sequelize_boolean, sequelize_date


def _project_json(project: Project) -> dict:
    # def starts a helper. The leading _ means "used in this file". -> dict is the return type.
    # attributes: { exclude: ['createdAt', 'updatedAt'] } on the included Projects.
    return {
        "id": project.id,
        "name": project.name,
        "pageContent": project.page_content,
        "markdownContent": project.markdown_content,
        "startDate": sequelize_date(project.start_date),
        "endDate": sequelize_date(project.end_date),
        "employerID": project.employer_id,
        "isPersonal": sequelize_boolean(project.is_personal),
    }


def _reference_json(reference: Reference, link: EmployerReference) -> dict:
    # Reference attributes are id, name, url. The through row is included automatically
    # by Sequelize belongsToMany, under the key EmployerReference.
    return {
        "id": reference.id,
        "name": reference.name,
        "url": reference.url,
        "EmployerReference": {
            "id": link.id,
            "referenceID": link.reference_id,
            "employerID": link.employer_id,
            "createdAt": sequelize_date(link.created_at),
            "updatedAt": sequelize_date(link.updated_at),
        },
    }


def get_all() -> list[dict]:
    # -> list[dict] means the function returns an array of objects.
    # Employer.findAll, excluding the personal employer id stored on the single Myself row.
    # Op.ne is "not equal". order: [['startDate', 'DESC']] is ORDER BY startDate DESC.
    # with opens a session for the indented block and closes it when the block ends.
    with session_scope() as session:
        myself = session.scalars(select(Myself)).first()
        personal_id = myself.personal_employer_id
        employers = session.scalars(
            select(Employer)
            .where(Employer.id != personal_id)
            .order_by(Employer.start_date.desc())
        ).all()
        # [ { ... } for employer in employers ] is employers.map(employer => ({ ... })).
        return [
            {
                "id": employer.id,
                "name": employer.name,
                "position": employer.position,
                "url": employer.url,
                "startDate": sequelize_date(employer.start_date),
                "endDate": sequelize_date(employer.end_date),
                "latitude": employer.latitude,
                "longitude": employer.longitude,
            }
            for employer in employers
        ]


def get_by_id(employer_id: str) -> dict | None:
    # Employer.findByPk(id, { include: Projects, References }).
    # findByPk is "find by primary key". None here is the JavaScript undefined the route turns into a 404.
    with session_scope() as session:
        employer = session.get(Employer, employer_id)
        if employer is None:
            return None

        # The include says order: [['name', 'ASC']]. Sequelize does not apply
        # order nested inside include, so the Node API follows projects.rowid.
        projects = session.scalars(
            select(Project)
            .where(Project.employer_id == employer_id)
            .order_by(literal_column("projects.rowid"))
        ).all()
        # The References include says order by name. The Node API returns them
        # ordered by the EmployerReference primary key instead.
        reference_rows = session.execute(
            select(Reference, EmployerReference)
            .join(EmployerReference, EmployerReference.reference_id == Reference.id)
            .where(EmployerReference.employer_id == employer_id)
            .order_by(EmployerReference.id.asc())
        ).all()

        payload = {
            "id": employer.id,
            "name": employer.name,
            "position": employer.position,
            "pageContent": employer.page_content,
            "markdownContent": employer.markdown_content,
            "url": employer.url,
            "startDate": sequelize_date(employer.start_date),
            "endDate": sequelize_date(employer.end_date),
            "latitude": employer.latitude,
            "longitude": employer.longitude,
            "Projects": [_project_json(project) for project in projects],
            "References": [
                _reference_json(reference, link) for reference, link in reference_rows
            ],
        }
        # return json && renderPageContent(json). The && skips rendering when there is no row.
        return render_page_content(payload)
