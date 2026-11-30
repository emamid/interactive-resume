# Equivalent to server/src/db/queries/ProjectTag.ts.

from sqlalchemy import func, select

from src.db import session_scope
from src.db.models import ProjectTag, Tag


def get_all() -> list[dict]:
    # def starts the function. -> list[dict] means it returns an array of objects.
    # ProjectTag.findAll({ group: ['tagID'], attributes: [id, projectID, tagID, COUNT as projectCount], include: Tag }).
    # GROUP BY tagID makes one row per tag. SQLite still returns id and projectID from one of the rows
    # in that group. Sequelize's COUNT('tagID') counts a constant, which is the same as COUNT(*).
    # with opens a session for the indented block and closes it when the block ends.
    with session_scope() as session:
        rows = session.execute(
            select(
                ProjectTag.id.label("id"),
                ProjectTag.project_id.label("projectID"),
                ProjectTag.tag_id.label("tagID"),
                func.count().label("projectCount"),
                Tag.name.label("name"),
                Tag.category.label("category"),
                Tag.layer.label("layer"),
            )
            .join(Tag, Tag.id == ProjectTag.tag_id)
            .group_by(ProjectTag.tag_id)
        ).all()
        # [ { ... } for row in rows ] is rows.map(row => ({ ... })).
        return [
            {
                "id": row.id,
                "projectID": row.projectID,
                "tagID": row.tagID,
                "projectCount": row.projectCount,
                "Tag": {
                    "name": row.name,
                    "category": row.category,
                    "layer": row.layer,
                },
            }
            for row in rows
        ]
