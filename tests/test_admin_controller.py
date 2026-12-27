from bson import ObjectId
from controllers.admin_controller import AdminController
from utils.session import Session


def test_is_admin_false(sample_user):
    ctrl = AdminController()
    assert ctrl.is_admin() is False


def test_is_admin_true(admin_user):
    ctrl = AdminController()
    assert ctrl.is_admin() is True


def test_admin_methods_denied_for_regular_user(sample_user, sample_product):
    ctrl = AdminController()
    ok, _ = ctrl.delete_user(ObjectId())
    assert not ok
    ok, _ = ctrl.create_category("Новая")
    assert not ok
    ok, _ = ctrl.delete_review(ObjectId())
    assert not ok
    ok, _ = ctrl.create_product({"name": "X"})
    assert not ok
    assert ctrl.list_products() == []
    assert ctrl.list_categories() == []
    assert ctrl.list_users() == []
    assert ctrl.list_reviews() == []
    assert ctrl.get_product(sample_product) is None


def test_delete_user_self_fails(admin_user):
    ctrl = AdminController()
    ok, msg = ctrl.delete_user(admin_user["_id"])
    assert not ok
    assert "самого себя" in msg


def test_block_self_fails(admin_user):
    ctrl = AdminController()
    ok, msg = ctrl.toggle_user_block(admin_user["_id"])
    assert not ok
    assert "самого себя" in msg


def test_list_reviews_batch(sample_product, admin_user, user_model):
    ctrl = AdminController()
    author_id = user_model.create_user("author", "pass1234")
    ctrl.reviews.create(sample_product, author_id, "A", 5)
    ctrl.reviews.create(sample_product, author_id, "B", 4)

    res = ctrl.list_reviews()
    assert len(res) == 2
    assert res[0]["author_login"] == "author"
    assert res[0]["product_name"] == "Тестовый товар"


def test_delete_review_by_admin_updates_stats(
    admin_user, sample_product, user_model, review_model
):
    author_id = user_model.create_user("author2", "pass1234")
    rid = review_model.create(sample_product, author_id, "Текст", 5)
    user_model.set_stats(author_id, 1, 0)

    ctrl = AdminController()
    ok, _ = ctrl.delete_review(rid)
    assert ok
    assert review_model.get_by_id(rid) is None
    author = user_model.get_by_id(author_id)
    assert author["stats"]["reviews_count"] == 0


def test_delete_product_cascades(
    admin_user, sample_product, sample_user, product_model,
    review_model, favorite_model, cart_model, price_history_model
):
    review_model.create(sample_product, sample_user["_id"], "Текст", 5)
    favorite_model.add(sample_user["_id"], sample_product)
    cart_model.add_item(sample_user["_id"], sample_product, 2)
    price_history_model.add(sample_product, 100.0, "Магнит")

    Session.set_user(admin_user)
    ctrl = AdminController()
    ok, _ = ctrl.delete_product(sample_product)
    assert ok
    assert product_model.get_by_id(sample_product) is None
    assert review_model.get_by_product(sample_product) == []
    assert favorite_model.get_user_products(sample_user["_id"]) == []
    assert cart_model.get_or_create(sample_user["_id"])["items"] == []
    assert price_history_model.get_by_product(sample_product) == []
    user = ctrl.users.get_by_id(sample_user["_id"])
    assert user["stats"]["reviews_count"] == 0


def test_delete_user_cascades_and_stats(
    admin_user, sample_product, user_model, review_model,
    favorite_model, cart_model
):
    uid = user_model.create_user("victim", "pass1234")
    other_id = user_model.create_user("commenter", "pass1234")
    rid = review_model.create(sample_product, uid, "Текст", 5)
    review_model.add_comment(rid, other_id, "Коммент")
    favorite_model.add(uid, sample_product)
    cart_model.add_item(uid, sample_product, 1)
    user_model.set_stats(other_id, 0, 1)

    ctrl = AdminController()
    ok, _ = ctrl.delete_user(uid)
    assert ok
    assert user_model.get_by_id(uid) is None
    assert review_model.get_by_id(rid) is None
    assert favorite_model.get_user_products(uid) == []
    assert cart_model.count_total_items(uid) == 0
    other = user_model.get_by_id(other_id)
    assert other["stats"]["comments_count"] == 0


def test_delete_category_detaches_products_and_children(
    admin_user, category_model, product_model
):
    parent_id = category_model.create("Родитель")
    child_id = category_model.create("Ребёнок", parent_id)
    pid = product_model.create("Товар", parent_id, "B", "C")

    ctrl = AdminController()
    ok, _ = ctrl.delete_category(parent_id)
    assert ok
    assert category_model.get_by_id(parent_id) is None
    assert category_model.get_by_id(child_id)["parent_id"] is None
    assert product_model.get_by_id(pid)["category_id"] is None


def test_category_hierarchy_crud(admin_user, category_model):
    ctrl = AdminController()
    ok, _ = ctrl.create_category("Корень")
    assert ok
    root = category_model.get_by_name("Корень")
    ok, _ = ctrl.create_category("Ветка", root["_id"])
    assert ok
    child = category_model.get_by_name("Ветка")
    assert child["parent_id"] == root["_id"]

    ok, msg = ctrl.update_category(root["_id"], "Корень", child["_id"])
    assert not ok
    assert "потомка" in msg
    ok, msg = ctrl.update_category(root["_id"], "Корень", root["_id"])
    assert not ok
    assert "самой себе" in msg
    ok, _ = ctrl.create_category("Дубль")
    assert ok
    ok, _ = ctrl.create_category("Дубль")
    assert not ok

    ok, _ = ctrl.update_category(child["_id"], "Ветка 2", None)
    assert ok
    updated = category_model.get_by_id(child["_id"])
    assert updated["name"] == "Ветка 2"
    assert updated["parent_id"] is None

    assert ctrl.get_category(child["_id"])["name"] == "Ветка 2"
    assert len(ctrl.get_descendant_category_ids(root["_id"])) == 0
