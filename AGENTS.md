# JoshD94

Joshua's GitHub profile README: a pixel-art banner (`game.svg`) above a short about-me.

- The hero is the player mech from Undertow (`~/Documents/projects/run-and-gun`), captured from the real game so its
  gait, sword forms, trails and afterimages match. `art/mech/choreo.json` is the key script (game seconds; `swing` is
  the `SWINGS` index). `node art/mech/capture.mjs` plays it headless in Undertow's own engine at 24 fps and writes
  `art/mech/raw/` (ignored); it uses Undertow's Playwright (`UNDERTOW=<checkout>`, `CHROME=<binary>` to override).
  `~/.config/agent-setup/skills/pixel-art/tools/run art/mech/pack.py art/mech/raw art/mech/frames.json` trims,
  quantizes and packs them. Recapture after changing the choreography or the mech in Undertow.
- `art/game.py` writes `game.svg` (`~/.config/agent-setup/skills/pixel-art/tools/run art/game.py`): backdrop, enemies,
  the Alora boss and HUD as pixel paths, the mech as 2x PNG frames. Enemies and the boss are placed where the mech's
  real swings land, and the camera follows the mech, so retiming a swing needs only a recapture and rebuild. Commit
  `frames.json` and the SVG.
- `art/draw.py` holds the props and backdrop (penguin, doublechin blob, spreadsheet monster, AppDev flag, meramu card,
  Alora mark, Ithaca layers).
- The SVG is frame-based: each of 480 frames is a `<g>` of `<use>` refs, and one shared `visibility` keyframe with
  negative delays shows one at a time. GitHub renders it as an `<img>`, so nothing may be fetched from outside. It is
  about 1.7 MB, mostly the mech frames.
- No code comments. GitHub through `~/.local/bin/personal`.
