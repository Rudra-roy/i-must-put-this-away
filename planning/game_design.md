# "I Must Put This Away": game and design plan (final, locked 23 December 2026)

Status: **locked.** This is what is being built today. Exact file names, sizes and positions are in `BUILD.md`; the words are in `script.md`; the staging is in `storyboard.md`. Where this file and those three disagree, those three win.

## 0. What "the whole thing" means

Nothing here is optional and nothing has been cut.

- All 6 chapters, 44 beats, 179 narrator lines and 15 John cues, playable from the title screen to the end.
- Every mechanic promised in the abstract: the journal text box; John pulling it away mid-sentence; no way back after chapter 2; writing that breaks up in chapter 3; the wall that moves when the player stops (chapters 4 and 5); the page frame filling with pattern; the interface becoming the wallpaper; the creeping figure circling the screen; a changed second playthrough.
- The narrator's voice and John's voice, with captions. Every line also works with no recording.
- Copyright-free sound for every cue, each one credited.
- A website that holds the game, the process gallery, the credits and a gameplay video.

**What can change after today without touching the code:** the student's own drawings and handwriting font. Each picture is a named file, so saving a drawing under the same name replaces the stand-in.

Inputs from the other agents (written to this folder): `storyboard.md`, `script.md`, `second_playthrough.md`, `john_vo_lines.md`, `handwriting_glyph_needs.md` (story and script), `asset_candidates.md` (visual references, textures, fonts), `audio_candidates.md` and `audio_credits_draft.md` (sound).

Decisions already made by the student: custom web game (no Ren'Py), hosted on GitHub Pages or similar, the narrator and John are both voiced (a friend records the narrator), everything built today, hand-drawn look, own handwriting font.

---

## 1. The film-director lens (from the video-director skill)

It is a film skill, not a game skill, so I took only the parts that carry over to a game that is played once, in real time, by someone who has never seen it.

| Principle | What it means for this game |
|---|---|
| One idea, one turn | The idea: *the player loses the journal the way she does.* The turn is chapter 6, when the interface itself becomes the wallpaper. |
| One constant | The room. One background, never replaced. Only the wallpaper and the UI change, so the player can *see* the change. |
| A quantity with values per beat | Wallpaper stage 0 to 5, and "how much of the screen is pattern" (below). Staged and checkable, unlike a mood word. |
| Hero moment at 60-90% of runtime | Chapter 6 takeover, about the 85% mark. Nothing earlier may spend it: chapter 5 only *teases* it (the frame fills). |
| Silence before the payoff | The last 8 to 10 seconds before the takeover have no ambience at all, then the loudest sound in the game (paper tearing). |
| Reads set the length | A line stays on screen long enough to read once at a normal pace; text never changes while being read except where that *is* the mechanic. |
| Vary the pace | Slow typing in chapters 1-2, then interruptions get faster (intervals shorten), then one long held breath in chapter 4, then acceleration into chapter 6. |
| Cue every reveal | Every wallpaper change is triggered by a story beat or a player action (a click, or waiting). Nothing drifts on its own. |
| One accent, one meaning | The sickly yellow appears **only** where the pattern is. Never on buttons, links or text. When the yellow reaches the UI, that *is* the story. |
| Motion has weight | Anticipation, snap, settle. See section 5. |
| Escape the default | Benchmark outside the visual-novel canon, see below. Banned list in section 9. |
| Tell the truth | Every credit is real and verified. Gilman's story is quoted only where marked, with the source. |

**Dials (DECISION):**
- Clock: *reads* (the player's reading pace) with sound accents. No music grid, so no beat-matched animation.
- Continuity: *one shape, never cut.* There are no scene changes. Chapters change by wallpaper stage and by time-of-day palette shifts on the same room.
- Register: *handmade/playful register applied to a dark subject.* 12 fps "animation on twos" for anything drawn (line boil on the wallpaper and silhouette), smooth 60 fps for UI motion, paper grain overlay. The contrast between jittery drawn things and smooth interface is deliberate: the interface is "supposed" to be calm, and gets drawn on.
- Text policy: *in-world text only.* The journal is the text. No tutorial scene. *REVISED 23 Dec 2026, the student's decision:* short printed hints appear when the player needs them, and a "?" button opens a How to play card (`hint`, `hintClick`, `early`, `help` in `engine.js`; checked by `tools/hinttest.py`).

**Benchmark (DECISION):** two references from outside the visual-novel canon.
1. Lotte Reiniger's cut-out silhouette films. Take: hard-edged silhouettes with jointed-paper movement, which suits John (hand, coat, shadow) and the creeping narrator. Do not take: fairy-tale ornament.
2. Victorian wood-engraved and etched book illustration (Edward Gorey is the nearest modern descendant). Take: dense cross-hatching as a way to show claustrophobia and surface. Do not take: gothic comedy.

How this differs from the precedent named in the plan (*Doki Doki Literature Club!*): it breaks the interface *for horror shock*; this game breaks it *as characterisation*, slowly, and never lies about what is happening.

---

## 2. Architecture (the game runs as a static website)

**DECISION: plain HTML + CSS + a little JavaScript, no framework, no build step beyond an asset script.** Reason: static files on GitHub Pages, nothing to break on the grader's machine, and every effect (mask, blend mode, offset path) is native browser CSS.

```
site/                       <- this folder is what gets hosted
  index.html                landing page: pitch, Play button, gameplay video, credits, process gallery
  play/index.html           the game
  play/game.js              engine: state machine, typer, effects (about 600 lines)
  play/story.json           generated from script.md by tools/build_story.py
  play/style.css
  assets/
    img/ (webp)             room, wallpaper stages, cutouts, textures, UI frames
    audio/ (mp3)            sounds, ambience, vo/ (both voices)
    fonts/ (woff2)          the student's handwriting font
  video/                    gameplay capture, trailer (mp4, h264) with poster frames
  credits.html
tools/
  prep_assets.py            scans -> web assets (see section 7)
  build_story.py            script.md -> story.json
  capture_playthrough.mjs   Playwright scripted playthrough -> frames -> ffmpeg
```

**Rendering layers, bottom to top** (all inside a 1920x1080 stage scaled to fit the window, letterboxed with paper colour):
1. `room`: the one background drawing (canvas or img).
2. `wallpaper`: the pattern tile layer, composited with `mix-blend-mode: multiply` so black-ink-on-white scans need no cutting out. Stage N shows overlays 1..N.
3. `figures`: John's partial cutouts and her silhouette (transparent PNG/WebP).
4. `ui`: the journal text box, a DOM element with real text (so the handwriting font renders, text can be selected, and screen readers can read it).
5. `takeover`: a full-screen layer, masked, that lets the pattern grow *over* the UI in chapters 5 and 6 using CSS `mask-image` and `clip-path`.
6. `grain`: paper grain overlay, constant, low opacity.

**Mechanic implementation (all native):**

| Mechanic | How |
|---|---|
| Journal text box | DOM `div` with a scanned paper texture, text typed out by a timer driven by `performance.now()` |
| John pulls the box away mid-sentence | Typer stops at a `{cut}` marker, box shudders, then slides off by a CSS transform. The sentence is left unfinished and the box returns without it |
| Page-turn corner / no rollback | Chapter 1 has a small dog-eared corner (and left arrow key) that turns back one page. It disappears in chapter 2: that is the "no rollback" moment. After it, no history UI, no back key, and a refresh restarts the chapter from its start |
| Idle creep | Starts counting at the pen tick and resets on any input; the pattern comes up while the player is still and goes back when she writes. Chapters 4 and 5 |
| Frame fills with pattern | The text-box frame image is swapped per chapter (6 variants) |
| Interface becomes wallpaper | The `takeover` layer grows via an animated `mask-image` from the screen edges inward |
| Creeping silhouette | A sprite on a CSS `offset-path` that follows the screen border, 12 fps frame-swapped. The game has almost no menus, so she circles what the player does have on screen: the mute icon, the pen tick, the journal outline and, at the end, the title screen. This is how the abstract's "circling the player's menus" is delivered |
| Second playthrough | `localStorage` key set at the end; read at start |
| Saves | None. A game about losing control has no save slots (this replaces the plan's "stretch" item) |

**Audio:** WebAudio, started by the first click on the title screen (browsers block autoplay). Ambience loops, SFX one-shots, both voices as one short mp3 per line. A mute button, drawn by hand, in a corner.

**Performance budget:** whole site under 40 MB, first load under 12 MB (title screen plus chapter 1, the rest preloaded behind the first chapter). WebP for images, Opus/OGG for audio. Test on a low-end laptop and in a private window.

**Accessibility (kept, not decoration):** a "reduce motion" switch that stops line boil and idle creep, text contrast of at least 7:1, all text is real DOM text, John's spoken lines also appear as captions.

**Hosting (DECISION):** GitHub Pages from `site/` (or `/docs`). The student shares the repo name and enables Pages; the final link is tested in incognito, as the plan's checklist requires. The gameplay video and trailer sit in `site/video/` and are also embedded on the landing page, plus a YouTube unlisted copy as the checklist's fallback.

---

## 3. Visual design

**Look in one line:** a journal written on cheap paper, in a room drawn in ink, where one colour is slowly getting out.

**Palette (DECISION, hue-tinted darks, no pure black or white):**

| Role | Hex | Use |
|---|---|---|
| Paper | `#E8DFC8` | journal, UI, page grain |
| Paper shadow | `#CFC3A6` | edges, creases, text-box shadow |
| Ink | `#1E1A15` | her handwriting, line work |
| Graphite | `#5B554A` | pencil, secondary lines, hatching |
| Room dark | `#2A241C` | night and shadow areas |
| **Accent: the pattern yellow** | `#C8B03A` | **only the wallpaper and what it takes over** |
| Accent shade | `#8C7C22` | wallpaper hatching and stains |

Text on paper: ink `#1E1A15` on `#E8DFC8` is about 12:1, comfortably over the 7:1 floor.

**Time of day, same room:** chapters 1-3 daylight (paper-warm), chapter 4 night (palette shifts toward `#2A241C`, moonlight is a pale `#D8DCCB` wash on the pattern), chapters 5-6 harsh day. Done with a tint layer, not new backgrounds.

**Typography:**
- **Her voice: the student's own handwriting font.** Body size at least 44 px on the 1080 stage, line height 1.4.
- **The world's voice: a printed typeface**, used only for John's captions, the doctor's name on a prescription pad, and the title. *DECISION:* this is the typographic idea of the project. She is handwritten; John and the medical world are *typeset*. When John's voice captions appear, the caption is printed type: the world "typesets" her. In chapter 6 the printed type is torn and overwritten by her hand.
- Placeholder fonts until the student's font is ready: a handwriting face and a printed serif from Google Fonts under the OFL (candidates in `asset_candidates.md`).
- Variants: 2-3 alternate forms for common letters so repeated words do not look stamped (see `handwriting_glyph_needs.md`). Implemented with `font-feature-settings: "calt"` or by cycling alternates in a script.

**Wallpaper, six stages.** The most important asset in the game. Drawn on separate sheets of paper in ink on white; combined by multiply blend.

| Stage | Chapter | Drawing |
|---|---|---|
| 0 | 1 | Plain repeating pattern, ugly but static: scrolls, curls, a sickly yellow wash |
| 1 | 2 | The curls start to read as shapes; small round forms like eyes appear in the repeat |
| 2 | 3 | Vertical bars overlay the pattern |
| 3 | 4 | A woman's figure crouches behind the bars (one figure, large, readable at a glance) |
| 4 | 5 | Many creeping women, smaller, filling the repeat |
| 5 | 6 | Torn and peeling: paper curls from the wall, plaster shows, scraps fall |

Line boil: draw the base pattern 3 times (slightly different each pass, same composition) and cycle them at 8 to 12 fps. This is the cheapest way to make a drawn thing look alive, and it is also evidence that the student drew it by hand.

**Room (one background):** barred window left, iron bed nailed down centre-right, door right (the door is where John appears), a patch of wall by the bed where the paper is rubbed smooth (the "smooch"). Cross-hatched floorboards and ceiling to give weight. Composition leaves the lower third clear for the journal.

**John and Jennie (partial figures):** silhouette cutouts in the Reiniger manner: a hand on the door, a coat sleeve, a shadow across the floor, a pair of shoes under the door. 3 to 4 pieces for John, 1 to 2 for Jennie. Drawn as solid ink silhouettes with a paper-edge outline (cut-out feel).

**The narrator:** never shown until chapter 6. Then a single silhouette, 2 to 3 poses (crouched, crawling, reaching), drawn in the same hand as the wallpaper figure, so the player realises *they are the same drawing*.

**UI:** nothing glossy. A paper text box with a ragged torn edge, a pencil-drawn mute icon, a small ink "continue" mark (a pen tick) that appears when a line is finished. No menus beyond the title screen.

**The player's cursor:** a small pencil point. Hides when John takes the journal.

---

## 4. Sound design (rules, details come from `audio_candidates.md`)

- Sound accents; it does not narrate. Continuous motion is silent unless the sound is the material at work (pencil scratching while she types).
- Ambience under chapters: quiet room tone and a closed window with summer wind. Ambience drops out entirely before the hero moment.
- Every John interruption has the same three-part cue: footsteps approaching, door handle, then the box being yanked (a paper scrape). The player learns it, then two later interruptions deliberately skip the footsteps, so John is already there.
- The loudest sound in the game is the long paper tear at the takeover; the silence before it is the longest silence.
- Music: at most 3 short, quiet loops (piano or music box), none in chapter 4 (the long breath).
- All credits in `audio_credits_draft.md`; CC0 and public-domain items listed with their source anyway.

---

## 5. Motion rules (numbers, not adjectives)

| Motion | Spec |
|---|---|
| Text typing | 28 characters/s default; `{slow}` 12/s; `{frag}` drops 1 in 6 letters, then re-types them |
| Journal pulled away | Anticipation: box shudders 6 px left-right for 160 ms, then slides right 120% of its width in 260 ms ease-in. The cut should feel fast and cruel |
| Journal returns | 700 ms, spring-like settle (one small overshoot, then stops) |
| Idle creep | After 8 s still (10 s in beat 4.5) the pattern comes up over about 5 s; any writing sends it back in under half a second; chapters 4 and 5 |
| Line boil | 8 to 12 fps frame swap, 3 variants |
| Takeover (hero moment) | Mask grows from the edges over 6 s, ease-in-out; text box last to go; her silhouette starts 1.5 s after it begins |
| Wordless moments | At least 4 s with no text or UI, just picture and sound, once per chapter |

---

## 6. Content structure (summary; full detail in `storyboard.md`)

| Ch | Title | Stage | New mechanic | Wordless moment (draft) |
|---|---|---|---|---|
| 1 | Arrival | 0 | Journal box and the first interruption | The room, just ambience, before the first line |
| 2 | The Room | 1 | No rollback | Her pencil hovers; nothing is written |
| 3 | Visitors | 2 | Text slows and fragments, interruptions accelerate | The house goes quiet after the visitors leave |
| 4 | Moonlight | 3 | Idle creep | The long breath: she watches the wall, no UI |
| 5 | Daylight | 4 | Frame fills with pattern | The smooch mark, close up |
| 6 | The Last Day | 5 | Interface becomes the wallpaper | Key thrown, then silence, then the tear |

Epilogue: second playthrough (the faint figure from the first screen, one changed line).

Target total: 15 to 25 minutes, 3,000 to 4,000 words.

---

## 7. What the student draws, and how it becomes a web asset (preliminary, to refine together)

Scan at 300 dpi on a flatbed, black ink on plain white paper. Photograph only if a scanner is not available (flat, daylight, no shadow).

| Asset | Count | Notes | Priority |
|---|---|---|---|
| Wallpaper base repeat | 3 passes (for boil) | Draw a square about 15 cm wide that tiles; I fix the seams digitally | Must |
| Wallpaper stage overlays 1-5 | 5, each on its own sheet | Ink on white, multiplied over the base | Must |
| Room background | 1 | Landscape, 16:9 crop, leave the lower third quiet | Must |
| John silhouettes | 3 to 4 | Hand on door, coat sleeve, shadow, shoes under door | Must |
| Narrator silhouette | 2 to 3 poses | Crouched, crawling, reaching | Must |
| Text-box frame | 1 base + 5 fill stages | Torn paper edge, with the pattern creeping in | Should |
| Handwriting font sheet | 1 to 2 sheets | Calligraphr template, see `handwriting_glyph_needs.md` | Must |
| Title screen drawing | 1 | The wallpaper with a hand, or the key | Should |
| Struck-out and scribbled words | 5 to 10 | Her crossed-out text, used as tiny images | Should |
| Icons: mute, continue tick, pencil cursor | 3 | Small ink sketches | Should |
| Moonlight window variant | 1 | Can be a digital tint, only draw if time allows | Stretch |
| Jennie | 1 to 2 | Apron, hands carrying a tray | Stretch |

**Processing (I build and maintain `tools/prep_assets.py`, using Pillow):** white-to-alpha for silhouettes, seamless tile repair for the wallpaper, levels and warm-tone correction so every scan matches the palette, resize and WebP export, and a size report against the performance budget. The student never needs to cut anything out by hand.

Keep the original paper, the scans and the work-in-progress photos. That is the evidence the work is hand-made, and it is the footage for the documentary.

---

## 8. Production plan: today

| Step | Who | Done when |
|---|---|---|
| Script, staging, recording scripts | done | Lines are frozen because they are being recorded |
| Engine and staging of all 44 beats | me | `tools/playtest.py` passes: first run (she waits), first run (she clicks), second playthrough |
| Stand-in pictures for every slot | me | Every slot in `BUILD.md` has a file, and each beat has been looked at in the running game |
| Sounds cut, levelled and credited | me | `tools/prep_audio.py` reports nothing missing |
| Narrator recorded, one WAV per chapter | the friend | `tools/split_vo.py` finds every line in the chapter |
| John recorded | the student or a friend | same tool |
| Landing page, credits, gameplay video | me | Opens from a plain web server with no errors |
| Put online | **the student** logs in and picks the repository name | The link opens in a private window |
| Drawings and handwriting font | the student, planned together after the build | Files saved over the stand-ins |

## 9. Banned defaults (so it doesn't look machine-made)

No centred title on a gradient. No glow, particles or bouncy easing. No stock UI buttons or default fonts. No generic fade-in for everything. No drop shadows on the text box. No yellow outside the pattern. No game-engine "menu" screens. No pictures from an image generator, ever. Until the student's drawings go in, a slot holds one of two things: a picture made from a credited public-domain source, or a **stand-in drawn by code**. The credits page says which is which, and a stand-in is never described as the student's drawing.

---

## 10. Open items, with the default used until the student says otherwise

| Question | Default in use |
|---|---|
| GitHub account, repository name, public or private | Nothing is uploaded until the student decides |
| Does the instructor accept a browser game? | Assumed yes. The student should confirm; the gameplay video is the fallback |
| Handwriting font tool | Any. The final file replaces `site/assets/fonts/hand.woff2`. Caveat (open licence) stands in |
| Art style | Ink hatching for the room, cut-out silhouettes for people, printed-look yellow only for the wallpaper |
| Name on the credits page | Left blank for the student |

## 11. Where the staging changed this plan

1. The idle timers start when the pen tick appears, not when the line starts, so slow readers are not punished.
2. With "reduce motion" on, the wall changes between still pictures instead of moving.
3. A refresh restarts the current chapter; closing the tab starts again. There are no saves.
4. Text speed is slowed to match the recorded voice when there is one (never more than about twice as slow).
