# bplustree

Toy implementation of an in-memory B+ tree.

Uses invariants to insert/delete and rebalance moving up the tree. 
Only supports int keys and str values currently.

## Local Installation (with uv)

```bash
uv sync
```

## Usage

```python
from bplustree import BPlusTree

tree = BPlusTree(order=3)  # order is branching factor (default 3)

# Insert
tree.insert(1, "one")
tree.insert(2, "two")

# Get
value = tree.get(1)  # "one"
value = tree[1]      # also works

# Check existence
if 1 in tree:
    print("Key exists")

# Range scan [start, end)
results = tree.range_scan(1, 10)  # [(1, "one"), (2, "two")]

# Delete
tree.delete(1)  # returns True if deleted, False if not found

# Print
print(tree)
```

## API

- `insert(key: int, value: str, overwrite: bool = True) -> bool` - Insert key-value pair
- `get(key: int) -> str | None` - Get value by key
- `delete(key: int) -> bool` - Delete key, returns True if found
- `range_scan(start: int, end: int) -> list[tuple[int, str]]` - Get all items in [start, end)
- `__contains__(key: int) -> bool` - Check if key exists
- `__getitem__(key: int) -> str | None` - Get value using `tree[key]` syntax

## Running Tests

```bash
uv run pytest
```

## Running the Demo

```bash
uv run python demo.py
```
