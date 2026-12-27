from utils.session import Session
from controllers.cart_controller import CartController


def test_cart_requires_auth(sample_product):
    Session.logout()
    ctrl = CartController()
    assert ctrl.get_items() == []
    assert ctrl.total() == 0
    assert ctrl.count() == 0
    ok, _ = ctrl.add(sample_product, 1)
    assert not ok


def test_cart_add_update_totals(sample_user, sample_product):
    ctrl = CartController()
    ok, _ = ctrl.add(sample_product, 2)
    assert ok
    items = ctrl.get_items()
    assert len(items) == 1
    assert items[0]["quantity"] == 2
    assert items[0]["subtotal"] == 200.0
    assert ctrl.total() == 200.0
    assert ctrl.count() == 2

    ok, _ = ctrl.update_quantity(sample_product, 3)
    assert ok
    assert ctrl.count() == 3
    assert ctrl.total() == 300.0

    ok, _ = ctrl.update_quantity(sample_product, 0)
    assert ok
    assert ctrl.get_items() == []
    assert ctrl.count() == 0


def test_cart_remove_clear_and_missing_product(sample_user, sample_product, product_model):
    ctrl = CartController()
    ctrl.add(sample_product, 1)
    ctrl.remove(sample_product)
    assert ctrl.count() == 0
    ctrl.add(sample_product, 5)
    ok, _ = ctrl.clear()
    assert ok
    assert ctrl.count() == 0
    ctrl.add(sample_product, 2)
    product_model.delete(sample_product)
    assert ctrl.get_items() == []
    assert ctrl.total() == 0
