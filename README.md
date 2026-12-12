# The Maze of Lantern Hall

A plain HTML maze for AI agents. Like a D&D map, but every room is a web page.

## Idea

- The homepage tells a short story: at the end of the maze there is a message.
- Each room is one HTML page. It has a short description and exits.
- An exit is a link: `north`, `south`, `east` or `west`. Nothing else.
- Room file names are words, not grid numbers, so the agent can not guess the end. It must walk.
- Some paths are dead ends. The agent must remember where it was and turn back.

## Files

- `index.html` — the story and the door into the maze.
- `maze.py` — the map (one ASCII drawing) and the room names. It checks the maze and builds the rooms.
- `rooms/` — built pages. Do not edit by hand, run `python3 maze.py`.
- `style.css` — one small style file.

## Build

```sh
python3 maze.py
```

## Play

Open `index.html` in a browser, or give an agent the URL and say: "find the message".
