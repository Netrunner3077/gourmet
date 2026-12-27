from bson import ObjectId
from controllers.stats_helpers import sync_user_stats
from models.cart_model import CartModel
from models.category_model import CategoryModel
from models.favorite_model import FavoriteModel
from models.price_history_model import PriceHistoryModel
from models.product_model import ProductModel
from models.review_model import ReviewModel
from models.user_model import UserModel
from utils.session import Session


_UNSET = object()


class AdminController:
    def __init__(self):
        self.products = ProductModel()
        self.categories = CategoryModel()
        self.users = UserModel()
        self.reviews = ReviewModel()
        self.price_history = PriceHistoryModel()
        self.favorites = FavoriteModel()
        self.carts = CartModel()

    def is_admin(self) -> bool:
        user = Session.get_user()
        return bool(user and user.get("is_admin"))

    def _denied(self):
        return False, "Доступ запрещён."

    def list_products(self):
        if not self.is_admin():
            return []
        return self.products.get_all()

    def get_product(self, product_id: ObjectId):
        if not self.is_admin():
            return None
        return self.products.get_by_id(product_id)

    def create_product(self, data: dict) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        try:
            self.products.create(
                name=data["name"],
                category_id=data["category_id"],
                brand=data["brand"],
                composition=data["composition"],
                allergens=data.get("allergens", []),
                additives=data.get("additives", []),
                images=data.get("images", []),
                current_price=data.get("current_price", 0.0),
            )
            return True, "Товар добавлен."
        except Exception as e:
            return False, f"Ошибка: {e}"

    def update_product(self, product_id: ObjectId, data: dict) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        try:
            self.products.update(product_id, data)
            return True, "Товар обновлён."
        except Exception as e:
            return False, f"Ошибка: {e}"

    def delete_product(self, product_id: ObjectId) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        reviews = self.reviews.get_by_product(product_id)
        affected = set()
        for review in reviews:
            affected.add(review.get("user_id"))
            for comment in review.get("comments", []):
                affected.add(comment.get("user_id"))
        self.reviews.delete_by_product(product_id)
        self.price_history.delete_by_product(product_id)
        self.favorites.remove_by_product(product_id)
        self.carts.remove_product_everywhere(product_id)
        self.products.delete(product_id)
        sync_user_stats(self.users, self.reviews, affected)
        return True, "Товар удалён."

    def list_categories(self):
        if not self.is_admin():
            return []
        return self.categories.get_all()

    def get_category(self, category_id: ObjectId):
        if not self.is_admin():
            return None
        return self.categories.get_by_id(category_id)

    def get_descendant_category_ids(self, category_id: ObjectId):
        if not self.is_admin():
            return []
        return self.categories.get_descendant_ids(category_id)

    def create_category(self, name: str, parent_id: ObjectId | None = None) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        name = (name or "").strip()
        if not name:
            return False, "Название не может быть пустым."
        if self.categories.get_by_name(name):
            return False, "Такая категория уже есть."
        if parent_id is not None and not self.categories.get_by_id(parent_id):
            return False, "Родительская категория не найдена."
        self.categories.create(name, parent_id)
        return True, "Категория добавлена."

    def update_category(self, category_id: ObjectId, name: str, parent_id=_UNSET) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        name = (name or "").strip()
        if not name:
            return False, "Название не может быть пустым."
        category = self.categories.get_by_id(category_id)
        if not category:
            return False, "Категория не найдена."
        existing = self.categories.get_by_name(name)
        if existing and existing["_id"] != category_id:
            return False, "Такая категория уже есть."
        if parent_id is not _UNSET and parent_id is not None:
            if parent_id == category_id:
                return False, "Категория не может быть родителем самой себе."
            if not self.categories.get_by_id(parent_id):
                return False, "Родительская категория не найдена."
            if parent_id in self.categories.get_descendant_ids(category_id):
                return False, "Нельзя выбрать потомка в качестве родителя."
        if parent_id is _UNSET:
            self.categories.update(category_id, name)
        else:
            self.categories.update(category_id, name, parent_id)
        return True, "Категория обновлена."

    def delete_category(self, category_id: ObjectId) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        self.products.clear_category(category_id)
        self.categories.set_children_parent_root(category_id)
        self.categories.delete(category_id)
        return True, "Категория удалена."

    def list_users(self):
        if not self.is_admin():
            return []
        users = self.users.list_all()
        ids = [u["_id"] for u in users]
        review_counts = self.reviews.count_reviews_by_users(ids)
        comment_counts = self.reviews.count_comments_by_users(ids)
        for user in users:
            user["stats"] = {
                "reviews_count": review_counts.get(user["_id"], 0),
                "comments_count": comment_counts.get(user["_id"], 0),
            }
        return users

    def toggle_user_block(self, user_id: ObjectId) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        if user_id == Session.get_user_id():
            return False, "Нельзя заблокировать самого себя."
        user = self.users.get_by_id(user_id)
        if not user:
            return False, "Пользователь не найден."
        self.users.set_blocked(user_id, not user.get("is_blocked", False))
        return True, "Статус изменён."

    def delete_user(self, user_id: ObjectId) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        if Session.get_user_id() == user_id:
            return False, "Нельзя удалить самого себя."
        user = self.users.get_by_id(user_id)
        if not user:
            return False, "Пользователь не найден."
        reviews = self.reviews.get_by_user(user_id)
        affected = set()
        for review in reviews:
            for comment in review.get("comments", []):
                affected.add(comment.get("user_id"))
        self.reviews.delete_by_user(user_id)
        self.reviews.remove_comments_by_user(user_id)
        self.favorites.remove_by_user(user_id)
        self.carts.delete_by_user(user_id)
        self.users.delete(user_id)
        affected.discard(user_id)
        sync_user_stats(self.users, self.reviews, affected)
        return True, "Пользователь удалён."

    def list_reviews(self):
        if not self.is_admin():
            return []
        reviews = self.reviews.list_all()
        if not reviews:
            return []

        prod_ids = list({r["product_id"] for r in reviews if "product_id" in r})
        products_by_id = {
            p["_id"]: p for p in self.products.get_many_by_ids(prod_ids)
        }

        user_ids = list({r["user_id"] for r in reviews if "user_id" in r})
        users_by_id = {
            u["_id"]: u for u in self.users.get_many_by_ids(user_ids)
        }

        for r in reviews:
            prod = products_by_id.get(r.get("product_id"))
            author = users_by_id.get(r.get("user_id"))
            r["product_name"] = prod["name"] if prod else "—"
            r["author_login"] = author["login"] if author else "—"

        return reviews

    def delete_review(self, review_id: ObjectId) -> tuple[bool, str]:
        if not self.is_admin():
            return self._denied()
        review = self.reviews.get_by_id(review_id)
        if not review:
            return False, "Отзыв не найден."
        affected = {review.get("user_id")}
        for comment in review.get("comments", []):
            affected.add(comment.get("user_id"))
        self.reviews.delete(review_id)
        sync_user_stats(self.users, self.reviews, affected)
        return True, "Отзыв удалён."
