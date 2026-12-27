from datetime import datetime, timedelta

from models.price_history_model import PriceHistoryModel


def test_add_price_point(sample_product):
    model = PriceHistoryModel()
    model.add(sample_product, 100.0, "Пятерочка")

    history = model.get_by_product(sample_product)
    assert len(history) == 1
    assert history[0]["price"] == 100.0
    assert history[0]["store"] == "Пятерочка"


def test_get_by_product_sorted(sample_product, monkeypatch):
    base = datetime(2026, 1, 1, 12, 0, 0)
    times = iter([base, base + timedelta(days=1)])
    monkeypatch.setattr(
        "models.price_history_model.utcnow", lambda: next(times)
    )
    model = PriceHistoryModel()
    model.add(sample_product, 100.0)
    model.add(sample_product, 120.0)

    history = model.get_by_product(sample_product)
    assert len(history) == 2
    assert history[0]["price"] == 100.0
    assert history[1]["price"] == 120.0


def test_add_accepts_explicit_date(sample_product):
    model = PriceHistoryModel()
    explicit = datetime(2025, 5, 1, 10, 0, 0)
    model.add(sample_product, 99.0, "Лента", date=explicit)
    history = model.get_by_product(sample_product)
    assert history[0]["date"] == explicit


def test_delete_by_product(sample_product):
    model = PriceHistoryModel()
    model.add(sample_product, 100.0)
    model.delete_by_product(sample_product)
    assert model.get_by_product(sample_product) == []
