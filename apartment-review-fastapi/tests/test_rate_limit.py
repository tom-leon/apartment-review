import pytest

import rate_limit
from models import Review
from tests.test_auth import sign_in
from tests.test_review_endpoints import add_place, post_review


@pytest.fixture(autouse=True)
def nobody_has_visited_yet(monkeypatch):
    """Every count starts at zero, and the clock stands still."""
    monkeypatch.setattr(rate_limit, "time", lambda: 1_000_000_000)
    for limit in ("requests", "sign_ins", "reviews", "picks"):
        getattr(rate_limit, limit).counts.clear()


def come_from(client, address):
    client.headers["do-connecting-ip"] = address


def post_reviews(client, db, how_many):
    return [
        post_review(client, add_place(db, f"{n}").uid, content="Hi").status_code
        for n in range(how_many)
    ]


def test_one_visitor_can_post_five_reviews_a_day_then_has_to_sign_in(client, db):
    come_from(client, "1.1.1.1")

    assert post_reviews(client, db, 6) == [201] * 5 + [401]
    assert db.query(Review).count() == 5


def test_a_spammer_does_not_stop_the_next_visitor_from_posting(client, db):
    come_from(client, "1.1.1.1")
    post_reviews(client, db, 60)

    come_from(client, "2.2.2.2")

    assert post_review(client, add_place(db, "99").uid).status_code == 201


def test_one_home_is_one_visitor_even_when_its_address_changes_a_little(client, db):
    come_from(client, "2001:db8:1:1::1")
    post_reviews(client, db, 5)

    come_from(client, "2001:db8:1:1::2")

    assert post_review(client, add_place(db, "99").uid).status_code == 401


def test_signing_in_lets_you_go_on_after_five_reviews(client, db, google_accounts):
    come_from(client, "1.1.1.1")
    post_reviews(client, db, 5)

    sign_in(client, google_accounts)

    assert post_review(client, add_place(db, "99").uid).status_code == 201


def test_the_five_reviews_come_back_the_next_day(client, db, monkeypatch):
    come_from(client, "1.1.1.1")
    post_reviews(client, db, 6)
    tomorrow = rate_limit.time() + 24 * 60 * 60

    monkeypatch.setattr(rate_limit, "time", lambda: tomorrow)

    assert post_review(client, add_place(db, "99").uid).status_code == 201


def test_one_visitor_can_pick_ten_addresses_a_day_then_has_to_sign_in(client):
    come_from(client, "1.1.1.1")
    # Not a real place, so the map itself is never asked.
    answers = [
        client.post("/apartments/from-osm", json={"osm_type": "way", "osm_id": 0})
        for _ in range(11)
    ]

    assert [answer.status_code for answer in answers] == [422] * 10 + [401]


def test_after_ten_tries_to_sign_in_you_wait_a_minute(client):
    come_from(client, "1.1.1.1")

    answers = [client.post("/auth/google", json={}).status_code for _ in range(11)]

    assert answers == [422] * 10 + [429]


def test_someone_who_asks_for_pages_non_stop_is_told_to_slow_down(client):
    come_from(client, "1.1.1.1")

    answers = [client.get("/features").status_code for _ in range(101)]
    come_from(client, "2.2.2.2")

    assert answers == [200] * 100 + [429]
    assert client.get("/features").status_code == 200
