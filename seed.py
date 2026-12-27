"""Заполняет БД базовыми категориями, товарами и историей цен.
Запускать один раз: python seed.py
"""
import random
from datetime import timedelta

from models.database import Database, init_indexes
from models.category_model import CategoryModel
from models.price_history_model import PriceHistoryModel
from models.product_model import ProductModel
from utils.time_utils import utcnow


CATEGORIES = ["Молочные изделия", "Мясные изделия", "Газированные напитки"]

PRODUCTS = [
    ("Молочные изделия", "Молоко «Коровка из Кореновки» 2,5%", "Коровка из Кореновки", "Молоко цельное, молоко обезжиренное. Массовая доля жира 2,5%.", ["Лактоза"], [], ["milk.jpg"], 89.90),
    ("Молочные изделия", "Сыр «Российский»", "Простоквашино", "Молоко нормализованное, соль, закваска, ферментный препарат.", ["Лактоза"], [], ["cheese.jpg"], 179.50),
    ("Молочные изделия", "Творог «Простоквашино» 9%", "Простоквашино", "Молоко нормализованное, закваска. Массовая доля жира 9%.", ["Лактоза"], [], ["cottage_cheese.jpg"], 129.00),
    ("Мясные изделия", "Колбаса «Докторская» (варёная)", "Тавр", "Свинина, говядина, яйца куриные, молоко, соль, нитрит натрия (E250).", ["Яйца", "Лактоза"], ["E250"], ["sausage.jpg"], 219.00),
    ("Мясные изделия", "Шницель из свинины", "Дальние Дали", "Свинина, лук, соль, специи, панировочные сухари.", ["Глютен"], [], ["schnitzel.jpg"], 259.90),
    ("Мясные изделия", "Курица «Цыплёнок-бройлер»", "Белая Птица", "Мясо цыплёнка-бройлера. Замороженное.", [], [], ["chicken.jpg"], 189.00),
    ("Газированные напитки", "Добрый Кола", "Добрый", "Вода газированная, сахар, краситель E150d, кислота ортофосфорная, кофеин, ароматизаторы.", [], ["E150d", "E338"], ["good_kola.jpg"], 79.00),
    ("Газированные напитки", "Bitter", "Bitter", "Вода газированная, сахар, лимонная кислота, натуральные экстракты трав, хинин.", [], ["E330"], ["bitter.jpg"], 89.00),
    ("Газированные напитки", "Квас «Русский Дар»", "Русский Дар", "Вода, сахар, солод ржаной, дрожжи, кислота молочная.", ["Глютен"], [], ["kvas.jpg"], 69.00),
]

STORES = [
    "Пятёрочка", "Магнит", "Перекрёсток",
    "Лента", "ВкусВилл", "Ашан",
]
HISTORY_DAYS = 45


def _generate_price_series(base_price: float, rng: random.Random) -> list[float]:
    prices = []
    current = float(base_price)
    lower = base_price * 0.85
    upper = base_price * 1.15
    for _ in range(HISTORY_DAYS + 1):
        prices.append(round(current, 2))
        drift = rng.uniform(-0.015, 0.015)
        current = min(upper, max(lower, current * (1 + drift)))
    return prices


def seed():
    db = Database()
    init_indexes()

    cat_model = CategoryModel()
    prod_model = ProductModel()
    price_model = PriceHistoryModel()

    if cat_model.count() > 0 or prod_model.count() > 0:
        print("[SEED] База уже наполнена. Очищаю старые записи...")
        db.categories.delete_many({})
        db.products.delete_many({})
        db.reviews.delete_many({})
        db.price_history.delete_many({})
        db.carts.delete_many({})
        db.favorites.delete_many({})

    cat_ids = {}
    for name in CATEGORIES:
        cid = cat_model.create(name)
        cat_ids[name] = cid
        print(f"[SEED] Категория: {name} → {cid}")

    now = utcnow()
    for idx, (cat_name, name, brand, composition, allergens, additives, images, price) in enumerate(PRODUCTS):
        rng = random.Random(1000 + idx)
        prices = _generate_price_series(price, rng)
        pid = prod_model.create(
            name=name,
            category_id=cat_ids[cat_name],
            brand=brand,
            composition=composition,
            allergens=allergens,
            additives=additives,
            images=images,
            current_price=prices[-1],
        )
        for offset, point_price in enumerate(prices):
            point_date = now - timedelta(days=HISTORY_DAYS - offset)
            price_model.add(
                pid,
                point_price,
                rng.choice(STORES),
                date=point_date,
            )
        print(
            f"[SEED] Товар: {name} → {pid} "
            f"(история цен: {len(prices)} точек)"
        )

    print(
        f"\n✅ Готово: {len(cat_ids)} категорий, "
        f"{len(PRODUCTS)} товаров, "
        f"точек истории цен: {len(PRODUCTS) * (HISTORY_DAYS + 1)}."
    )


if __name__ == "__main__":
    seed()
