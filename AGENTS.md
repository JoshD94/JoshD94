# JoshD94

Joshua's GitHub profile README: a pixel-art banner (`game.svg`) above a short about-me.

- Build everything with `art/build` (needs the Undertow checkout at `~/Documents/projects/run-and-gun`, or
  `UNDERTOW=<checkout>`; `CHROME=<binary>` overrides Playwright's browser). Commit `art/mech/frames.json` and `game.svg`.
- The fight is simulated in Undertow's own engine. `art/mech/choreo.py` is the script in banner seconds (`swing` uses
  the `SWINGS` index; `near` fires when the hero is within `d` px of a target; `slow` is game seconds per banner
  second, slower in the boss fight). `art/mech/page.js` adds the room, the guard pose (sword held forward), ALORA (a
  recoloured rival `Mech` driven by scripted inputs, black/white then red in phase 2), the Warden-style finisher
  (`charge`, then a `pass` that severs ALORA's sword arm when the hero crosses it; ALORA then kneels and topples),
  the doublechin blobs and the meramu penguin (an `Enemy` subclass drawn from `art/mech/sprites/`) and the text
  sprites in Undertow's font. `capture.mjs` writes
  `art/mech/raw/` (ignored); `pack.py` trims and packs it with the event log into `frames.json`.
- `art/sprites.py` draws the props (doublechin blobs, meramu penguin, Cornell medal, research paper, hackathon
  trophy, hearts) and the Ithaca backdrop
  (sky, McGraw Tower skyline, trees, ground) at the same density as the mech: 1 pixel is half a game pixel.
- `art/game.py` writes `game.svg`: viewBox 440x144, everything as PNG `<image>` defs placed by `<use>`, camera,
  parallax, pickups, labels, move names (shown at the hit), HUD and the finisher's zoom and letterbox from the
  event log. Each of 768 frames is a `<g>`; one shared `visibility`
  keyframe with negative delays shows one at a time. GitHub renders it as an `<img>`, so nothing may be fetched from
  outside. It is about 3.5 MB, mostly the action frames.
- No code comments. GitHub through `~/.local/bin/personal`.
