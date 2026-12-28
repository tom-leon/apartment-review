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


def test_a_new_database_starts_with_no_coffee_link_and_nobody_having_to_sign_in(
    alembic_config,
):
    command.upgrade(alembic_config, "head")

    engine = sa.create_engine(alembic_config.get_main_option("sqlalchemy.url"))
    with engine.connect() as connection:
        rows = connection.execute(sa.text("SELECT name, enabled FROM feature_flag"))
        assert [tuple(row) for row in rows] == [
            ("coffee", False),
            ("sign_in_to_post", False),
        ]


def test_places_saved_before_rental_pages_each_get_their_own_page_address(
    alembic_config,
):
    command.upgrade(alembic_config, "b7c2e9d4a1f3")
    engine = sa.create_engine(alembic_config.get_main_option("sqlalchemy.url"))
    with engine.begin() as connection:
        for number, house_number in enumerate(["12", "5/12"]):
            connection.execute(
                sa.text(
                    "INSERT INTO apartment (uid, house_number, street, suburb, city, "
                    "state, postcode, country, country_code, display_name, "
                    "created_at, updated_at) VALUES (:uid, :house_number, "
                    "'Smith Street', 'Fitzroy', 'Melbourne', 'Victoria', :postcode, "
                    "'Australia', 'AU', 'somewhere', :day, :day)"
                ),
                {
                    "uid": f"0000000000000000000000000000000{number}",
                    "house_number": house_number,
                    "postcode": "3065",
                    "day": f"2026-01-0{number + 1}",
                },
            )
    engine.dispose()

    command.upgrade(alembic_config, "head")

    with engine.connect() as connection:
        rows = connection.execute(
            sa.text("SELECT slug FROM apartment ORDER BY created_at")
        )
        assert [row[0] for row in rows] == [
            "12-smith-street-fitzroy-victoria-3065",
            "12-smith-street-fitzroy-victoria-3065-2",
        ]
