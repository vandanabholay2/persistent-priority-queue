"""Run: python demo.py"""

from module import PersistentPriorityQueue
import os

if os.path.exists("queue.json"):
    os.remove("queue.json")

q = PersistentPriorityQueue("queue.json")
q.insert("Task A", 10)
q.insert("Task B", 2)
q.insert("Task C", 7)

print("peek()        ->", q.peek().item)
print("extract_min() ->", q.extract_min().item)

print("\n--- restart (reload from queue.json) ---")
q2 = PersistentPriorityQueue("queue.json")
print("peek()        ->", q2.peek().item)
print("extract_min() ->", q2.extract_min().item)
print("extract_min() ->", q2.extract_min().item)
print("is_empty()    ->", q2.is_empty())
