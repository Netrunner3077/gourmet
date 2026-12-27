from controllers.import_controller import ImportController


REMOTE = {
    "name": "Тестовый йогурт",
    "brand": "ТестБренд",
    "composition": "Молоко, сахар",
    "allergens": ["Лактоза"],
    "additives": [],
    "categories": ["yogurt"],
    "image_url": "https://example.com/image.jpg",
}


def test_search_ignores_empty_query():
    ctrl = ImportController()
    assert ctrl.search("   ") == []


def test_search_and_barcode_delegate_to_client():
    ctrl = ImportController()
    ctrl.client.search_by_name = lambda q, limit=20: [{"name": q}]
    ctrl.client.get_by_barcode = lambda b: {"name": "barcode product", "barcode": b}
    assert ctrl.search("молоко") == [{"name": "молоко"}]
    assert ctrl.get_by_barcode("123") == {"name": "barcode product", "barcode": "123"}
    assert ctrl.get_by_barcode("") is None


def test_guess_category_id(sample_category, category_model):
    ctrl = ImportController()
    dairy_id = category_model.create("Молочные изделия")
    category_model.create("Мясные изделия")
    remote = {"name": "Молоко 3.2%", "categories": ["dairies"]}
    assert ctrl.guess_category_id(remote) == dairy_id
    fallback = ctrl.guess_category_id({"name": "Неизвестный", "categories": []})
    assert fallback in {c["_id"] for c in category_model.get_all()}


def test_import_product_and_duplicate(sample_category, product_model, monkeypatch):
    ctrl = ImportController()
    monkeypatch.setattr(ctrl, "_download_image", lambda url, name: "yogurt.jpg")
    ok, msg = ctrl.import_product(
        REMOTE, sample_category, price=55.5, download_image=True
    )
    assert ok
    product = product_model.find_by_name(REMOTE["name"])
    assert product["current_price"] == 55.5
    assert product["images"] == ["yogurt.jpg"]
    ok, msg = ctrl.import_product(REMOTE, sample_category, price=55.5)
    assert not ok
    assert "уже есть" in msg


def test_import_product_invalid(sample_category):
    ctrl = ImportController()
    ok, _ = ctrl.import_product({}, sample_category)
    assert not ok


def test_download_image_rejects_non_http(sample_category, monkeypatch):
    ctrl = ImportController()
    assert ctrl._download_image("ftp://example.com/a.jpg", "name") is None
    assert ctrl._download_image("", "name") is None
