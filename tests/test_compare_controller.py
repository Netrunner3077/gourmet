from bson import ObjectId
from controllers.compare_controller import CompareController


def test_toggle_and_limit():
    CompareController.clear()
    ids = [ObjectId() for _ in range(5)]
    for i in range(4):
        ok, _ = CompareController.toggle(ids[i])
        assert ok
        assert CompareController.is_selected(ids[i])
    ok, msg = CompareController.toggle(ids[4])
    assert not ok
    assert "не более 4" in msg
    assert CompareController.count() == 4

    ok, _ = CompareController.toggle(ids[0])
    assert ok
    assert not CompareController.is_selected(ids[0])
    assert CompareController.count() == 3
    assert len(CompareController.get_selected()) == 3


def test_remove_clear():
    CompareController.clear()
    a, b = ObjectId(), ObjectId()
    CompareController.toggle(a)
    CompareController.toggle(b)
    CompareController.remove(a)
    assert not CompareController.is_selected(a)
    assert CompareController.get_selected() == [b]
    CompareController.clear()
    assert CompareController.count() == 0
    CompareController.remove(ObjectId())
