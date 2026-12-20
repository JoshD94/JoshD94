# JoshD94

Joshua's GitHub profile README: a pixel-art banner (`game.svg`) above a short about-me.

- `art/game.py` writes `game.svg`: `~/.config/agent-setup/skills/pixel-art/tools/run art/game.py`. Commit the SVG.
- `art/draw.py` holds the props and backdrop (penguin, doublechin blob, spreadsheet monster, AppDev flag, meramu card,
  Alora mark, Ithaca layers). `game.py` draws the hero, sword trails and the Alora boss.
- The sword forms (`SWINGS`, `KEYS`, `seg`) are ported from Undertow (`~/Documents/projects/run-and-gun/js/bending.js`).
  Keep them in step if that game's forms change.
- The SVG is frame-based: Python simulates the 20 s loop at 24 fps, each frame is a `<g>` of `<use>` refs to deduped
  sprites, and one shared `visibility` keyframe with negative delays shows one frame at a time. GitHub renders it as an
  `<img>`, so nothing may be fetched from outside. Keep it near 1 MB (pose values are rounded so sprites dedupe).
- No code comments. GitHub through `~/.local/bin/personal`.
