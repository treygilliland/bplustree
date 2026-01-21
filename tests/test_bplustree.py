from bplustree import BPlusTree


def test_insert_and_get():
    tree = BPlusTree()
    tree.insert(1, "one")
    tree.insert(2, "two")
    tree.insert(3, "three")

    assert tree.get(1) == "one"
    assert tree.get(2) == "two"
    assert tree.get(3) == "three"
    assert tree.get(4) is None


def test_delete():
    tree = BPlusTree()
    tree.insert(1, "one")
    tree.insert(2, "two")

    assert tree.delete(1) is True
    assert tree.get(1) is None
    assert tree.get(2) == "two"
    assert tree.delete(99) is False


def test_range_scan():
    tree = BPlusTree()
    for i in range(1, 11):
        tree.insert(i, f"value_{i}")

    result = tree.range_scan(3, 7)
    assert result == [(3, "value_3"), (4, "value_4"), (5, "value_5"), (6, "value_6")]

    result = tree.range_scan(1, 11)
    assert len(result) == 10


def test_overwrite():
    tree = BPlusTree()
    tree.insert(1, "original")
    tree.insert(1, "updated", overwrite=True)

    assert tree.get(1) == "updated"

    tree.insert(1, "ignored", overwrite=False)
    assert tree.get(1) == "updated"


def test_contains():
    tree = BPlusTree()
    tree.insert(1, "one")

    assert 1 in tree
    assert 2 not in tree


def test_getitem():
    tree = BPlusTree()
    tree.insert(1, "one")

    assert tree[1] == "one"
    assert tree[2] is None


def test_multiple_levels():
    tree = BPlusTree(order=3)
    for i in range(1, 20):
        tree.insert(i, f"value_{i}")

    for i in range(1, 20):
        assert tree.get(i) == f"value_{i}"

    result = tree.range_scan(5, 15)
    assert len(result) == 10
