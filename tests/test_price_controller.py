from datetime import timedelta
from bson import ObjectId
from controllers.price_controller import PriceController
from utils.time_utils import utcnow


def test_get_history_empty(sample_product):
    ctrl = PriceController()
    assert ctrl.get_history(sample_product) == []
    stats = ctrl.get_stats(sample_product)
    assert stats["count"] == 0
    assert stats["current"] == 0


def test_add_price_point_updates_product(sample_product, product_model):
    ctrl = PriceController()
    ok, _ = ctrl.add_price_point(sample_product, 123.45, "Магнит")
    assert ok
    product = product_model.get_by_id(sample_product)
    assert product["current_price"] == 123.45
    history = ctrl.get_history(sample_product)
    assert history[0]["store"] == "Магнит"


def test_add_price_point_validation(sample_product):
    ctrl = PriceController()
    ok, msg = ctrl.add_price_point(sample_product, 0, "Магнит")
    assert not ok
    assert "больше нуля" in msg
    ok, _ = ctrl.add_price_point(sample_product, -5, "Магнит")
    assert not ok


def test_stats_and_grouping(sample_product, price_history_model):
    now = utcnow()
    price_history_model.add(sample_product, 100.0, "Магнит", date=now - timedelta(days=10))
    price_history_model.add(sample_product, 120.0, "Лента", date=now - timedelta(days=5))
    price_history_model.add(sample_product, 110.0, "Магнит", date=now)

    ctrl = PriceController()
    stats = ctrl.get_stats(sample_product)
    assert stats["min"] == 100.0
    assert stats["max"] == 120.0
    assert stats["avg"] == 110.0
    assert stats["current"] == 110.0
    assert stats["delta_pct"] == 10.0
    assert stats["count"] == 3

    grouped = ctrl.grouped_by_store(sample_product)
    assert grouped["Магнит"] == [100.0, 110.0]
    assert grouped["Лента"] == [120.0]
    assert len(ctrl.last_days(sample_product, 7)) == 2


def test_unknown_product_stats():
    ctrl = PriceController()
    stats = ctrl.get_stats(ObjectId())
    assert stats["count"] == 0
