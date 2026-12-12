# The Maze of Lantern Hall

A plain HTML maze for AI agents. Like a D&D map, but every room is a web page.

## Idea

- The homepage tells a short story: at the end of the maze there is a message.
- Each room is one HTML page. It has a short description and exits.
- An exit is a link: `north`, `south`, `east` or `west`. Nothing else.
- Room file names are words, not grid numbers, so the agent can not guess the end. It must walk.
- Some paths are dead ends. The agent must remember where it was and turn back.

## Files

- `maze.py` — the map (one ASCII drawing), room names, story and message. It checks the maze is fair (every room reachable, one true path) and builds the pages.
- `index.html`, `rooms/` — built pages. Do not edit by hand, run `python3 maze.py`.
- `walk.py` — walks the built pages like an agent, following only links, and prints the shortest path. Spoiler.
- `style.css` — one small style file.

## Build

```sh
python3 maze.py   # build
python3 walk.py   # check the message is reachable
```

## Play

Open `index.html` in a browser, or give an agent the URL and say: "find the message".
