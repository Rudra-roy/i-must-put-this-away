# Build contract (locked 23 Dec 2026)

Every asset is a **named slot**. The engine only knows the file name, size and position below. The student replaces a stand-in by saving their own drawing under the same name. Nothing else changes.

## Look
A journal on cheap paper, in a room drawn in ink, where one colour is slowly getting out. Mixed-media collage of real 1880s-1900s printed matter (public domain) plus engraving-style ink line. Dense hatching, uneven line weight, visible paper. Never smooth vector-clean, never glossy, no gradients, glow, blur or drop shadow.

| Role | Hex |
|---|---|
| Paper / paper shadow | `#E8DFC8` / `#CFC3A6` |
| Ink / graphite / room dark | `#1E1A15` / `#5B554A` / `#2A241C` |
| Pattern yellow / its shade (ONLY for wallpaper and what it takes over) | `#C8B03A` / `#8C7C22` |
| Plaster | `#D9D2C2` |

No pure black or white. The room, furniture and people contain no yellow at all.

## Stage: 1920 x 1080, fixed frame, no camera
Files go in `site/assets/img/` as WebP (quality ~85, alpha where noted). "Full" = a 1920x1080 image drawn at 0,0, so nothing needs a coordinate.

Room layout (px): ceiling line y 0-46. Window, outer frame x 120-480, y 110-575, with **9 vertical iron bars**. Two iron rings in the wall at (590, 330) and (1530, 330). Washstand x 540-700, y 455-715. Iron bed x 850-1480, y 360-770, headboard against the wall, floor brackets on each visible foot. Door x 1590-1860, y 130-735; the gap under it y 735-752. Skirting board y 700-735. Floorboards y 735-1080. Loose flap of wallpaper centred (790, 600), about 90x120. Rubbed line on the wall at y 652-676, full width. The journal covers x 360-1560, y 680-1060, so keep the floor there quiet.

### Draw order, bottom to top
outside, plaster, wallpaper layers, wall marks, room, washstand, bed, figures, light, journal (HTML), takeover, grain.

### Room slots (all Full, all alpha unless marked)
| File | What |
|---|---|
| `outside.webp` (opaque) | garden, hedge and lane as seen through the window; only x 120-480, y 110-575 is ever visible. The lane runs horizontally at about y 470 |
| `room.webp` | ceiling, window frame and its 9 bars, skirting, floor, door (shut). **Fully transparent where the wall is, and between the window bars** |
| `bed.webp`, `washstand.webp` | furniture alone |
| `ink_window.webp`, `ink_rings.webp`, `ink_brackets.webp` | extra-dark re-inking of only that part, faded in over the room |
| `rings.webp` | the two wall rings |
| `door_open.webp` | replaces the door area: door ajar about a hand's width at its LEFT edge, dark gap x 1590-1650 |
| `doorlight.webp` | pale strip of light under the door |
| `light_day.webp`, `light_moon.webp` | window light with bar shadows: day falls on the floor; moon falls on the wall centred x 900 |
| `shadow_bars.webp` | dark bar shadows thrown across the whole wall |
| `mark.webp`, `mark_dark.webp` | the rubbed line: faint, and darkened |
| `flap.webp`, `flap_open.webp` | loose flap lying flat, and lifted (these are wallpaper, so they may be yellow) |
| `patches.webp` | torn patches of bare plaster round the bedhead, x 900-1240, y 200-420, arm height |
| `scraps.webp` | torn wallpaper and notebook pages heaped on the floor, x 480-1500, y 700-860 |
| `rain.webp` | streaks on the window panes only |

### Wallpaper slots (Full)
Source: `assets_src/visual/story/small_maynard_1899_pg1.jpg`, the first book edition's own cover: drooping curls with paired round spots, clean of lettering between about 41% and 85% of its height; it repeats sideways about every 41.5% of its width.
| File | What |
|---|---|
| `wp_base_a/b/c.webp` (opaque) | stage 0. The pattern over the full 1920x1080, three slightly different passes for line boil. Ugly, sickly, flat, clearly yellow, faded and stained. Paired spots present but quiet |
| `wp_second.webp` | a second, fainter, different pattern showing through |
| `wp_eyes_a/b.webp` | stage 1: the pairs of round spots stand out as whites of eyes; `wp_pupils.webp` adds pupils. In pairs near the window (x 480-760) one of each pair sits lower |
| `wp_bars_a/b.webp` | stage 2: **9** heavy uprights made of the pattern's own curls, evenly spaced, centres listed in `site/assets/img/bars.json` as `{"x":[...],"w":N}`, all inside x 490-1580 |
| `wp_fig_back.webp`, `wp_fig_head.webp`, `wp_fig_hands.webp` | stage 3: one large woman behind the bars, x 500-980, y 80-690, stooping. Three separate parts that stack: bent back and skirt; head and loose hair; hands closing on two bars |
| `wp_fig_push.webp` | the same woman pushing forward with both arms |
| `wp_replay_1/2/3.webp` | the faint figure on replay: crouched with back turned (x 500-700, y 430-660); same, head turned to the room (x 700-860); standing behind the bars facing the door (x 1480-1590, y 330-690) |
| `trace_1.webp`, `trace_3.webp` | one graphite pencil line that follows a curl from the door corner leftwards and stops dead: behind the bedpost; at a bar |

### Figure slots (cropped sprites, alpha, solid ink silhouette with hatched paper-cut edge)
| File | Size | What |
|---|---|---|
| `creep.webp` | 12 frames in one row, each 480x300 | the narrator creeping to the RIGHT, long dress, loose hair. From Muybridge 1887 plate 182, dressed. Hands and knees touch y 290. Loops |
| `john_shoes.webp` | 220x60 | two shoes seen in the gap under the door |
| `john_hand.webp` | 520x320 | a man's hand and dark sleeve entering from the RIGHT edge, fingers resting on a door edge to the left |
| `john_coat.webp` | 300x560 | an overcoat hanging, nobody in it |
| `john_shadow.webp` | 620x960 | flat cast shadow of a standing man |
| `jennie_hem.webp` | 260x70 | apron hem and two shoes, for the gap under the door |
| `jennie_door.webp` | 240x600 | apron, skirt and one hand, no head: she stands at the edge of the door |
| `woman_hand.webp` | 260x300 | a woman's hand pressed flat, fingers up |
| `key.webp` | 60x140 | a small iron key |

### Journal and interface slots (alpha)
| File | Size | What |
|---|---|---|
| `page.webp` | 1200x380 | notebook page, torn edges, faint ruled lines 66 px apart from y 74. Text area x 90-1110, y 34-330 must stay light and clean |
| `page_fill_1..5.webp` | 1200x380 | laid over the page: 1 a yellow bloom soaking one corner; 2 plus curls along left and top edges; 3 plus bars down both sides (clear x 190-1010); 4 plus a small creeping figure in the frame; 5 pattern everywhere except a window x 210-990, y 60-320 |
| `corner.webp`, `corner_torn.webp` | 120x120 | bottom-left page corner folded up; the ragged gap left when torn off |
| `oldpage.webp` | 520x300 | an old page, writing too faint to read |
| `tick_1/2/3.webp` | 64x64 | small pen tick |
| `sound_on.webp`, `sound_off.webp` | 80x80 | pencil sketch of a hand bell; the same, crossed out |
| `cursor.png` | 48x48 | pencil, point at (4, 44) |
| `dot_1..8.webp` | 40x40 | pencil dots |
| `strike_1..8.webp` | 320x70 | crossing-out strokes, per `handwriting_glyph_needs.md` section 4 |
| `plaque.webp` | 1100x520 | the title label: a paper cartouche shaped like the one on the 1899 cover, empty in the middle x 130-970, y 90-430 |
| `plaster.webp` | 1920x1080 opaque | bare wall behind the paper (belongs to the room set) |
| `grain.webp` | 512x512 tile | paper fibre |

## Honesty rule for stand-ins
Everything here is either a credited public-domain or CC0 source, or line work generated by a script in `tools/art/`. Never described anywhere as the student's hand-drawn work. The student's own drawings replace the slots.

## Script text is frozen
The `>` lines in `script.md` are being recorded. Do not edit them.
