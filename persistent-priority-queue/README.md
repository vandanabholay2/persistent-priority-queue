# Persistent Priority Queue

Python min-heap priority queue with JSON file persistence.

Lower numbers are higher priority. After the process exits, remaining items are still on disk.

## What this project demonstrates

| Piece | Choice |
| --- | --- |
| Data structure | Min-heap (`heapq`) |
| Persistence | JSON file |
| Language | Python |
| Testing | pytest |

## The seven operations

| Operation | What it does |
| --- | --- |
| `insert(item, priority)` | Add an item and save the queue |
| `extract_min()` | Remove and return the smallest priority number |
| `extract_max()` | Remove and return the largest priority number |
| `peek()` | Look at the min item without removing it |
| `update(item, new_priority)` | Change one item's priority |
| `delete(item)` | Remove a specific item |
| `is_empty()` | True when nothing is queued |

`insert`, `extract_min`, `extract_max`, `update`, and `delete` all persist automatically. Opening a new `PersistentPriorityQueue(path)` loads the same file.

## Example use case: task scheduler

```python
from module import PersistentPriorityQueue

q = PersistentPriorityQueue("queue.json")
q.insert("Task A", 10)
q.insert("Task B", 2)
q.insert("Task C", 7)

q.extract_min()   # Task B — lowest number, so it runs first
```

Close the application and start it again:

```python
q = PersistentPriorityQueue("queue.json")
q.peek()          # Task C is still there
# Task A is still there too
```

Task B is gone because it was extracted. Task A and Task C were written to `queue.json`, so they survive the restart.

## Setup

Python 3.10 or newer.

```bash
cd persistent-priority-queue
pip install pytest
pytest test_module.py
```

The queue itself uses only the standard library (`heapq`, `json`). pytest is only for tests.

## Design

Each heap node is `(priority, sequence, item)`:

- `heapq` keeps the smallest priority at the root
- `sequence` keeps equal priorities FIFO and avoids comparing JSON objects with each other
- Saves go to a `.tmp` file, then `os.replace` swaps it in so a crash cannot leave a half-written store

Example file after inserting A/B/C and extracting B:

```json
{
  "sequence": 3,
  "items": [
    {"priority": 7.0, "sequence": 2, "item": "Task C"},
    {"priority": 10.0, "sequence": 0, "item": "Task A"}
  ]
}
```

## Complexity

n is the number of items. Persisting copies the whole heap, so a disk write is O(n).

| Operation | Heap | Persist |
| --- | --- | --- |
| `insert` | O(log n) | O(n) |
| `extract_min` | O(log n) | O(n) |
| `extract_max` | O(n) | O(n) |
| `peek` | O(1) | none |
| `update` | O(n) | O(n) |
| `delete` | O(n) | O(n) |
| `is_empty` | O(1) | none |
| load on start | O(n) | — |

Memory and disk space are both O(n).

`extract_max`, `update`, and `delete` scan the heap because a binary min-heap does not index items or track the maximum in O(1).

## Use cases

- **Task scheduler** — run the most urgent job first; keep the backlog if the worker dies
- **Support tickets / triage** — raise or lower urgency with `update`, cancel with `delete`
- **Print / CPU queues** — ready list stored on disk between runs
- **Event simulation** — next event is at the root; pause and resume from JSON
