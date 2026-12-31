from alembic import context

from notes_api import models  # noqa: F401  registers the tables on Base.metadata
from notes_api.db import Base, get_engine

with get_engine().connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        # SQLite cannot alter most columns in place; batch mode rebuilds the table instead.
        render_as_batch=connection.dialect.name == "sqlite",
    )
    with context.begin_transaction():
        context.run_migrations()
