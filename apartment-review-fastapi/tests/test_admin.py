import pytest

import admin
import main
from models import Apartment, FeatureFlag, Review, User
from tests.test_auth import sign_in


@pytest.fixture(autouse=True)
def admin_page_reads_the_test_database(monkeypatch, testing_session):
    monkeypatch.setattr(
        main.admin.authentication_backend, "session_maker", testing_session
    )
    for view in main.admin.views:
        monkeypatch.setattr(type(view), "session_maker", testing_session)


def sign_in_as_admin(client, db, google_accounts):
    sign_in(client, google_accounts)
    db.query(User).one().is_admin = True
    db.commit()


def add_review(db, content):
    apartment = Apartment(
        city="Sydney", country="Australia", country_code="au", display_name="1 Test St"
    )
    db.add(apartment)
    db.commit()
    review = Review(
        apartment_uid=apartment.uid, user_uid=db.query(User).one().uid, content=content
    )
    db.add(review)
    db.commit()
    return review


def test_someone_who_is_not_signed_in_cannot_open_the_admin_page(client):
    assert client.get("/admin/review/list").status_code == 403


def test_on_your_own_computer_the_admin_page_can_open_without_signing_in(
    client, monkeypatch
):
    monkeypatch.setattr(admin, "admin_without_sign_in", True)

    assert client.get("/admin/review/list").status_code == 200


def test_a_signed_in_person_who_is_not_an_admin_cannot_open_the_admin_page(
    client, google_accounts
):
    sign_in(client, google_accounts)

    assert client.get("/admin/review/list").status_code == 403


def test_a_new_person_is_not_an_admin(client, db, google_accounts):
    sign_in(client, google_accounts)

    assert db.query(User).one().is_admin is False


def test_an_admin_sees_the_reviews_on_the_admin_page(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    add_review(db, "Mould in the bathroom")

    response = client.get("/admin/review/list")

    assert response.status_code == 200
    assert "Mould in the bathroom" in response.text


def test_an_admin_deletes_a_review_with_one_click(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/review/remove/{review.uid}")

    assert db.query(Review).count() == 0


def test_an_admin_hides_a_review_with_one_click_and_shows_it_again(
    client, db, google_accounts
):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/review/save/{review.uid}", data={"status": "rejected"})
    db.refresh(review)
    assert review.status != "published"

    client.post(f"/admin/review/save/{review.uid}", data={"status": "published"})
    db.refresh(review)
    assert review.status == "published"


def test_an_admin_fixes_a_review_s_words_right_in_the_list(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom, call 0400 000 000")

    client.post(
        f"/admin/review/save/{review.uid}", data={"content": "Mould in the bathroom"}
    )

    db.refresh(review)
    assert review.content == "Mould in the bathroom"


def test_an_admin_makes_someone_an_admin_with_one_click(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    someone = User(name="Sam", email="sam@example.com", google_sub="sam")
    db.add(someone)
    db.commit()

    client.post(f"/admin/user/save/{someone.uid}", data={"is_admin": "true"})

    db.refresh(someone)
    assert someone.is_admin is True


def test_the_lists_have_no_tick_boxes_edit_buttons_or_actions_menu(
    client, db, google_accounts
):
    sign_in_as_admin(client, db, google_accounts)
    add_review(db, "Mould in the bathroom")

    for page in ["review", "user", "apartment", "feature-flag"]:
        html = client.get(f"/admin/{page}/list").text
        assert "select-box" not in html
        assert "fa-pen-to-square" not in html
        assert "Actions" not in html


def test_someone_who_is_not_an_admin_cannot_hide_a_review(client, db, google_accounts):
    sign_in(client, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/review/save/{review.uid}", data={"status": "rejected"})

    db.refresh(review)
    assert review.status == "published"


def test_an_admin_flips_a_feature_on_and_off_with_one_click_each(
    client, db, google_accounts
):
    sign_in_as_admin(client, db, google_accounts)
    db.add(FeatureFlag(name="coffee"))
    db.commit()

    page = client.post("/admin/feature-flag/save/coffee", data={"enabled": "true"})
    db.expire_all()
    assert db.get(FeatureFlag, "coffee").enabled is True
    assert page.status_code == 200
    assert "coffee" in page.text

    client.post("/admin/feature-flag/save/coffee", data={"enabled": "false"})
    db.expire_all()
    assert db.get(FeatureFlag, "coffee").enabled is False


def test_the_feature_list_shows_a_switch_for_each_feature(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    db.add(FeatureFlag(name="coffee"))
    db.commit()

    page = client.get("/admin/feature-flag/list").text

    assert 'action="save/coffee"' in page
    assert "form-switch" in page


def test_someone_who_is_not_an_admin_cannot_flip_a_feature(client, db, google_accounts):
    sign_in(client, google_accounts)
    db.add(FeatureFlag(name="coffee"))
    db.commit()

    client.post("/admin/feature-flag/save/coffee", data={"enabled": "true"})

    db.expire_all()
    assert db.get(FeatureFlag, "coffee").enabled is False


def test_every_list_shows_everything_that_is_saved(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    add_review(db, "Mould in the bathroom")
    db.add(FeatureFlag(name="coffee"))
    db.commit()

    for page, model in [
        ("review", Review),
        ("user", User),
        ("apartment", Apartment),
        ("feature-flag", FeatureFlag),
    ]:
        html = client.get(f"/admin/{page}/list").text
        view = next(view for view in main.admin.views if view.model is model)
        assert set(view._list_prop_names) == set(model.__table__.columns.keys())
        assert html.count("<td") == len(model.__table__.columns) + 1
        assert ">Delete</button>" in html


def test_a_review_in_the_list_says_which_apartment_and_who_wrote_it(
    client, db, google_accounts
):
    sign_in_as_admin(client, db, google_accounts)
    add_review(db, "Mould in the bathroom")

    page = client.get("/admin/review/list").text

    assert "1 Test St" in page
    assert db.query(User).one().email in page


def test_an_admin_changes_a_score_and_an_address(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")
    apartment = db.query(Apartment).one()

    client.post(f"/admin/review/save/{review.uid}", data={"landlord_rating": "35"})
    client.post(f"/admin/apartment/save/{apartment.uid}", data={"suburb": "Fitzroy"})

    db.expire_all()
    assert review.landlord_rating == 35
    assert apartment.suburb == "Fitzroy"


def test_an_admin_empties_a_score(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")
    review.landlord_rating = 35
    db.commit()

    client.post(f"/admin/review/save/{review.uid}", data={"landlord_rating": ""})

    db.expire_all()
    assert review.landlord_rating is None


def test_a_score_over_100_is_not_saved_and_the_admin_is_told(
    client, db, google_accounts
):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    page = client.post(
        f"/admin/review/save/{review.uid}", data={"landlord_rating": "101"}
    )

    db.expire_all()
    assert review.landlord_rating is None
    assert "Not saved" in page.text


def test_two_apartments_cannot_be_given_the_same_page(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    places = [
        Apartment(
            city="Sydney",
            country="Australia",
            country_code="au",
            display_name=n,
            slug=n,
        )
        for n in ("one", "two")
    ]
    db.add_all(places)
    db.commit()

    page = client.post(f"/admin/apartment/save/{places[1].uid}", data={"slug": "one"})

    db.expire_all()
    assert places[1].slug == "two"
    assert "Not saved" in page.text


def test_deleting_an_apartment_deletes_its_reviews(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/apartment/remove/{review.apartment_uid}")

    assert db.query(Apartment).count() == 0
    assert db.query(Review).count() == 0


def test_deleting_a_person_keeps_their_reviews(client, db, google_accounts):
    sign_in_as_admin(client, db, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/user/remove/{review.user_uid}")

    db.expire_all()
    assert db.query(User).count() == 0
    assert db.query(Review).one().user_uid is None


def test_someone_who_is_not_an_admin_cannot_delete_anything(
    client, db, google_accounts
):
    sign_in(client, google_accounts)
    review = add_review(db, "Mould in the bathroom")

    client.post(f"/admin/apartment/remove/{review.apartment_uid}")
    client.post(f"/admin/user/remove/{review.user_uid}")

    assert db.query(Apartment).count() == 1
    assert db.query(User).count() == 1
