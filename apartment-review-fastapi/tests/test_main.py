import requests
import pytest
from fastapi import HTTPException

import main
from models import Apartment
from routers import apartments
from schemas import OSMAddressData, PickedPlace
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


# What OpenStreetMap says is at way 123: the "address" part of its answer, plus its
# display name.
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

# What the frontend sends: only which place on OpenStreetMap was picked.
PICKED = {"osm_type": "way", "osm_id": 123}


@pytest.fixture(autouse=True)
def openstreetmap(client):
    """A stand-in for OpenStreetMap: it knows one place, way 123, and counts how
    often it is asked. Addresses picked in an earlier test are forgotten."""
    apartments._picks.clear()
    asked = []

    def looked_up_address(picked: PickedPlace) -> OSMAddressData:
        asked.append(picked)
        if (picked.osm_type, picked.osm_id) != ("way", 123):
            raise HTTPException(status_code=404, detail="No such place")
        return OSMAddressData(**PICKED_ADDRESS, osm_type="way", osm_id=123)

    main.app.dependency_overrides[apartments.looked_up_address] = looked_up_address
    return asked


def test_anyone_can_pick_an_address_while_the_sign_in_switch_is_off(client, db):
    response = client.post("/apartments/from-osm", json=PICKED)

    assert response.status_code == 201
    assert db.query(Apartment).one().street == "Smith Street"


def test_picking_an_address_needs_sign_in_while_the_switch_is_on(
    client, db, openstreetmap, sign_in_switch_on
):
    response = client.post("/apartments/from-osm", json=PICKED)

    assert response.status_code == 401
    assert db.query(Apartment).count() == 0
    assert openstreetmap == []


def test_picking_an_address_creates_its_apartment(client, db, google_accounts):
    sign_in(client, google_accounts)
    response = client.post("/apartments/from-osm", json=PICKED)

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
    first = client.post("/apartments/from-osm", json=PICKED)
    second = client.post("/apartments/from-osm", json=PICKED)

    assert second.json()["uid"] == first.json()["uid"]
    assert db.query(Apartment).count() == 1


def test_the_saved_address_is_the_one_on_the_map_whatever_else_is_sent(
    client, db, google_accounts
):
    sign_in(client, google_accounts)
    response = client.post(
        "/apartments/from-osm",
        json={**PICKED, "road": "Made Up Road", "display_name": "1 Made Up Road"},
    )

    assert response.status_code == 201
    apartment = db.query(Apartment).one()
    assert apartment.street == "Smith Street"
    assert apartment.display_name == PICKED_ADDRESS["display_name"]


def test_an_address_typed_by_hand_instead_of_picked_is_refused(
    client, db, google_accounts
):
    sign_in(client, google_accounts)
    response = client.post("/apartments/from-osm", json=PICKED_ADDRESS)

    assert response.status_code == 422
    assert db.query(Apartment).count() == 0


def test_a_place_that_is_not_on_the_map_cannot_be_saved(client, db, google_accounts):
    sign_in(client, google_accounts)
    response = client.post(
        "/apartments/from-osm", json={"osm_type": "way", "osm_id": 999}
    )

    assert response.status_code == 404
    assert db.query(Apartment).count() == 0


class MapAnswer:
    """What OpenStreetMap sends back for one look-up."""

    def __init__(self, places, status_code=200):
        self.places = places
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code != 200:
            raise requests.HTTPError("failed")

    def json(self):
        return self.places


def test_the_map_is_asked_about_the_picked_place_and_its_answer_is_the_address(
    monkeypatch,
):
    asked = []

    def get(url, **request):
        asked.append((url, request["params"]["osm_ids"]))
        return MapAnswer(
            [
                {
                    "osm_type": "way",
                    "osm_id": 123,
                    "class": "building",
                    "display_name": PICKED_ADDRESS["display_name"],
                    "address": {
                        "road": "Smith Street",
                        "city": "Sydney",
                        "country_code": "au",
                    },
                }
            ]
        )

    monkeypatch.setattr(requests, "get", get)

    address = apartments.looked_up_address(PickedPlace(**PICKED))

    assert asked == [("https://nominatim.openstreetmap.org/lookup", "W123")]
    assert address.street == "Smith Street"
    assert address.display_name == PICKED_ADDRESS["display_name"]
    assert (address.osm_type, address.osm_id) == ("way", 123)


def test_a_place_the_map_does_not_know_is_not_found(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda url, **request: MapAnswer([]))

    with pytest.raises(HTTPException) as refused:
        apartments.looked_up_address(PickedPlace(**PICKED))

    assert refused.value.status_code == 404


def test_picking_an_address_says_try_later_when_the_map_cannot_be_reached(
    monkeypatch,
):
    monkeypatch.setattr(requests, "get", lambda url, **request: MapAnswer([], 503))

    with pytest.raises(HTTPException) as refused:
        apartments.looked_up_address(PickedPlace(**PICKED))

    assert refused.value.status_code == 503


def test_the_twenty_first_address_picked_in_one_day_has_to_wait_until_tomorrow(
    client, db, google_accounts, openstreetmap
):
    sign_in(client, google_accounts)
    for _ in range(20):
        assert client.post("/apartments/from-osm", json=PICKED).status_code == 201

    response = client.post("/apartments/from-osm", json=PICKED)

    assert response.status_code == 429
    # The map is not asked again either.
    assert len(openstreetmap) == 20


def test_after_a_hundred_addresses_in_one_day_the_next_visitor_has_to_sign_in(
    client, openstreetmap
):
    for _ in range(100):
        assert client.post("/apartments/from-osm", json=PICKED).status_code == 201

    assert client.post("/apartments/from-osm", json=PICKED).status_code == 401
    # The map is not asked again either.
    assert len(openstreetmap) == 100


def test_a_place_outside_australia_cannot_be_saved(monkeypatch):
    paris = {
        "osm_type": "way",
        "osm_id": 123,
        "display_name": "1 Rue de Rivoli, Paris, France",
        "address": {"road": "Rue de Rivoli", "city": "Paris", "country_code": "fr"},
    }
    monkeypatch.setattr(requests, "get", lambda url, **request: MapAnswer([paris]))

    with pytest.raises(HTTPException) as refused:
        apartments.looked_up_address(PickedPlace(**PICKED))

    assert refused.value.status_code == 404


def test_a_giant_message_is_turned_away(client):
    response = client.post("/reviews", json={"content": "a" * 200_000})

    assert response.status_code == 413


def test_strangers_cannot_read_the_list_of_everything_the_api_does(client):
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/openapi.json").status_code == 404
