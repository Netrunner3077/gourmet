from controllers.profile_controller import ProfileController
from utils.security import verify_password


def test_change_password_wrong_old(sample_user):
    ctrl = ProfileController()
    ok, msg = ctrl.change_password("wrongpass", "newpass123", "newpass123")
    assert not ok
    assert "неверно" in msg


def test_change_password_mismatch(sample_user):
    ctrl = ProfileController()
    ok, msg = ctrl.change_password("pass1234", "newpass123", "different")
    assert not ok
    assert "не совпадают" in msg


def test_change_password_weak_new(sample_user):
    ctrl = ProfileController()
    ok, msg = ctrl.change_password("pass1234", "123", "123")
    assert not ok
    assert "6 символов" in msg


def test_change_password_same_as_old(sample_user):
    ctrl = ProfileController()
    ok, msg = ctrl.change_password("pass1234", "pass1234", "pass1234")
    assert not ok
    assert "совпадает со старым" in msg


def test_change_password_success(sample_user, user_model):
    ctrl = ProfileController()
    ok, msg = ctrl.change_password("pass1234", "newpass123", "newpass123")
    assert ok
    
    user = user_model.get_by_id(sample_user["_id"])
    assert verify_password("newpass123", user["password_hash"])


def test_get_stats(sample_user, sample_product):
    ctrl = ProfileController()
    
    ctrl.reviews.create(sample_product, sample_user["_id"], "A", 5)
    ctrl.favorites.add(sample_user["_id"], sample_product)
    
    stats = ctrl.get_stats()
    assert stats["reviews"] == 1
    assert stats["favorites"] == 1
    assert stats["comments"] == 0


def test_change_login_success(sample_user, user_model):
    from utils.session import Session
    ctrl = ProfileController()
    ok, _ = ctrl.change_login("new_login")
    assert ok
    assert user_model.get_by_id(sample_user["_id"])["login"] == "new_login"
    assert Session.get_user()["login"] == "new_login"


def test_change_login_validation(sample_user, user_model):
    ctrl = ProfileController()
    ok, msg = ctrl.change_login("ab")
    assert not ok
    assert "4" in msg
    ok, msg = ctrl.change_login(sample_user["login"])
    assert not ok
    assert "уже установлен" in msg
    user_model.create_user("taken", "pass1234")
    ok, msg = ctrl.change_login("taken")
    assert not ok
    assert "уже существует" in msg


def test_change_login_unauthorized(user_model):
    from utils.session import Session
    Session.logout()
    ctrl = ProfileController()
    ok, _ = ctrl.change_login("another")
    assert not ok


def test_get_my_comments(sample_user, sample_product, user_model):
    ctrl = ProfileController()
    author_id = user_model.create_user("author_comments", "pass1234")
    rid = ctrl.reviews.create(sample_product, author_id, "Отзыв", 4)
    ctrl.reviews.add_comment(rid, sample_user["_id"], "Комментарий пользователя")
    comments = ctrl.get_my_comments()
    assert len(comments) == 1
    assert comments[0]["text"] == "Комментарий пользователя"
    assert comments[0]["product_name"] == "Тестовый товар"
    assert comments[0]["review_id"] == rid