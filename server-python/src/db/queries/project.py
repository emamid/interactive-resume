# Equivalent to server/src/db/queries/Project.ts.

from sqlalchemy import literal_column, select
from sqlalchemy.orm import selectinload

from src.db import session_scope
from src.db.models import Employer, Image, Project, ProjectTag, Tag
from src.db.render_page_content import render_page_content
from src.db.serialize import sequelize_boolean, sequelize_date


def _employer_name(employer: Employer | None) -> dict | None:
    # def starts the helper. Employer | None means an Employer or null. -> dict | None is the return.
    # include: [{ association: 'Employer', attributes: ['name'] }]
    # A missing employer is null in the JSON, which is a left join (required: false, the belongsTo default).
    if employer is None:
        return None
    return {"name": employer.name}


def get_all() -> list[dict]:
    # Project.findAll. pageContent and markdownContent are left out of the list on purpose.
    # with opens a session for the indented block and closes it when the block ends.
    with session_scope() as session:
        projects = session.scalars(
            select(Project)
            .options(selectinload(Project.employer))
            .order_by(Project.start_date.desc())
        ).all()
        # [ { ... } for project in projects ] is projects.map(project => ({ ... })).
        return [
            {
                "id": project.id,
                "name": project.name,
                "startDate": sequelize_date(project.start_date),
                "endDate": sequelize_date(project.end_date),
                "employerID": project.employer_id,
                "isPersonal": sequelize_boolean(project.is_personal),
                "Employer": _employer_name(project.employer),
            }
            for project in projects
        ]


def _tag_json(tag: Tag, link: ProjectTag) -> dict:
    parsed = sequelize_boolean(link.superseded)
    # The through row is nested as ProjectTag. Sequelize includes every through column.
    # The following assignment is `tag.superseded = !!tag.ProjectTag?.superseded`.
    # !! turns null into false. The nested ProjectTag.superseded value is left as null.
    return {
        "id": tag.id,
        "name": tag.name,
        "ProjectTag": {
            "id": link.id,
            "projectID": link.project_id,
            "superseded": parsed,
            "tagID": link.tag_id,
            "createdAt": sequelize_date(link.created_at),
            "updatedAt": sequelize_date(link.updated_at),
        },
        "superseded": bool(parsed),
    }


def _image_json(image: Image) -> dict:
    return {
        "filename": image.filename,
        "caption": image.caption,
        "description": image.description,
        "sortOrder": image.sort_order,
    }


def get_by_id(project_id: str) -> dict | None:
    # Project.findByPk with Employer, Tags, and Images.
    with session_scope() as session:
        project = session.scalars(
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.employer))
        ).first()
        if project is None:
            return None

        # The Tags include says order by name. Sequelize does not apply it.
        # The Node API follows project_tags.rowid, the order the links were inserted.
        tag_rows = session.execute(
            select(Tag, ProjectTag)
            .join(ProjectTag, ProjectTag.tag_id == Tag.id)
            .where(ProjectTag.project_id == project_id)
            .order_by(literal_column("project_tags.rowid"))
        ).all()
        # The Images include says order by sortOrder. The Node API returns them
        # ordered by filename, which is the primary key of the Image model.
        images = session.scalars(
            select(Image)
            .where(Image.project_id == project_id)
            .order_by(Image.filename.asc())
        ).all()

        payload = {
            "id": project.id,
            "name": project.name,
            "pageContent": project.page_content,
            "markdownContent": project.markdown_content,
            "startDate": sequelize_date(project.start_date),
            "endDate": sequelize_date(project.end_date),
            "employerID": project.employer_id,
            "isPersonal": sequelize_boolean(project.is_personal),
            "Employer": _employer_name(project.employer),
            "Tags": [_tag_json(tag, link) for tag, link in tag_rows],
            "Images": [_image_json(image) for image in images],
        }
        return render_page_content(payload)
