from bson import ObjectId

import seed as seed_module
from controllers.product_controller import ProductController
from models.cart_model import CartModel
from models.category_model import CategoryModel
from models.favorite_model import FavoriteModel
from models.price_history_model import PriceHistoryModel
from models.product_model import ProductModel


def test_seed_creates_catalog_and_price_history():
    seed_module.seed()
    assert CategoryModel().count() == 3
    products = ProductModel().get_all()
    assert len(products) == 9

    history_model = PriceHistoryModel()
    total_points = 0
    for product in products:
        history = history_model.get_by_product(product["_id"])
        assert len(history) == seed_module.HISTORY_DAYS + 1
        prices = [point["price"] for point in history]
        assert all(price > 0 for price in prices)
        assert abs(product["current_price"] - prices[-1]) < 0.01
        assert all(point["store"] for point in history)
        total_points += len(history)
    assert total_points == 9 * (seed_module.HISTORY_DAYS + 1)

    sausage = ProductModel().find_by_name("Колбаса «Докторская» (варёная)")
    assert "E250" in sausage["composition"]
    analyzed = ProductController().get_product(sausage["_id"])
    assert "E250" in analyzed["additives"]


def test_reseed_cleans_carts_and_favorites():
    seed_module.seed()
    product = ProductModel().get_all()[0]
    user_id = ObjectId()
    FavoriteModel().add(user_id, product["_id"])
    CartModel().add_item(user_id, product["_id"], 2)
    assert FavoriteModel().count_by_user(user_id) == 1

    seed_module.seed()
    assert FavoriteModel().count_by_user(user_id) == 0
    assert CartModel().count_total_items(user_id) == 0
