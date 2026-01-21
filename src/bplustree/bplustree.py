"""
B+ Tree Implementation

A B+ tree is a self-balancing tree optimized for range queries and sequential access.
All values are stored in leaves, which are linked as siblings for fast scanning.

Invariants:
    1. Balanced: all leaves at same depth
    2. Node capacity: max (order-1) keys per node, split at order
    3. Min fill: internal nodes (except root) have at least ⌈order/2⌉ children
    4. Key-child relationship: internal node with k keys has k+1 children
    5. Sorted: keys sorted within nodes and globally across tree
    6. Leaf linkage: leaves form linked list via next pointers
    7. Search property: children[i] contains keys in range [keys[i-1], keys[i])

Key operations:
    - Search: O(log n)
    - Insert: O(log n)
    - Delete: O(log n)
    - Range scan: O(log n + k) where k is number of results

Leaf vs internal node behavior:
    - Split: leaves copy-up first key of right sibling; internals push-up middle key
    - Merge: leaves concatenate; internals pull-down separator from parent
    - Borrow: leaves transfer directly; internals rotate through parent

Duplicates: Unique only, can specify overwrite or not on insert.

Simplifications:
    - Keys are ints, values are strings
    - Default order is 3 (max 2 keys per node)
"""

from __future__ import annotations  # needed to use Node in function decls


class Node:
    """
    A node in the B+ tree.

    Leaf nodes store key-value pairs and link to siblings for sequential access.
    Internal nodes store keys as routing guides with child pointers.

    Attributes:
        order: max keys + 1 (node splits when len(keys) >= order)
        is_leaf: True if node stores values, False if node stores children
        parent: parent node (None for root)
        next: next leaf sibling (leaves only, for range scans)
        keys: sorted list of keys
        values: corresponding values (leaves only)
        children: child node pointers (internals only), len = len(keys) + 1
    """

    def __init__(
        self,
        order: int = 3,
        is_leaf: bool = False,
        parent: Node | None = None,
        prev: Node | None = None,
        next: Node | None = None,
    ) -> None:
        self.order = order
        self.is_leaf = is_leaf

        self.parent = parent
        self.next = next

        self.keys: list[int] = []
        self.values: list[str] = []  # children of leaf nodes
        self.children: list[Node] = []  # children of internal nodes

    def is_full(self) -> bool:
        """If node is full, it violates the invariant and we need to balance."""
        return len(self.keys) >= self.order

    def is_underflow(self) -> bool:
        return len(self.keys) < (self.order + 1) // 2 - 1


class BPlusTree:
    """
    B+ tree with insert, delete, search, and range scan operations.

    Attributes:
        order: branching factor (default 3)
        root: root node of the tree

    Example:
        tree = BPlusTree(order=3)
        tree.insert(1, "one")
        tree.insert(2, "two")
        tree.get(1)              # "one"
        tree.range_scan(1, 10)   # [(1, "one"), (2, "two")]
        tree.delete(1)           # True
    """

    def __init__(self, order=3) -> None:
        self.order = order
        self.root = Node(order, is_leaf=True)

    def get(self, key):
        """Returns the value for the key.
        Finds the leaf that could hold the key and sequentially scans it for a matching key.
        """
        node = self._find_leaf(key)
        for i, k in enumerate(node.keys):
            if k == key:
                return node.values[i]
        return None

    def insert(self, key: int, value: str, overwrite=True) -> bool:
        """Inserts a key-value pair.
        Finds the leaf that could hold it and attempt to insert it in sorted order.
        If there is no room, we need to split this node."""
        leaf = self._find_leaf(key)

        # if key already exists, just overwrite it
        for i, k in enumerate(leaf.keys):
            if k == key:
                if overwrite:
                    leaf.values[i] = value
                    return True
                return False

        # insert into leaf, splitting if we fill it up
        i = 0
        while i < len(leaf.keys) and key >= leaf.keys[i]:
            i += 1
        leaf.keys.insert(i, key)
        leaf.values.insert(i, value)

        if leaf.is_full():
            self._split_leaf(leaf)

        return True

    def delete(self, key: int) -> bool:
        leaf = self._find_leaf(key)

        # find the index of the key in the leaf, returning if it DNE
        try:
            i = leaf.keys.index(key)
        except ValueError:
            return False

        leaf.keys.pop(i)
        leaf.values.pop(i)

        # if we are not root and underful, rebalance
        if leaf.parent is not None and leaf.is_underflow():
            self._rebalance_leaf(leaf)

        return True

    def range_scan(self, start, end) -> list[tuple[int, str]]:
        """Returns all items in range [start, end).
        Finds the smallest leaf in the range, then collects all keys that are in the range.
        Uses sibling pointers to scan the list sequentially."""
        node = self._find_leaf(start)

        result: list[tuple[int, str]] = []
        # search node until we find a key greater than or move on to sibling
        # collecting nodes within range along the way
        while node:
            for i, k in enumerate(node.keys):
                if k >= end:
                    return result
                if k >= start:
                    result.append((k, node.values[i]))

            node = node.next

        return result

    def __contains__(self, key):
        return self.get(key) is not None

    def __getitem__(self, key):
        return self.get(key)

    def __str__(self) -> str:
        def get_levels(root):
            from collections import deque

            levels = []
            queue = deque([(root, 0)])
            while queue:
                node, depth = queue.popleft()
                if depth >= len(levels):
                    levels.append([])
                levels[depth].append(node.keys[:])
                if not node.is_leaf:
                    for child in node.children:
                        queue.append((child, depth + 1))
            return levels

        levels = get_levels(self.root)
        max_width = len(str(levels[-1])) if levels else 0

        lines = []
        for i, level in enumerate(levels):
            nodes_str = "  ".join(f"[{'|'.join(map(str, keys))}]" for keys in level)
            padding = " " * ((max_width - len(nodes_str)) // 2)
            lines.append(f"{padding}{nodes_str}")

        return "\n".join(lines)

    def _find_leaf(self, key: int) -> Node:
        # iterative dfs on tree using ranges until we find the node
        node = self.root
        while not node.is_leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        return node

    def _find_leaf_rec(self, key: int) -> Node:
        # recursive dfs on tree until we find the node
        def dfs(node: Node, key: int) -> Node:
            if node.is_leaf:
                return node

            # scan node sequentially, treating it's value as ranges
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1

            # return the dfs on the last node that can possibly hold the range
            node = node.children[i]
            return dfs(node, key)

        return dfs(self.root, key)

    def _split_leaf(self, leaf: Node) -> None:
        # Split point: first key of right half
        mid = len(leaf.keys) // 2

        # Create new right sibling
        right = Node(self.order, is_leaf=True)
        right.keys = leaf.keys[mid:]
        right.values = leaf.values[mid:]

        # Truncate left node
        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]

        # Maintain leaf linked list
        right.next = leaf.next
        leaf.next = right

        # Key to promote: first key of right node (copy-up for leaves)
        promoted_key = right.keys[0]

        # Insert into parent
        self._insert_into_parent(leaf, promoted_key, right)

    def _insert_into_parent(self, left: Node, key: int, right: Node) -> None:
        # If left (original) is root, create new root
        if left.parent is None:
            new_root = Node(self.order, is_leaf=False)
            new_root.keys = [key]
            new_root.children = [left, right]
            left.parent = new_root
            right.parent = new_root
            self.root = new_root
            return

        # Set right parent and insert key
        parent = left.parent
        right.parent = parent
        i = 0
        while i < len(parent.keys) and key > parent.keys[i]:
            i += 1
        parent.keys.insert(i, key)
        parent.children.insert(i + 1, right)

        # If parent is now full, split it recursively
        if parent.is_full():
            self._split_internal(parent)

    def _split_internal(self, node: Node) -> None:
        # Split point: middle key gets pushed up
        mid = len(node.keys) // 2

        # Create new right sibling
        right = Node(self.order, is_leaf=False)

        # Key that gets pushed up to parent
        promoted_key = node.keys[mid]

        # Split keys and children
        right.keys = node.keys[mid + 1 :]
        right.children = node.children[mid + 1 :]

        node.keys = node.keys[:mid]
        node.children = node.children[: mid + 1]

        # Update parent pointers for moved children
        for child in right.children:
            child.parent = right

        # Insert into parent
        self._insert_into_parent(node, promoted_key, right)

    def _get_siblings(self, node: Node) -> tuple[Node | None, Node | None, int]:
        """Returns (left, right, index in parent)"""
        parent = node.parent
        i = parent.children.index(node)
        left = parent.children[i - 1] if i > 0 else None
        right = parent.children[i + 1] if i < len(parent.children) - 1 else None
        return left, right, i

    def _rebalance_leaf(self, leaf: Node) -> None:
        left, right, i = self._get_siblings(leaf)
        parent = leaf.parent

        # Try taking left's last key
        if left and len(left.keys) > (self.order + 1) // 2 - 1:
            leaf.keys.insert(0, left.keys.pop())
            leaf.values.insert(0, left.values.pop())
            # update parent's key to use leaf's first key
            parent.keys[i - 1] = leaf.keys[0]
            return

        # Try taking right's first key
        if right and len(right.keys) > (self.order + 1) // 2 - 1:
            leaf.keys.append(right.keys.pop(0))
            leaf.values.append(right.values.pop())
            # update parent's key to use right's first key
            parent.keys[i] = right.keys[0]
            return

        # Otherwise, we need to merge, perferably with left
        self._merge_leaves(left, leaf, i - 1) if left else self._merge_leaves(
            leaf, right, i
        )

    def _merge_leaves(self, left: Node, right: Node, parent_key_idx: int) -> None:
        "Merge right into left, removing separate from parent."
        parent = left.parent

        # move over all keys from right to left
        left.keys.extend(right.keys)
        left.values.extend(right.values)

        # update linked list
        left.next = right.next

        # remove separator key and right child from parent
        parent.keys.pop(parent_key_idx)
        parent.children.pop(parent_key_idx + 1)

        # rebalance parent if needed
        if parent == self.root:
            if len(parent.keys) == 0:
                self.root = left
                left.parent = None
        elif parent.is_underflow():
            self._rebalance_internal(parent)

    def _rebalance_internal(self, node: Node) -> None:
        left, right, i = self._get_siblings(node)
        parent = node.parent

        # try taking from left sibling
        if left and len(left.keys) > (self.order + 1) // 2 + 1:
            # Rotate: left's last key -> parent, parent's key -> node's front
            node.keys.insert(0, parent.keys[i - 1])
            parent.keys[i - 1] = left.keys.pop()
            # Move left's last child to node's front
            child = left.children.pop()
            child.parent = node
            node.children.insert(0, child)
            return

        # try borrowing from right sibling
        if right and len(right.keys) > (self.order + 1) // 2 - 1:
            # rotate right's first key up to parent parent's key to node's end
            node.keys.append(parent.keys[i])
            parent.keys[i] = right.keys.pop(0)
            # move rightt's first child to node's end
            child = right.children.pop(0)
            child.parent = node
            node.children.append(child)
            return

        self._merge_internal(left, node, i - 1) if left else self._merge_internal(
            node, right, i
        )

    def _merge_internal(self, left: Node, right: Node, parent_key_idx: int) -> None:
        """Merge right into left, pulling down separator from parent."""
        parent = left.parent

        # copy separator from parent
        left.keys.append(parent.keys[parent_key_idx])

        # move all keys and children from right to left
        left.keys.extend(right.keys)
        for child in right.children:
            child.parent = left
        left.children.extend(right.children)

        # remove separator and right child from parent
        parent.keys.pop(parent_key_idx)
        parent.children.pop(parent_key_idx + 1)

        # rebalance parent if needed
        if parent == self.root:
            if len(parent.keys) == 0:
                self.root = left
                left.parent = None
        elif parent.is_underflow():
            self._rebalance_internal(parent)
