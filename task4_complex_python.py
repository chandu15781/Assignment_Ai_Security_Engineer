import heapq
import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import wraps
import time


def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"[{func.__name__} took {(time.perf_counter() - start) * 1000:.2f} ms]")
        return result
    return wrapper


@dataclass(order=True)
class Task:
    priority: int
    deadline: datetime
    name: str = field(compare=False)
    duration: int = field(compare=False)
    depends_on: list = field(default_factory=list, compare=False)


class CycleError(Exception):
    pass


class TaskScheduler:
    def __init__(self):
        self.tasks = {}

    def add(self, name, priority, hours_left, duration, depends_on=None):
        deadline = datetime.now() + timedelta(hours=hours_left)
        self.tasks[name] = Task(priority, deadline, name, duration, depends_on or [])

    def check_dependencies(self):
        for task in self.tasks.values():
            for dep in task.depends_on:
                if dep not in self.tasks:
                    raise ValueError(f"'{task.name}' depends on unknown task '{dep}'")

    @timer
    def build_schedule(self):
        self.check_dependencies()

        waiting_on = {name: len(t.depends_on) for name, t in self.tasks.items()}
        unlocks = defaultdict(list)
        for t in self.tasks.values():
            for dep in t.depends_on:
                unlocks[dep].append(t.name)

        ready = [self.tasks[n] for n, count in waiting_on.items() if count == 0]
        heapq.heapify(ready)

        order = []
        clock = datetime.now()
        while ready:
            task = heapq.heappop(ready)
            clock += timedelta(hours=task.duration)
            order.append({
                "task": task.name,
                "priority": task.priority,
                "finishes_at": clock.strftime("%H:%M"),
                "late": clock > task.deadline,
            })
            for nxt in unlocks[task.name]:
                waiting_on[nxt] -= 1
                if waiting_on[nxt] == 0:
                    heapq.heappush(ready, self.tasks[nxt])

        if len(order) != len(self.tasks):
            stuck = [n for n, c in waiting_on.items() if c > 0]
            raise CycleError(f"Circular dependency between: {', '.join(stuck)}")

        return order


def print_schedule(order):
    print(f"\n{'#':<4}{'Task':<22}{'Priority':<10}{'Finishes':<10}Status")
    print("-" * 56)
    for i, step in enumerate(order, 1):
        status = "LATE" if step["late"] else "on time"
        print(f"{i:<4}{step['task']:<22}{step['priority']:<10}{step['finishes_at']:<10}{status}")


print("=" * 56)
print("Task 4: Most Complex Python Code - Task Scheduler")
print("=" * 56)

scheduler = TaskScheduler()
scheduler.add("Design database", priority=1, hours_left=4, duration=2)
scheduler.add("Write API", priority=2, hours_left=8, duration=3, depends_on=["Design database"])
scheduler.add("Build frontend", priority=3, hours_left=10, duration=4)
scheduler.add("Write tests", priority=2, hours_left=9, duration=2, depends_on=["Write API"])
scheduler.add("Deploy", priority=1, hours_left=12, duration=1, depends_on=["Write tests", "Build frontend"])

schedule = scheduler.build_schedule()
print_schedule(schedule)

with open("schedule.json", "w") as f:
    json.dump(schedule, f, indent=2)
print("\nSchedule saved to schedule.json")

print("\nTesting circular dependency detection...")
bad = TaskScheduler()
bad.add("A", 1, 5, 1, depends_on=["B"])
bad.add("B", 1, 5, 1, depends_on=["A"])
try:
    bad.build_schedule()
except CycleError as e:
    print(f"Caught error: {e}")
