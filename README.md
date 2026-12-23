# I Must Put This Away

A playable adaptation of Charlotte Perkins Gilman's "The Yellow Wall-Paper" (1892). Plain HTML, CSS and JavaScript; no build step.

- `site/` is the website: landing page, game (`site/play/`), credits, video.
- Run it: `python3 -m http.server -d site` and open the address it prints.
- `?ch=4` starts at a chapter. `?calm=1` turns the movement off.

| To do this | Run |
|---|---|
| Test the whole game | `python3 tools/playtest.py` |
| Cut a voice recording into lines | Narrator: `tools/vo_pieces.py`, `tools/vo_cut.py`, `tools/vo_edges.py`. John: `tools/john_cut.py`, checked with `tools/john_test.py`. Then `python3 tools/vo_index.py` |
| Put a drawing into the game | `python3 tools/replace.py photo.jpg john_hand` (names in `planning/drawing_list.md`) |
| Rebuild the sounds and their credits | `python3 tools/prep_audio.py`, `python3 tools/make_sound_credits.py` |
| Record the gameplay video | `python3 tools/capture.py` |

Sources and licences for every picture, sound and font are on the credits page.
