from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import main
from test_recent_apartments import add_apartment, add_review


def add_reviewed_place(db, house_number, street, suburb="Fitzroy", postcode="3065"):
    """A place with one review that visitors can see."""
    apartment = add_apartment(db, house_number, street, suburb, postcode)
    add_review(db, apartment)
    return apartment


def found(client, typed, **params):
    """The streets of the places a search for these words finds."""
    response = client.get("/apartments/search", params={"q": typed, **params})
    assert response.status_code == 200
    return [apartment["street"] for apartment in response.json()]


def test_a_street_name_finds_the_reviewed_place_on_it(client, db):
    add_reviewed_place(db, "12", "Sample Street")
    add_reviewed_place(db, "88", "Example Road")

    assert found(client, "sample street") == ["Sample Street"]


def test_a_suburb_or_a_postcode_finds_every_reviewed_place_there(client, db):
    add_reviewed_place(db, "12", "Sample Street", "Fitzroy", "3065")
    add_reviewed_place(db, "3", "Other Street", "Fitzroy", "3065")
    add_reviewed_place(db, "88", "Example Road", "Glebe", "2037")

    assert sorted(found(client, "fitzroy")) == ["Other Street", "Sample Street"]
    assert sorted(found(client, "3065")) == ["Other Street", "Sample Street"]


def test_the_words_can_be_in_any_order_and_any_letter_case(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    assert found(client, "FITZROY sample 12") == ["Sample Street"]


def test_part_of_a_word_is_enough(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    assert found(client, "samp fitz") == ["Sample Street"]


def test_a_unit_number_in_front_of_the_street_number_is_left_out(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    assert found(client, "5/12 Sample St, Fitzroy") == ["Sample Street"]


def test_a_short_form_finds_the_full_word(client, db):
    place = add_reviewed_place(db, "88", "Example Road", "Glebe", "2037")
    place.display_name = (
        "88, Example Road, Glebe, Sydney, New South Wales, 2037, Australia"
    )
    db.commit()

    assert found(client, "88 example rd glebe nsw") == ["Example Road"]


def test_a_half_typed_word_that_looks_like_a_short_form_still_finds_the_place(
    client, db
):
    add_reviewed_place(db, "12", "Sample Street")

    # "sa" is short for South Australia, and also how "sample" starts
    assert found(client, "12 sa") == ["Sample Street"]


def test_a_place_nobody_has_reviewed_is_not_found(client, db):
    add_apartment(db, "12", "Sample Street")

    assert found(client, "sample") == []


def test_a_place_whose_only_review_is_hidden_is_not_found(client, db):
    apartment = add_apartment(db, "12", "Sample Street")
    add_review(db, apartment, status="pending")

    assert found(client, "sample") == []


def test_a_word_that_is_not_in_the_address_finds_nothing(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    assert found(client, "12 sample road") == []


def test_signs_alone_find_nothing(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    assert found(client, "?!%_") == []


def test_search_stops_at_the_number_of_places_asked_for(client, db):
    add_reviewed_place(db, "1", "Sample Street")
    add_reviewed_place(db, "2", "Sample Street")
    add_reviewed_place(db, "3", "Sample Street")

    assert len(found(client, "sample", limit=2)) == 2


def test_a_found_place_comes_as_the_same_card_the_home_page_shows(client, db):
    add_reviewed_place(db, "12", "Sample Street")

    cards = client.get("/apartments/search", params={"q": "sample"}).json()

    assert len(cards) == 1
    assert cards == client.get("/apartments/recent").json()


def test_search_says_try_later_when_the_database_is_broken(client):
    # A real database with no tables in it, so the query fails for real.
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    broken_session = sessionmaker(bind=engine)

    def broken_db():
        db = broken_session()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[main.get_db] = broken_db

    response = client.get("/apartments/search", params={"q": "sample"})

    assert response.status_code == 503
    assert response.json() == {"detail": "Search is unavailable right now"}
