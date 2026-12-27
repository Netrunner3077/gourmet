from datetime import timedelta

from controllers.compare_controller import CompareController
from utils.time_utils import utcnow


def _add_history(price_history_model, product_id):
    now = utcnow()
    for index, price in enumerate((100.0, 110.0, 105.0)):
        price_history_model.add(
            product_id, price, "Магнит",
            date=now - timedelta(days=2 - index),
        )


def test_price_chart_renders_empty_and_data(qapp):
    from views.price_chart import PriceChart
    chart = PriceChart()
    chart.set_history([])
    assert len(chart.figure.axes) == 1

    now = utcnow()
    chart.set_history([
        {"date": now - timedelta(days=2), "price": 100.0, "store": "Магнит"},
        {"date": now - timedelta(days=1), "price": 110.0, "store": "Лента"},
        {"date": now, "price": 105.0, "store": "Магнит"},
    ])
    assert len(chart.figure.axes) == 1
    assert len(chart.figure.axes[0].lines) >= 2
    chart.range_combo.setCurrentIndex(0)
    assert len(chart.figure.axes) == 1


def test_review_delete_button_emits(
    qapp, sample_user, sample_product, review_model
):
    from views.review_widget import ReviewWidget
    rid = review_model.create(sample_product, sample_user["_id"], "Текст", 5)
    review = review_model.get_by_id(rid)
    review["author_login"] = sample_user["login"]
    widget = ReviewWidget(review)
    received = []
    widget.delete_clicked.connect(lambda value: received.append(value))
    widget.btn_del.click()
    assert received == [rid]


def test_product_window_has_price_history(
    qapp, sample_user, sample_product, price_history_model
):
    from views.product_window import ProductWindow
    _add_history(price_history_model, sample_product)
    window = ProductWindow(sample_product)
    assert hasattr(window, "price_chart")
    assert window.price_stat_values["min"].text() != "—"
    assert window.price_stat_values["max"].text() != "—"
    assert window.price_stat_values["delta"].text() == "+5.0%"


def test_profile_favorites_actions_wired(
    qapp, sample_user, sample_product, favorite_model
):
    from views.profile_window import ProfileWindow
    from views.product_card import ProductCard
    favorite_model.add(sample_user["_id"], sample_product)
    window = ProfileWindow()

    def cards():
        result = []
        for i in range(window.fav_grid.count()):
            widget = window.fav_grid.itemAt(i).widget()
            if isinstance(widget, ProductCard):
                result.append(widget)
        return result

    assert len(cards()) == 1
    cards()[0].btn_cmp.click()
    assert CompareController.is_selected(sample_product)
    cards()[0].btn_fav.click()
    assert not favorite_model.is_favorite(sample_user["_id"], sample_product)
    assert cards() == []
    assert window.stat_favorites.property("value_label").text() == "0"


def test_profile_my_comments(
    qapp, sample_user, sample_product, user_model, review_model
):
    from views.profile_window import ProfileWindow
    author_id = user_model.create_user("author3", "pass1234")
    rid = review_model.create(sample_product, author_id, "Отзыв", 5)
    review_model.add_comment(rid, sample_user["_id"], "Мой комментарий")

    window = ProfileWindow()
    comments = window.profile_ctrl.get_my_comments()
    assert len(comments) == 1
    assert comments[0]["text"] == "Мой комментарий"
    assert comments[0]["product_name"] == "Тестовый товар"
    assert window.comments_container.count() >= 1


def test_main_window_catalog_and_home_reset(
    qapp, sample_user, sample_category, sample_product
):
    from views.main_window import MainWindow
    from views.product_card import ProductCard

    window = MainWindow()
    cards = [
        window.feed_grid.itemAt(i).widget()
        for i in range(window.feed_grid.count())
        if isinstance(window.feed_grid.itemAt(i).widget(), ProductCard)
    ]
    assert len(cards) == 1
    assert window.nav_home.isChecked()

    window._select_category(sample_category)
    assert window.current_category_id == sample_category
    window._on_home_clicked()
    assert window.current_category_id is None
    assert window.nav_home.isChecked()
