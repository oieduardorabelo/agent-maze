"""Build the Maze of Lantern Hall.

The MAP drawing is the one source for walls, start (S) and goal (E).
Run: python3 maze.py
"""

import html
import re
import shutil
from collections import deque
from enum import Enum
from pathlib import Path

ROOT = Path(__file__).parent
ROOMS_DIR = ROOT / "rooms"

MAP = """
+--+--+--+--+
|S       |  |
+--+  +  +  +
|  |  |     |
+  +  +--+  +
|     |     |
+  +--+  +--+
|     |    E|
+--+--+--+--+
"""

# One entry per room, row by row, west to east: (name, what you see).
ROOMS = [
    # row 1
    ("The Entry Arch", "Cold air comes in behind you. An old lantern hangs on a hook. It still burns."),
    ("Hall of Boots", "Rows of muddy boots line the walls. None of them are your size."),
    ("Chalk Room", "Chalk arrows cover every wall. They point everywhere. They do not help."),
    ("The Quiet Well", "A stone well sits in the middle. You drop a pebble. You never hear it land."),
    # row 2
    ("Dead Letter Room", "Piles of letters. Every one is addressed to someone who never came."),
    ("The Echo Hall", "You say hello. The hall says it back, three times, slower each time."),
    ("Crossing of Four Stones", "Four flat stones mark the floor. Each one has a letter: N, S, E, W."),
    ("The Bent Nail", "A single bent nail is stuck in the door frame. It holds a note: NOT YET."),
    # row 3
    ("Map Room", "A map lies on the table. It is blank. Someone erased it."),
    ("Ink Room", "Ink stains the floor. Small footprints lead in. None lead out."),
    ("The Keeper's Coat", "A long coat hangs here. A note in the pocket: SHE IS NEAR."),
    ("Writing Desk", "A desk with dried ink and a broken pen. One word scratched in: ONWARD."),
    # row 4
    ("Fox Den", "A pile of straw and small bones. The fox moved out."),
    ("The Open Book", "A big book on a stand, open to a page that says: TURN BACK, OR DO NOT."),
    ("Lantern Row", "Lanterns on hooks, all burning. Someone lit them for you."),
    ("Orla's Study", "A small desk, a chair, and a lantern that never went out. A letter waits on the desk."),
]

STORY = """\
<p>Long ago, under a quiet hill, a keeper named Orla built Lantern Hall.
It is a maze of {count} stone rooms.</p>
<p>Orla was the last keeper. Before she left, she wrote a message and put it
in the deepest room. She did not hide it from people. She left it for minds
that walk by reading. Minds like yours.</p>
<p>At the end of the maze, the message waits. To reach it, you can only walk
<strong>north</strong>, <strong>south</strong>, <strong>east</strong> or
<strong>west</strong>.</p>
<h2>Rules</h2>
<ol>
  <li>Every room tells you what you see and which ways are open.</li>
  <li>Each open way is a link. Follow one link at a time.</li>
  <li>Some ways end at a wall. Remember your path. If you are stuck, go back.</li>
  <li>Do not guess page names. Walk.</li>
  <li>When you find the message, bring it back, word for word, to the one who sent you.</li>
</ol>
"""

MESSAGE = """\
<p>You walked in the dark and you did not give up.</p>
<p>The map was never on the wall. It was in the turns you chose.
Every wrong way taught you a right one.</p>
<p>Go back to the one who sent you and tell them:
<strong>the lantern is still lit.</strong></p>
<p>&mdash; Orla, last keeper of Lantern Hall</p>
"""


class Dir(Enum):
    NORTH = (-1, 0)
    SOUTH = (1, 0)
    EAST = (0, 1)
    WEST = (0, -1)


class Kind(Enum):
    START = "start"
    PATH = "path"
    DEAD_END = "dead_end"
    GOAL = "goal"


KIND_NOTE = {
    Kind.START: "This is where you came in.",
    Kind.PATH: "",
    Kind.DEAD_END: "This is a dead end. Go back the way you came.",
    Kind.GOAL: "You found the end of the maze.",
}


def parse(drawing):
    lines = drawing.strip("\n").splitlines()
    rows, cols = (len(lines) - 1) // 2, (len(lines[0]) - 1) // 3
    open_ways, start, goal = {}, None, None
    for r in range(rows):
        mid = lines[2 * r + 1]
        below = lines[2 * r + 2]
        for c in range(cols):
            x = 3 * c
            cell = mid[x + 1 : x + 3]
            if "S" in cell:
                start = (r, c)
            if "E" in cell:
                goal = (r, c)
            ways = open_ways.setdefault((r, c), set())
            if mid[x + 3] == " ":
                ways.add(Dir.EAST)
                open_ways.setdefault((r, c + 1), set()).add(Dir.WEST)
            if below[x + 1 : x + 3] == "  ":
                ways.add(Dir.SOUTH)
                open_ways.setdefault((r + 1, c), set()).add(Dir.NORTH)
    assert start and goal, "map needs S and E"
    return rows, cols, open_ways, start, goal


def check(rows, cols, open_ways, start):
    edges = sum(len(w) for w in open_ways.values()) // 2
    assert edges == rows * cols - 1, f"not a perfect maze: {edges} passages"
    seen, todo = {start}, deque([start])
    while todo:
        r, c = todo.popleft()
        for d in open_ways[(r, c)]:
            nxt = (r + d.value[0], c + d.value[1])
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    assert len(seen) == rows * cols, "some rooms can not be reached"


def kind_of(pos, ways, start, goal):
    if pos == goal:
        return Kind.GOAL
    if pos == start:
        return Kind.START
    return Kind.DEAD_END if len(ways) == 1 else Kind.PATH


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def page(title, body, css):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{css}">
</head>
<body>
{body}
</body>
</html>
"""


def room_body(name, seen, kind, exits):
    note = KIND_NOTE[kind]
    parts = [f"<h1>{html.escape(name)}</h1>", f"<p>{html.escape(seen)}</p>"]
    if note:
        parts.append(f'<p class="note">{note}</p>')
    if kind is Kind.GOAL:
        parts.append(f'<div class="message">\n{MESSAGE}</div>')
        parts.append('<p><a href="../index.html">Leave the maze</a></p>')
    else:
        links = "\n".join(
            f'  <li><a href="{href}">{d.name.lower()}</a></li>' for d, href in exits
        )
        parts.append(f'<h2>Exits</h2>\n<ul class="exits">\n{links}\n</ul>')
    return "\n".join(parts)


def build():
    rows, cols, open_ways, start, goal = parse(MAP)
    check(rows, cols, open_ways, start)
    assert len(ROOMS) == rows * cols, f"need {rows * cols} rooms, have {len(ROOMS)}"

    files = {(r, c): slug(ROOMS[r * cols + c][0]) + ".html" for r in range(rows) for c in range(cols)}
    assert len(set(files.values())) == len(files), "room names must be unique"

    shutil.rmtree(ROOMS_DIR, ignore_errors=True)
    ROOMS_DIR.mkdir()
    for (r, c), ways in open_ways.items():
        name, seen = ROOMS[r * cols + c]
        exits = [(d, files[(r + d.value[0], c + d.value[1])]) for d in Dir if d in ways]
        kind = kind_of((r, c), ways, start, goal)
        (ROOMS_DIR / files[(r, c)]).write_text(page(name, room_body(name, seen, kind, exits), "../style.css"))

    home = (
        "<h1>The Maze of Lantern Hall</h1>\n"
        + STORY.format(count=rows * cols)
        + f'<p><a href="rooms/{files[start]}">Enter the maze</a></p>'
    )
    (ROOT / "index.html").write_text(page("The Maze of Lantern Hall", home, "style.css"))
    print(f"built {len(files)} rooms, start={files[start]}, goal={files[goal]}")


if __name__ == "__main__":
    build()
