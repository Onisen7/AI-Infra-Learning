"""Compare whole-batch admission with a teaching continuous scheduler."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    name: str
    arrival: int
    tokens: int


def timeline(jobs: list[Job], slots: int, *, continuous: bool):
    if slots < 1 or any(job.arrival < 0 or job.tokens < 1 for job in jobs):
        raise ValueError("positive slot/token counts and nonnegative arrivals required")
    if len({job.name for job in jobs}) != len(jobs):
        raise ValueError("job names must be unique")
    future = deque(sorted(jobs, key=lambda job: job.arrival))
    ready = deque()
    active: dict[str, int] = {}
    start: dict[str, int] = {}
    finish: dict[str, int] = {}
    tick = 0
    while future or ready or active:
        if not ready and not active and future:
            tick = max(tick, future[0].arrival)
        while future and future[0].arrival <= tick:
            ready.append(future.popleft())
        if continuous or not active:
            while ready and len(active) < slots:
                job = ready.popleft()
                start[job.name] = tick
                active[job.name] = job.tokens
        for name in tuple(active):
            active[name] -= 1
            if active[name] == 0:
                finish[name] = tick + 1
                del active[name]
        tick += 1
    return {job.name: (start[job.name], finish[job.name]) for job in jobs}


if __name__ == "__main__":
    sample = [Job("A", 0, 4), Job("B", 0, 1), Job("C", 1, 2)]
    for continuous in (False, True):
        print("continuous" if continuous else "whole batch", timeline(sample, 2, continuous=continuous))
