from models import FeatureFlag


def test_a_feature_that_is_switched_on_is_listed(client, db):
    db.add(FeatureFlag(name="coffee", enabled=True))
    db.commit()

    assert client.get("/features").json() == ["coffee"]


def test_a_feature_that_is_switched_off_is_not_listed(client, db):
    db.add(FeatureFlag(name="coffee", enabled=False))
    db.commit()

    assert client.get("/features").json() == []
