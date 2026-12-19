from datetime import datetime

from controllers import apartments
from controllers.apartments import get_or_create_apartment
from schemas import OSMAddressData
from tests.test_recent_apartments import add_review, maps_key  # noqa: F401


def save_place(db, house_number="12", street="Smith Street", postcode="3065"):
    apartment, _ = get_or_create_apartment(
        db,
        OSMAddressData(
            house_number=house_number,
            street=street,
            suburb="Fitzroy",
            city="Melbourne",
            state="Victoria",
            postcode=postcode,
            country="Australia",
            country_code="au",
            display_name=f"{house_number}, {street}, Fitzroy, Melbourne, Victoria",
        ),
    )
    return apartment


def test_a_new_place_gets_a_page_address_made_of_its_address_words(db):
    assert save_place(db).slug == "12-smith-street-fitzroy-victoria-3065"


def test_a_unit_number_never_gets_into_the_page_address(db):
    place = save_place(db, house_number="5/12")

    assert place.slug == "12-smith-street-fitzroy-victoria-3065"


def test_two_places_with_the_same_words_get_two_addresses(db):
    first = save_place(db, house_number="12")
    second = save_place(db, house_number="7/12")
    third = save_place(db, house_number="9/12")

    assert first.slug == "12-smith-street-fitzroy-victoria-3065"
    assert second.slug == "12-smith-street-fitzroy-victoria-3065-2"
    assert third.slug == "12-smith-street-fitzroy-victoria-3065-3"


def test_the_home_page_list_says_where_each_rental_page_is(client, db):
    add_review(db, save_place(db), status="published", content="Fine.")

    response = client.get("/apartments/recent")

    assert response.json()[0]["slug"] == "12-smith-street-fitzroy-victoria-3065"


def test_a_rental_page_shows_the_address_the_score_and_every_review(client, db):
    place = save_place(db)
    add_review(
        db,
        place,
        written_at=datetime(2026, 1, 1),
        status="published",
        content="Cold in winter.",
        condition_rating=40,
    )
    add_review(
        db,
        place,
        written_at=datetime(2026, 2, 1),
        status="published",
        content="Quiet street.",
        condition_rating=60,
    )

    response = client.get("/apartments/by-slug/12-smith-street-fitzroy-victoria-3065")

    assert response.status_code == 200
    rental = response.json()
    assert rental["street"] == "Smith Street"
    assert rental["suburb"] == "Fitzroy"
    assert rental["review_count"] == 2
    assert rental["average_score"] == 50
    assert [review["content"] for review in rental["reviews"]] == [
        "Quiet street.",
        "Cold in winter.",
    ]


def test_a_rental_that_does_not_exist_says_so(client, db):
    response = client.get("/apartments/by-slug/1-nowhere-road")

    assert response.status_code == 404


def test_a_rental_nobody_has_reviewed_has_no_page(client, db):
    save_place(db)

    response = client.get("/apartments/by-slug/12-smith-street-fitzroy-victoria-3065")

    assert response.status_code == 404


def test_a_hidden_date_stays_hidden_on_the_rental_page(client, db):
    place = save_place(db)
    add_review(db, place, status="published", content="Fine.", show_post_date=False)

    response = client.get("/apartments/by-slug/12-smith-street-fitzroy-victoria-3065")

    assert response.json()["reviews"][0]["posted_on"] is None
    assert "created_at" not in response.json()["reviews"][0]


def test_a_rental_page_never_says_who_wrote_a_review_or_their_unit(client, db):
    place = save_place(db)
    add_review(db, place, status="published", content="Fine.", unit_number="5")

    review = client.get(
        "/apartments/by-slug/12-smith-street-fitzroy-victoria-3065"
    ).json()["reviews"][0]

    assert "user_uid" not in review
    assert "unit_number" not in review


def test_a_very_long_address_still_gets_a_page_address_that_fits(db):
    place, _ = get_or_create_apartment(
        db,
        OSMAddressData(
            city="Melbourne",
            country="Australia",
            country_code="au",
            display_name=", ".join(["Somewhere Very Far Away"] * 20),
        ),
    )

    assert len(place.slug) <= 200
    assert not place.slug.endswith("-")


def test_a_place_is_still_saved_when_another_takes_its_page_address_first(
    db, monkeypatch
):
    first = save_place(db, house_number="12")
    # What the second place is told is free, a moment before the first one takes it.
    real_page_address = apartments.page_address
    answers = iter([first.slug])
    monkeypatch.setattr(
        apartments,
        "page_address",
        lambda db, place: next(answers, None) or real_page_address(db, place),
    )

    second = save_place(db, house_number="7/12")

    assert second.house_number == "7/12"
    assert second.slug == "12-smith-street-fitzroy-victoria-3065-2"


def test_a_place_saved_without_a_page_address_gets_one_when_picked_again(db):
    place = save_place(db)
    place.slug = None
    db.commit()

    assert save_place(db).slug == "12-smith-street-fitzroy-victoria-3065"


def test_the_list_for_google_holds_every_reviewed_rental_and_nothing_else(client, db):
    add_review(db, save_place(db, house_number="12"), status="published")
    add_review(db, save_place(db, house_number="14"), status="hidden")
    save_place(db, house_number="16")

    response = client.get("/apartments/slugs")

    assert response.status_code == 200
    assert response.json() == ["12-smith-street-fitzroy-victoria-3065"]
