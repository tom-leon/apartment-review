from models import Apartment
from tests.test_auth import sign_in


def test_nobody_can_add_an_apartment_with_made_up_details(client, db):
    response = client.post(
        "/apartment",
        json={
            "city": "Sydney",
            "country": "Australia",
            "country_code": "AU",
            "display_name": "1 Test St, Sydney, Australia",
        },
    )

    assert response.status_code == 404
    assert db.query(Apartment).count() == 0


def test_the_local_website_is_allowed_to_talk_to_the_app(client):
    response = client.options(
        "/apartments/from-osm",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert response.headers["access-control-allow-credentials"] == "true"


def test_an_unknown_website_is_not_allowed_to_talk_to_the_app(client):
    response = client.options(
        "/apartments/from-osm",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


# What the frontend sends: the "address" part of a Nominatim search result, plus
# its display name.
PICKED_ADDRESS = {
    "house_number": "12",
    "road": "Smith Street",
    "suburb": "Newtown",
    "city": "Sydney",
    "state": "New South Wales",
    "postcode": "2042",
    "country": "Australia",
    "country_code": "au",
    "display_name": "12, Smith Street, Newtown, Sydney, 2042, Australia",
}


def test_someone_who_is_not_signed_in_cannot_add_an_apartment(client, db):
    response = client.post("/apartments/from-osm", json=PICKED_ADDRESS)

    assert response.status_code == 401
    assert db.query(Apartment).count() == 0


def test_picking_an_address_creates_its_apartment(client, db, google_accounts):
    sign_in(client, google_accounts)
    response = client.post("/apartments/from-osm", json=PICKED_ADDRESS)

    assert response.status_code == 201
    apartment = db.query(Apartment).one()
    assert response.json()["uid"] == str(apartment.uid)
    assert apartment.street == "Smith Street"
    assert apartment.house_number == "12"
    assert apartment.suburb == "Newtown"
    assert apartment.city == "Sydney"
    assert apartment.postcode == "2042"
    assert apartment.country_code == "AU"


def test_picking_the_same_address_again_returns_the_same_apartment(
    client, db, google_accounts
):
    sign_in(client, google_accounts)
    first = client.post("/apartments/from-osm", json=PICKED_ADDRESS)
    second = client.post("/apartments/from-osm", json=PICKED_ADDRESS)

    assert second.json()["uid"] == first.json()["uid"]
    assert db.query(Apartment).count() == 1


def test_an_address_longer_than_any_real_one_is_refused(client, db, google_accounts):
    sign_in(client, google_accounts)
    response = client.post(
        "/apartments/from-osm", json={**PICKED_ADDRESS, "display_name": "x" * 501}
    )

    assert response.status_code == 422
    assert db.query(Apartment).count() == 0
