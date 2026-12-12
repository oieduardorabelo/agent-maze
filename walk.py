"""Walk the built maze like an agent: start at index.html, follow only links.

Prints the shortest path to the message. Run: python3 walk.py
"""

import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).parent
LINK = re.compile(r'<a href="([^"]+)">([^<]+)</a>')
GOAL_TEXT = "the lantern is still lit"


def links(path):
    return [((path.parent / href).resolve(), label) for href, label in LINK.findall(path.read_text())]


def walk():
    start = (ROOT / "index.html").resolve()
    seen, todo = {start: []}, deque([start])
    while todo:
        here = todo.popleft()
        if GOAL_TEXT in here.read_text():
            return seen[here]
        for there, label in links(here):
            assert there.exists(), f"broken link {label} in {here.name}"
            if there not in seen:
                seen[there] = seen[here] + [label]
                todo.append(there)
    raise SystemExit("message not reachable")


if __name__ == "__main__":
    path = walk()
    moves = [step for step in path if step in {"north", "south", "east", "west"}]
    print(f"{len(moves)} moves: {' '.join(moves)}")
