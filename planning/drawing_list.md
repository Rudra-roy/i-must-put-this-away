# What you can draw

**START HERE: `draw_simple.pdf`.** Five easy sheets: scribbles, two traced hands, easy shapes to go over, and a shadow to fill in. One photo per sheet, put in with `python3 tools/replace.py --sheet photo.jpg 1` (the sheet's number). Everything else on this page is optional and can stay as it is.

**Handwriting: done.** `fonts/Hironfont-Regular.ttf` goes through `python3 tools/make_font.py`, which cleans it, spaces it and makes bold and italic.

**Printable version with pictures: `drawing_storyboard.pdf`.** Its pale tracing pages replace the "draw over a print" notes below.

The game already runs with stand-in pictures. Each drawing you finish replaces one of them, so you can stop after any number of drawings and the game is still complete.

**How to draw:** black ink or a dark pen on plain white paper, about as big as your hand or bigger. Close the outline of a figure all the way round; the inside is filled with paper colour for you. A scan at 300 dpi is best. A phone photo in daylight, taken from straight above, also works.

**How to put it in:** `python3 tools/replace.py photo.jpg NAME`, or just send me the photo. `--undo NAME` brings the stand-in back. **Keep every sheet of paper**, and photograph yourself drawing: that is your proof and your documentary footage.

## Do these first: they change the most

| # | Draw this | NAME | Shape | Seen in |
|---|---|---|---|---|
| 1 | **Your handwriting font.** Fill in the template; letters listed in `handwriting_glyph_needs.md` | save as `site/assets/fonts/hand.woff2` | | every line in the game |
| 2 | John's hand and dark sleeve, coming in from the right, fingers reaching left | `john_hand` | wide, 520 x 320 | chapters 1, 3, 5, 6, and where he falls |
| 3 | A woman's hand pressed flat, fingers up | `woman_hand` | 260 x 300 | chapters 4 and 6 |
| 4 | Crossings-out: 8 different angry strokes, each on its own | `strike_1` to `strike_8` (add `--lines`) | long, 320 x 70 | wherever she crosses a word out |
| 5 | Three pen ticks | `tick_1` to `tick_3` (add `--lines`) | 64 x 64 | after every line |

## Then these: one small drawing each

| Draw this | NAME | Shape |
|---|---|---|
| John's shoes, seen under a door | `john_shoes` | 220 x 60 |
| An overcoat hanging with nobody in it | `john_coat` | 300 x 560 |
| The shadow of a standing man, filled in solid | `john_shadow` | 620 x 960 |
| Jennie from neck to feet at the edge of a door: apron, skirt, one hand | `jennie_door` | 240 x 600 |
| Apron hem and two shoes | `jennie_hem` | 260 x 70 |
| A small iron key | `key` | 60 x 140 |
| A hand bell, and the same bell crossed out | `sound_on`, `sound_off` | 80 x 80 |
| Eight pencil dots | `dot_1` to `dot_8` | 40 x 40 |

## Big ones, if you have an evening for each

| Draw this | NAME | Notes |
|---|---|---|
| The wallpaper | `wp_base_a`, `_b`, `_c` with `--whole` | One sheet in yellow and brown, traced three times so it trembles. The eyes, bars and woman sit exactly on the present pattern, so talk to me first |
| The bed, the washstand | `bed`, `washstand` | They must stand in the same place in the frame. I will give you a print to draw over |
| The room | `room` | Same: draw over a print |
| The woman behind the bars | `wp_fig_back`, `wp_fig_head`, `wp_fig_hands`, `wp_fig_push` | Same: draw over a print |
| The creeping figure, 12 steps | `creep` | Draw over prints of the 1887 photographs. This is the best one to film |

**My suggestion for one sitting:** the font, John's hand, the woman's hand, the crossings-out and the ticks. After those, nearly every screen has something made by you on it.
