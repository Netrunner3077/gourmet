import os
import sys

from dotenv import load_dotenv


APP_NAME = "Gourmet"
IS_FROZEN = getattr(sys, "frozen", False)

if IS_FROZEN:
    PROJECT_ROOT = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    USER_DATA_DIR = os.path.join(
        os.environ.get("APPDATA") or os.path.expanduser("~"),
        APP_NAME,
    )
    load_dotenv(os.path.join(os.path.dirname(sys.executable), ".env"))
    load_dotenv()
    IMAGES_DIR = os.path.join(USER_DATA_DIR, "resources", "images")
    PRODUCTS_IMG_DIR = os.path.join(IMAGES_DIR, "products")
    BUNDLED_PRODUCTS_IMG_DIR = os.path.join(
        PROJECT_ROOT, "resources", "images", "products"
    )
    AVATARS_DIR = os.path.join(IMAGES_DIR, "avatars")
    STYLES_DIR = os.path.join(PROJECT_ROOT, "resources", "styles")
else:
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
    USER_DATA_DIR = PROJECT_ROOT
    load_dotenv()
    IMAGES_DIR = os.path.join(PROJECT_ROOT, "resources", "images")
    PRODUCTS_IMG_DIR = os.path.join(IMAGES_DIR, "products")
    BUNDLED_PRODUCTS_IMG_DIR = PRODUCTS_IMG_DIR
    AVATARS_DIR = os.path.join(IMAGES_DIR, "avatars")
    STYLES_DIR = os.path.join(PROJECT_ROOT, "resources", "styles")


class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    DB_NAME = os.getenv("DB_NAME", "gourmet_db")

    COLL_USERS = "users"
    COLL_PRODUCTS = "products"
    COLL_CATEGORIES = "categories"
    COLL_REVIEWS = "reviews"
    COLL_PRICE_HISTORY = "price_history"
    COLL_CARTS = "carts"
    COLL_FAVORITES = "favorites"
