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
+--+--+--+--+--+--+
|S       |        |
+  +--+  +  +--+  +
|  |     |     |  |
+  +  +--+  +  +  +
|  |        |  |  |
+  +--+--+--+  +  +
|  |           |  |
+  +  +--+  +--+  +
|  |  |        |  |
+  +  +  +--+  +--+
|  |  |     |    E|
+--+--+--+--+--+--+
"""

# One row per maze row, west to east: (name, what you see).
ROOMS = [
    [
        ("The Entry Arch", "Cold air comes in behind you. An old lantern hangs on a hook. It still burns."),
        ("Hall of Boots", "Rows of muddy boots line the walls. None of them are your size."),
        ("The Narrow Bend", "The walls lean close. You must turn your shoulders to pass."),
        ("Chalk Room", "Chalk arrows cover every wall. They point everywhere. They do not help."),
        ("The Quiet Well", "A stone well sits in the middle. You drop a pebble. You never hear it land."),
        ("Owl Corner", "A carved owl watches you from a high shelf. Its eyes are glass."),
    ],
    [
        ("Root Tunnel", "Tree roots hang from the ceiling like ropes. The floor is soft dirt."),
        ("The Broken Loom", "A big wooden loom lies broken. Half a blanket is still on it."),
        ("Map Room", "A map lies on the table. It is blank. Someone erased it."),
        ("The Bell Room", "A bronze bell hangs low. Touching it makes no sound at all."),
        ("Moss Steps", "Green moss covers three old steps. They are slippery."),
        ("Rain Shaft", "Water falls from a hole far above. You hear the sky."),
    ],
    [
        ("The Long Drip", "Water drips somewhere. Drip. Drip. You count, then stop counting."),
        ("Lantern Shelf", "Empty lantern holders line the wall. One hook is missing its lantern."),
        ("Hall of Chairs", "Twelve chairs face a wall. Nobody sits in them."),
        ("The Cracked Mirror", "A tall mirror is cracked down the middle. Your face looks split in two."),
        ("Fern Gallery", "Ferns grow from cracks in the stone. Something green lives here."),
        ("The Low Door", "The doorway is short. You must bend low to move."),
    ],
    [
        ("Old Pantry", "Shelves of empty jars. A faint smell of honey."),
        ("Glass Garden", "Flowers made of glass stand in pots. They ring when you breathe."),
        ("The Echo Hall", "You say hello. The hall says it back, three times, slower each time."),
        ("Crossing of Four Stones", "Four flat stones mark the floor. Each one has a letter: N, S, E, W."),
        ("Candle Gate", "Two tall candles burn on each side of an iron gate. The gate is open."),
        ("The Sleeping Dog", "A stone dog sleeps here. You walk past softly anyway."),
    ],
    [
        ("Cellar of Jars", "Clay jars, sealed with wax. Each has a name you can not read."),
        ("Ink Room", "Ink stains the floor. Small footprints lead in. None lead out."),
        ("The Clock Without Hands", "A big clock ticks on the wall. It has no hands. Time still passes."),
        ("Rope Bridge", "A rope bridge crosses a dark gap. It holds. Barely."),
        ("The Gray Arch", "A gray arch with a word carved on top: ALMOST."),
        ("The Hollow", "A round empty space. The air is still. Nothing here."),
    ],
    [
        ("Coal Corner", "Black coal dust covers everything. Your steps leave marks."),
        ("Dead Letter Room", "Piles of letters. Every one is addressed to someone who never came."),
        ("Spider Loft", "Webs fill the corners. The spiders are gone. The webs stay."),
        ("The Sunken Step", "The floor drops one step lower here. Water sits in the low part."),
        ("The Last Hall", "The air is warm. You hear a soft hum to the east."),
        ("Orla's Study", "A small desk, a chair, and a lantern that never went out. A letter waits on the desk."),
    ],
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
    assert len(ROOMS) == rows and all(len(r) == cols for r in ROOMS), "ROOMS size must match MAP"

    files = {(r, c): slug(ROOMS[r][c][0]) + ".html" for r in range(rows) for c in range(cols)}
    assert len(set(files.values())) == len(files), "room names must be unique"

    shutil.rmtree(ROOMS_DIR, ignore_errors=True)
    ROOMS_DIR.mkdir()
    for (r, c), ways in open_ways.items():
        name, seen = ROOMS[r][c]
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
