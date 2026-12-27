from PIL import Image

import utils.image_utils as image_utils


def _make_png(path):
    Image.new("RGB", (40, 30), (120, 180, 200)).save(path, "PNG")


def test_save_avatar_returns_relative_name(tmp_path, monkeypatch):
    monkeypatch.setattr(image_utils, "AVATARS_DIR", str(tmp_path))
    src = tmp_path / "source.png"
    _make_png(src)
    filename = image_utils.save_avatar("user123", str(src))
    assert filename == "user123.png"
    dest = tmp_path / filename
    assert dest.exists()
    with Image.open(dest) as img:
        assert img.size == (400, 400)


def test_save_avatar_missing_source(tmp_path, monkeypatch):
    monkeypatch.setattr(image_utils, "AVATARS_DIR", str(tmp_path))
    assert image_utils.save_avatar("u", str(tmp_path / "nope.png")) is None


def test_avatar_path_resolution(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(image_utils, "AVATARS_DIR", str(tmp_path))
    src = tmp_path / "source.png"
    _make_png(src)
    filename = image_utils.save_avatar("u1", str(src))
    assert image_utils.resolve_avatar_path(filename) == str(tmp_path / filename)
    assert image_utils.get_avatar_path(filename, 60) is not None
    legacy_absolute = str(tmp_path / "missing" / filename)
    assert image_utils.get_avatar_path(legacy_absolute, 60) is not None
    assert image_utils.get_avatar_path("", 60) is None
    assert image_utils.resolve_avatar_path(None) is None


def test_placeholder_avatar(qapp):
    pix = image_utils.make_placeholder_avatar("a", 40)
    assert not pix.isNull()
    assert pix.width() == 40


def test_resolve_product_image(tmp_path, monkeypatch):
    products = tmp_path / "products"
    bundled = tmp_path / "bundled"
    products.mkdir()
    bundled.mkdir()
    (bundled / "milk.jpg").write_bytes(b"x")
    monkeypatch.setattr(image_utils, "PRODUCTS_IMG_DIR", str(products))
    monkeypatch.setattr(image_utils, "BUNDLED_PRODUCTS_IMG_DIR", str(bundled))
    assert image_utils.resolve_product_image("milk.jpg") == str(bundled / "milk.jpg")
    (products / "milk.jpg").write_bytes(b"x")
    assert image_utils.resolve_product_image("milk.jpg") == str(products / "milk.jpg")
    assert image_utils.resolve_product_image("none.jpg") is None
    assert image_utils.resolve_product_image(None) is None
