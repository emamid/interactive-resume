# Equivalent to server/src/db/index.ts.
# That file creates one Sequelize instance, defines every model, then runs associations.

import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.db.models import Base

_session_factory: sessionmaker[Session] | None = None


def initialize(data_dir: str) -> None:
    # def starts the function. data_dir: str says the argument is a string.
    # -> None says it returns nothing. None is the Python null.
    # global, on the next line, means the assignment writes the module-level name.
    # new Sequelize('sequelize', '', '', { dialect: 'sqlite', storage, logging: false })
    # The first three arguments are the database name, username, and password.
    # SQLite ignores them. SQLAlchemy puts the filename in the URL instead.
    global _session_factory
    storage = os.path.join(data_dir, "resume.sqlite")
    engine = create_engine(f"sqlite:///{storage}", echo=False)
    # defineModel / associateModel already ran when the model classes were imported.
    # Touching Base.metadata is the stand-in for "the models are registered".
    # There is no sequelize.sync(): the Node server also leaves the existing tables alone.
    Base.metadata
    _session_factory = sessionmaker(bind=engine)


def get_sequelize() -> sessionmaker[Session]:
    # Equivalent to getSequelize(). Callers open a short-lived session per query,
    # the way each Sequelize findAll borrows a connection and releases it.
    if _session_factory is None:
        raise RuntimeError("initialize() has not been called")
    return _session_factory


# @contextmanager is a decorator on the def under it. It lets callers write
# `with session_scope() as session:`, which is a try/finally around that block.
# yield pauses here and hands the session to the block. The finally below still
# runs when the block ends, and that close is the connection release.
@contextmanager
def session_scope():
    session = get_sequelize()()
    try:
        yield session
    finally:
        session.close()
