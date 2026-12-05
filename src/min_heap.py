"""From-scratch Binary Min-Heap implementation.

Does NOT use heapq, queue.PriorityQueue, or any built-in priority queue library.
Supports O(log N) insert, extract_min, and decrease_key via an item-index map.
"""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class MinHeap(Generic[T]):
    """Array-backed binary min-heap supporting O(log N) decrease_key."""

    def __init__(self) -> None:
        self._keys: list[float] = []
        self._items: list[T] = []
        self._pos: dict[T, int] = {}

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item: T) -> bool:
        return item in self._pos

    def is_empty(self) -> bool:
        """Return True when the heap has no elements."""
        return len(self._items) == 0

    def get_key(self, item: T) -> float:
        """Return the current priority key associated with item."""
        idx = self._pos.get(item)
        if idx is None:
            raise KeyError(f"Item {item!r} is not in the heap.")
        return self._keys[idx]

    def peek(self) -> tuple[T, float]:
        """Return (item, key) of the minimum element without removing it."""
        if not self._items:
            raise IndexError("peek from an empty MinHeap.")
        return self._items[0], self._keys[0]

    def insert(self, item: T, key: float) -> None:
        """Insert item with priority key, or decrease its key if already present."""
        if item in self._pos:
            idx = self._pos[item]
            if key < self._keys[idx]:
                self._keys[idx] = key
                self._sift_up(idx)
            elif key > self._keys[idx]:
                raise ValueError(
                    f"Item {item!r} already in heap with smaller key {self._keys[idx]}."
                )
            return

        idx = len(self._items)
        self._keys.append(key)
        self._items.append(item)
        self._pos[item] = idx
        self._sift_up(idx)

    def decrease_key(self, item: T, new_key: float) -> None:
        """Lower the priority key of an existing item and restore heap order."""
        idx = self._pos.get(item)
        if idx is None:
            raise KeyError(f"Item {item!r} is not in the heap.")
        if new_key > self._keys[idx]:
            raise ValueError(
                f"New key ({new_key}) is larger than current key ({self._keys[idx]})."
            )
        self._keys[idx] = new_key
        self._sift_up(idx)

    def extract_min(self) -> tuple[T, float]:
        """Remove and return (item, key) with the smallest key."""
        if not self._items:
            raise IndexError("extract_min from an empty MinHeap.")

        min_item = self._items[0]
        min_key = self._keys[0]
        del self._pos[min_item]

        last_item = self._items.pop()
        last_key = self._keys.pop()

        if self._items:
            self._items[0] = last_item
            self._keys[0] = last_key
            self._pos[last_item] = 0
            self._sift_down(0)

        return min_item, min_key

    def _sift_up(self, idx: int) -> None:
        """Move element at idx upward until min-heap property holds."""
        keys = self._keys
        items = self._items
        pos = self._pos

        target_key = keys[idx]
        target_item = items[idx]

        while idx > 0:
            parent = (idx - 1) >> 1
            if target_key < keys[parent]:
                parent_item = items[parent]
                keys[idx] = keys[parent]
                items[idx] = parent_item
                pos[parent_item] = idx
                idx = parent
            else:
                break

        keys[idx] = target_key
        items[idx] = target_item
        pos[target_item] = idx

    def _sift_down(self, idx: int) -> None:
        """Move element at idx downward until min-heap property holds."""
        keys = self._keys
        items = self._items
        pos = self._pos
        n = len(keys)

        target_key = keys[idx]
        target_item = items[idx]

        while True:
            left = (idx << 1) + 1
            if left >= n:
                break

            smallest = left
            right = left + 1
            if right < n and keys[right] < keys[left]:
                smallest = right

            if keys[smallest] < target_key:
                child_item = items[smallest]
                keys[idx] = keys[smallest]
                items[idx] = child_item
                pos[child_item] = idx
                idx = smallest
            else:
                break

        keys[idx] = target_key
        items[idx] = target_item
        pos[target_item] = idx
