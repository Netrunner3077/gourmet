from bson import ObjectId
from utils.session import Session


def test_refresh_without_session():
    Session.logout()
    assert Session.refresh() is False


def test_refresh_active_user(sample_user):
    assert Session.refresh() is True
    assert Session.is_authenticated()


def test_refresh_blocked_user_logs_out(sample_user, user_model):
    user_model.set_blocked(sample_user["_id"], True)
    assert Session.refresh() is False
    assert not Session.is_authenticated()


def test_refresh_deleted_user_logs_out(sample_user, user_model):
    user_model.delete(sample_user["_id"])
    assert Session.refresh() is False
    assert not Session.is_authenticated()


def test_get_user_id_empty():
    Session.logout()
    assert Session.get_user_id() is None
