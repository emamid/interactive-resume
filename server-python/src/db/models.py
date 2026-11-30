# Equivalent to the files in server/src/db/models.
# Each Sequelize sequelize.define(...) is a SQLAlchemy class below.
# tableName and the camelCase column names match the existing resume.sqlite file.
# Sequelize adds createdAt and updatedAt unless timestamps: false. These tables have both.
# Relationships at the bottom of each class are that file's associateModel().
# constraints: false in the Node models means there is no database foreign key,
# so these relationships name the join columns themselves instead of ForeignKey().

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# class declares a type, like a TypeScript class. The indented lines are the body.
class Base(DeclarativeBase):
    # pass is an empty body. Python has no empty {}. Base only exists so the models share one registry.
    pass


class EmployerReference(Base):
    # server/src/db/models/EmployerReference.ts. No associateModel in that file.
    # __tablename__ is tableName. Names that start and end with __ are Python's own hooks.
    __tablename__ = "employer_references"

    # id: Mapped[str] is a typed field, like `id: string` on a class.
    # str | None on the fields below means string or null. None is null.
    # mapped_column is the Sequelize attribute. When the Python name differs from the
    # column, the quoted string is the real column: mapped_column("referenceID", String).
    id: Mapped[str] = mapped_column(String, primary_key=True)
    reference_id: Mapped[str | None] = mapped_column("referenceID", String)
    employer_id: Mapped[str | None] = mapped_column("employerID", String)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)


class Employer(Base):
    # server/src/db/models/Employer.ts
    __tablename__ = "employers"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    position: Mapped[str | None] = mapped_column(Text)
    page_content: Mapped[str | None] = mapped_column("pageContent", Text)
    markdown_content: Mapped[str | None] = mapped_column("markdownContent", Text)
    url: Mapped[str | None] = mapped_column(Text)
    start_date: Mapped[str | None] = mapped_column("startDate", String)
    end_date: Mapped[str | None] = mapped_column("endDate", String)
    # DataTypes.NUMBER. The column is a SQLite REAL.
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)

    # Employer.hasMany(Project, { foreignKey: 'employerID', as: 'Projects' })
    # "Project" is in quotes because that class is defined further down in this file.
    # list["Project"] means Project[]. relationship(...) is the association.
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        primaryjoin="Employer.id == Project.employer_id",
        foreign_keys="Project.employer_id",
        viewonly=True,
    )
    # Employer.belongsToMany(Reference, { through: EmployerReference, as: 'References' })
    references: Mapped[list["Reference"]] = relationship(
        "Reference",
        secondary="employer_references",
        primaryjoin="Employer.id == EmployerReference.employer_id",
        secondaryjoin="Reference.id == EmployerReference.reference_id",
        viewonly=True,
    )


class Image(Base):
    # server/src/db/models/Images.ts. The model name is Image and the table is images.
    __tablename__ = "images"

    filename: Mapped[str] = mapped_column(Text, primary_key=True)
    caption: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    project_id: Mapped[str | None] = mapped_column("projectID", String)
    sort_order: Mapped[int | None] = mapped_column("sortOrder", Integer)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)


class Myself(Base):
    # server/src/db/models/Myself.ts
    __tablename__ = "myself"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    page_content: Mapped[str | None] = mapped_column("pageContent", Text)
    markdown_content: Mapped[str | None] = mapped_column("markdownContent", Text)
    personal_employer_id: Mapped[str | None] = mapped_column("personalEmployerID", String)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)

    # Myself.hasMany(Project, { foreignKey: 'employerID', sourceKey: 'personalEmployerID', as: 'Projects' })
    # sourceKey means "compare Project.employerID to Myself.personalEmployerID", not to Myself.id.
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        primaryjoin="Myself.personal_employer_id == Project.employer_id",
        foreign_keys="Project.employer_id",
        viewonly=True,
    )


class Project(Base):
    # server/src/db/models/Project.ts
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    page_content: Mapped[str | None] = mapped_column("pageContent", Text)
    markdown_content: Mapped[str | None] = mapped_column("markdownContent", Text)
    start_date: Mapped[str | None] = mapped_column("startDate", String)
    end_date: Mapped[str | None] = mapped_column("endDate", String)
    employer_id: Mapped[str | None] = mapped_column("employerID", String)
    # DataTypes.BOOLEAN. The file stores null or the integer 1. Integer keeps that 1
    # so sequelize_boolean() can turn it into true, which is what Sequelize sends.
    is_personal: Mapped[int | None] = mapped_column("isPersonal", Integer)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)

    # Project.belongsTo(Employer, { foreignKey: 'employerID', as: 'Employer' })
    employer: Mapped["Employer | None"] = relationship(
        "Employer",
        primaryjoin="Project.employer_id == Employer.id",
        foreign_keys="Project.employer_id",
        viewonly=True,
    )
    # Project.hasMany(Image, { foreignKey: 'projectID', as: 'Images' })
    images: Mapped[list[Image]] = relationship(
        "Image",
        primaryjoin="Project.id == Image.project_id",
        foreign_keys="Image.project_id",
        viewonly=True,
    )
    # Project.belongsToMany(Tag, { through: ProjectTag, as: 'Tags' })
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary="project_tags",
        primaryjoin="Project.id == ProjectTag.project_id",
        secondaryjoin="Tag.id == ProjectTag.tag_id",
        viewonly=True,
    )


class ProjectTag(Base):
    # server/src/db/models/ProjectTag.ts
    __tablename__ = "project_tags"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    project_id: Mapped[str | None] = mapped_column("projectID", String)
    # DataTypes.BOOLEAN. Declared INTEGER, but the stored values are null or the text "true".
    # A numeric column type would reject "true". String leaves the text alone so
    # sequelize_boolean() can parse it the way Sequelize's BOOLEAN parser does.
    superseded: Mapped[str | None] = mapped_column("superseded", String)
    tag_id: Mapped[str | None] = mapped_column("tagID", String)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)

    # ProjectTag.belongsTo(Tag, { foreignKey: 'tagID', as: 'Tag' })
    tag: Mapped["Tag | None"] = relationship(
        "Tag",
        primaryjoin="ProjectTag.tag_id == Tag.id",
        foreign_keys="ProjectTag.tag_id",
        viewonly=True,
    )
    # ProjectTag.belongsTo(Project, { foreignKey: 'projectID', as: 'Project' })
    project: Mapped[Project | None] = relationship(
        "Project",
        primaryjoin="ProjectTag.project_id == Project.id",
        foreign_keys="ProjectTag.project_id",
        viewonly=True,
    )


class Reference(Base):
    # server/src/db/models/Reference.ts. No associateModel in that file.
    # The table name "references" is a SQL keyword. __tablename__ still works because
    # SQLAlchemy quotes it. The Node model sets tableName: 'references' for the same reason.
    __tablename__ = "references"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)


class Tag(Base):
    # server/src/db/models/Tags.ts. The model name is Tag and the table is tags.
    __tablename__ = "tags"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(Text)
    layer: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str | None] = mapped_column("createdAt", String)
    updated_at: Mapped[str | None] = mapped_column("updatedAt", String)

    # Tag.belongsToMany(Project, { through: ProjectTag, as: 'Projects' })
    projects: Mapped[list[Project]] = relationship(
        "Project",
        secondary="project_tags",
        primaryjoin="Tag.id == ProjectTag.tag_id",
        secondaryjoin="Project.id == ProjectTag.project_id",
        viewonly=True,
    )
