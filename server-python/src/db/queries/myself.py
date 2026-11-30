# Equivalent to server/src/db/queries/Myself.ts.

from sqlalchemy import literal_column, select

from src.db import session_scope
from src.db.models import Myself, Project
from src.db.render_page_content import render_page_content
from src.db.serialize import sequelize_date


def get_only() -> dict | None:
    # def starts the function. -> dict | None means it returns an object or null.
    # Myself.findOne. There is a single row, so there is no id in the URL.
    # The included Projects only ask for id, name, startDate, and endDate.
    # That include also says order: [['startDate', 'DESC']]. Sequelize does not
    # put an include's order into the SQL, so the Node API follows insertion
    # order. projects.rowid is that order. rowid is not a column on the model,
    # so literal_column sends it as raw SQL the way sequelize.literal would.
    # with opens a session for the indented block and closes it when the block ends.
    with session_scope() as session:
        myself = session.scalars(select(Myself)).first()
        if myself is None:
            return None
        projects = session.scalars(
            select(Project)
            .where(Project.employer_id == myself.personal_employer_id)
            .order_by(literal_column("projects.rowid"))
        ).all()
        payload = {
            "id": myself.id,
            "name": myself.name,
            "pageContent": myself.page_content,
            "markdownContent": myself.markdown_content,
            "personalEmployerID": myself.personal_employer_id,
            "Projects": [
                {
                    "id": project.id,
                    "name": project.name,
                    "startDate": sequelize_date(project.start_date),
                    "endDate": sequelize_date(project.end_date),
                }
                for project in projects
            ],
        }
        return render_page_content(payload)
