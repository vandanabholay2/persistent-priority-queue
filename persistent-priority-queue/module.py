"""Persistent priority queue: min-heap in memory, JSON file on disk.

Operations: insert, extract_min, extract_max, peek, update, delete, is_empty.

Lower numeric priorities are served first. Equal priorities stay FIFO.
Every mutating operation is written to disk with an atomic file replace.
"""

from __future__ import annotations

import heapq
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class EmptyQueueError(IndexError):
    """Raised when peek, extract_min, or extract_max is used on an empty queue."""


class ItemNotFoundError(KeyError):
    """Raised when update or delete cannot find the item."""


@dataclass(frozen=True)
class QueueEntry:
    """One queued value and the priority it was stored with."""

    priority: float
    item: Any


class PersistentPriorityQueue:
    """Min-heap priority queue that reloads from a JSON file on start."""

    def __init__(self, path: str | os.PathLike[str] = "queue.json") -> None:
        self.path = Path(path)
        self._heap: list[tuple[float, int, Any]] = []
        self._sequence = 0
        self._load()

    def insert(self, item: Any, priority: float) -> None:
        """Add ``item`` with ``priority`` and persist the queue."""
        if not _is_json_serializable(item):
            raise TypeError("Queue items must be JSON-serializable")
        heapq.heappush(self._heap, (float(priority), self._sequence, item))
        self._sequence += 1
        self._save()

    def extract_min(self) -> QueueEntry:
        """Remove and return the item with the smallest priority number."""
        if not self._heap:
            raise EmptyQueueError("extract_min from empty priority queue")
        priority, _sequence, item = heapq.heappop(self._heap)
        self._save()
        return QueueEntry(priority=priority, item=item)

    def extract_max(self) -> QueueEntry:
        """Remove and return the item with the largest priority number."""
        if not self._heap:
            raise EmptyQueueError("extract_max from empty priority queue")
        max_index = max(
            range(len(self._heap)),
            key=lambda index: (self._heap[index][0], self._heap[index][1]),
        )
        return self._pop_at(max_index)

    def peek(self) -> QueueEntry:
        """Return the min item without removing it."""
        if not self._heap:
            raise EmptyQueueError("peek from empty priority queue")
        priority, _sequence, item = self._heap[0]
        return QueueEntry(priority=priority, item=item)

    def update(self, item: Any, new_priority: float) -> None:
        """Change the priority of the first matching ``item`` and persist."""
        index = self._index_of(item)
        _priority, sequence, value = self._heap[index]
        self._heap[index] = (float(new_priority), sequence, value)
        heapq.heapify(self._heap)
        self._save()

    def delete(self, item: Any) -> None:
        """Remove the first matching ``item`` and persist."""
        self._pop_at(self._index_of(item))

    def is_empty(self) -> bool:
        """Return True when the queue has no items."""
        return not self._heap

    def _index_of(self, item: Any) -> int:
        for index, (_priority, _sequence, value) in enumerate(self._heap):
            if value == item:
                return index
        raise ItemNotFoundError(item)

    def _pop_at(self, index: int) -> QueueEntry:
        priority, _sequence, item = self._heap[index]
        last = self._heap.pop()
        if index < len(self._heap):
            self._heap[index] = last
            heapq.heapify(self._heap)
        self._save()
        return QueueEntry(priority=priority, item=item)

    def _load(self) -> None:
        if not self.path.exists():
            return
        with self.path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        self._sequence = int(payload.get("sequence", 0))
        self._heap = [
            (float(row["priority"]), int(row["sequence"]), row["item"])
            for row in payload.get("items", [])
        ]
        heapq.heapify(self._heap)

    def _save(self) -> None:
        payload = {
            "sequence": self._sequence,
            "items": [
                {"priority": priority, "sequence": sequence, "item": item}
                for priority, sequence, item in self._heap
            ],
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.path.with_name(self.path.name + ".tmp")
        with tmp_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
            handle.write("\n")
        os.replace(tmp_path, self.path)


def _is_json_serializable(value: Any) -> bool:
    try:
        json.dumps(value)
    except (TypeError, ValueError):
        return False
    return True
