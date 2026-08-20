"""pytest coverage for all seven PersistentPriorityQueue operations."""

from __future__ import annotations

from pathlib import Path

import pytest

from module import (
    EmptyQueueError,
    ItemNotFoundError,
    PersistentPriorityQueue,
)


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "queue.json"


@pytest.fixture
def queue(path: Path) -> PersistentPriorityQueue:
    return PersistentPriorityQueue(path)


def test_insert(queue: PersistentPriorityQueue, path: Path) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)

    assert path.exists()
    assert queue.peek().item == "Task B"

    reloaded = PersistentPriorityQueue(path)
    assert reloaded.peek().item == "Task B"
    assert reloaded.peek().priority == 2


def test_extract_min(queue: PersistentPriorityQueue, path: Path) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)
    queue.insert("Task C", 7)

    taken = queue.extract_min()
    assert taken.item == "Task B"
    assert taken.priority == 2

    with pytest.raises(EmptyQueueError):
        PersistentPriorityQueue(path.parent / "empty.json").extract_min()

    # Close the app and open it again: A and C are still on disk.
    restored = PersistentPriorityQueue(path)
    assert restored.extract_min().item == "Task C"
    assert restored.extract_min().item == "Task A"
    assert restored.is_empty()


def test_extract_max(queue: PersistentPriorityQueue) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)
    queue.insert("Task C", 7)

    taken = queue.extract_max()
    assert taken.item == "Task A"
    assert taken.priority == 10
    assert queue.peek().item == "Task B"

    with pytest.raises(EmptyQueueError):
        PersistentPriorityQueue(queue.path.parent / "empty.json").extract_max()


def test_peek(queue: PersistentPriorityQueue) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)

    entry = queue.peek()
    assert entry.item == "Task B"
    assert entry.priority == 2
    assert queue.peek().item == "Task B"

    with pytest.raises(EmptyQueueError):
        PersistentPriorityQueue(queue.path.parent / "empty.json").peek()


def test_update(queue: PersistentPriorityQueue, path: Path) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)
    queue.insert("Task C", 7)

    queue.update("Task A", 1)
    assert queue.peek().item == "Task A"
    assert queue.peek().priority == 1

    with pytest.raises(ItemNotFoundError):
        queue.update("missing", 1)

    restored = PersistentPriorityQueue(path)
    assert restored.peek().item == "Task A"


def test_delete(queue: PersistentPriorityQueue, path: Path) -> None:
    queue.insert("Task A", 10)
    queue.insert("Task B", 2)
    queue.insert("Task C", 7)

    queue.delete("Task B")
    assert queue.peek().item == "Task C"

    with pytest.raises(ItemNotFoundError):
        queue.delete("Task B")

    restored = PersistentPriorityQueue(path)
    assert restored.peek().item == "Task C"
    assert restored.extract_max().item == "Task A"


def test_is_empty(queue: PersistentPriorityQueue) -> None:
    assert queue.is_empty()
    queue.insert("Task A", 10)
    assert not queue.is_empty()
    queue.extract_min()
    assert queue.is_empty()
