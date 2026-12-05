from pathlib import Path

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config

ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"


@pytest.fixture
def alembic_config(tmp_path):
    """Alembic, pointed at an empty database of its own."""
    config = Config(ALEMBIC_INI)
    config.set_main_option("sqlalchemy.url", f"sqlite:///{tmp_path}/migrated.db")
    return config


def test_a_new_database_gets_exactly_the_tables_the_app_expects(alembic_config):
    command.upgrade(alembic_config, "head")

    # Raises when a model was changed without writing a migration for it.
    command.check(alembic_config)


def test_a_new_database_starts_with_the_coffee_link_switched_off(alembic_config):
    command.upgrade(alembic_config, "head")

    engine = sa.create_engine(alembic_config.get_main_option("sqlalchemy.url"))
    with engine.connect() as connection:
        rows = connection.execute(sa.text("SELECT name, enabled FROM feature_flag"))
        assert [tuple(row) for row in rows] == [("coffee", False)]
