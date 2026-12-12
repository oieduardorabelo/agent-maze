# The Maze of Lantern Hall

A plain HTML maze for AI agents. Like a D&D map, but every room is a web page.

## Why

To show the agent loop in a way you can watch. An agent can not see the whole map. It only sees one room at a time, so it must loop:

1. **Observe** — read the room: what it sees and which exits are open.
2. **Think** — pick an exit. Remember where it has been. Notice dead ends.
3. **Act** — follow one link.
4. **Repeat** — until it finds the message, then report it back.

Every step is one page load, so the agent's path is easy to follow and easy to check: did it bring back the right words?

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

Live: https://oieduardorabelo.github.io/agent-maze/

Give an agent that URL and say: "find the message". Or open `index.html` locally.

## CI

Every push to `main` builds the maze, fails if built pages are not committed, walks to the message, then deploys to GitHub Pages.
