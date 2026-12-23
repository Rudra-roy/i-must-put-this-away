# *The Yellow Wallpaper* as a Ren'Py visual novel: project plan

This plan gives you the structure.

---

## Phase 0: Before you build anything (week 1)

**1. Email the instructor first.** Ask three things:
- Does a Ren'Py game count as an allowed format?
- Does it qualify for the "text-reliant exception"? Your evidence: the text box is the forbidden journal, the interface carries the meaning, and the text is capped (see section 5).
- Which submission format do they prefer: a web build on Drive, a gameplay video on YouTube, or both?

**2. Write the abstract** (350–500 words, on Turnitin). It must cover:
- the text: Gilman, "The Yellow Wall-Paper" (1892)
- the medium: an interactive visual novel built in Ren'Py, with hand-drawn art and sound you find copyright free and open
- the idea and theme: confinement, writing as forbidden, the rest cure, the pattern as a cage
- why this format, in one sentence on how the interface becomes the room
- 1–2 sources (see section 10)

**what is your personal way in?** Maybe postpartum depression, medical gaslighting, being "managed" for your own good, or creative work being forbidden. It goes in the abstract and opens the documentary.

---

## 1. Design pillars: every feature must serve one of these

| Pillar | What it means on screen |
|---|---|
| **The interface is the room** | The text box, menus and screen edges behave like her nursery: barred, watched, slowly papered over |
| **Writing is forbidden** | The journal (the text box) can be taken away at any moment |
| **The pattern grows** | Hand-drawn wallpaper with six stages (0–5), from plain to bars to a figure to creeping |

If you're unsure whether to add a feature, check it against these three. If it serves none of them, cut it.

---

## 2. Chapter map (6 chapters, about 15–25 minutes in total)

The chapters follow the story's journal entries.

| Ch | Story beats | New mechanic introduced | Wallpaper stage |
|---|---|---|---|
| 1. Arrival | The "colonial mansion," John laughs at her, the nursery with barred windows and a bed nailed down | The journal text box. **First "John interruption":** the text box is pulled away mid-sentence | 0: ugly but static |
| 2. The Room | The pattern described, Jennie, being told not to write | **Rollback turned off.** You can't go back. | 1: shapes and "eyes" emerge |
| 3. Visitors | Fourth of July: Mother, Nellie and the children; she's exhausted; the threat of Weir Mitchell | Text speed slows and fragments, and the interruptions become more frequent | 2: bars appear |
| 4. Moonlight | She sees the front pattern move and a woman behind it; John says she's getting better | **Idle creep:** if the player stops clicking, the pattern changes. Rest feeds it. | 3: a figure behind the bars |
| 5. Daylight | The smell, the smooch (rubbed) mark on the wall, women creeping outside, she hides the journal | The text box frame starts filling with the pattern | 4: many creeping women |
| 6. The Last Day | She locks the door, throws away the key, tears the paper; "I've got out at last"; John faints | **The interface becomes the wallpaper.** Her sprite creeps along the edges of the screen, circling your UI. | 5: torn and peeling |

**Epilogue: second playthrough.** It uses Ren'Py's `persistent` data, which survives between playthroughs. From chapter 1 the figure is already faintly in the pattern, and one line changes.
**which line changes.** That choice is your interpretation of the ending.

---

## 3. Mechanics, with Ren'Py pointers

These point you to the right features. AI coding help is allowed with no limits.

| Mechanic | Ren'Py feature to look up | Priority |
|---|---|---|
| Journal-page text box | Customise `screen say(who, what)` in `screens.rpy` with a paper texture you scan | **MVP** |
| John takes the journal | `window hide` plus an ATL transform (slide or snap off); `{nw}` tag to cut the line mid-sentence | **MVP** |
| No going back | `config.rollback_enabled = False` and/or `renpy.block_rollback()` | **MVP** |
| Wallpaper stages | One room background plus overlay layers; look at `layeredimage` or plain stacked `show` statements | **MVP** |
| Text pacing | `{cps=N}` and `{w}` text tags | **MVP** |
| Idle creep | A `timer` inside a screen, which swaps the overlay when the player hasn't clicked for N seconds | Should |
| UI frame fills with pattern | A swappable frame image on the say screen, changed per chapter | Should |
| Creeping around the screen edge | An ATL path along the screen border | Should |
| Second-playthrough memory | `persistent.` variables | Should |
| Save slots "papered over" in chapter 6 | Custom file-slot screen with a pattern overlay | Stretch |
| Handwriting font | Turn **your own handwriting** into a font (e.g. Calligraphr, which is a conversion tool, not AI) | Stretch, but strong evidence that you made it |

**Rule: build the MVP across all 6 chapters before touching any "Should" item.**

---

## 4. Asset list (scoped so one person can finish it)

**Main scope-saver:** the game is first person, so the narrator is never fully shown until chapter 6. John and Jennie appear as partial figures only: a hand on the door, a coat, a shadow, a voice. That cuts your drawing load a lot, and it also works thematically, because John looms rather than appears.

| Asset | Count | Method |
|---|---|---|
| Wallpaper pattern tile | 1 base + 5 overlay stages | Draw on paper with ink or markers, then scan and tile it in Krita or GIMP |
| Room background | 1, reused in every chapter | Hand-drawn, or a photo of a real room that you trace or paint over by hand |
| Window / moonlight variant | 1–2 | A palette change of the room background |
| John (hand, coat, shadow) | 3–4 pieces | Hand-drawn |
| Narrator creeping sprite | 1–2 | Hand-drawn silhouette, chapter 6 only |
| Journal paper texture and UI frames | 3–4 | Real paper, scanned |
| Sound effects | ~10 | Copyright-free, credited in the game: pencil scratch, footsteps, a door, a key, paper tearing, room tone, wind |
| Voice | John's lines, maybe the narrator | You and a friend |
| Music | 1–3 short loops | Your own (even a simple piano piece), or credited free-to-use music.

**the art style.** Ink, watercolour, paper cut-out or photo-traced. Try out 2 or 3 in week 1 on camera, because that is documentary gold.

---

## 5. Writing rules (these keep you inside the text limit)

- **Cap the script at about 3,000–4,000 words.** That's your evidence for the exception.
- **Every chapter needs at least one moment with no text at all,** where only the visuals and sound do the work.
- **Write the lines yourself,** adapting the story rather than copying it. Quote Gilman sparingly at key moments, for example "There comes John…" and "I've got out at last." The story is from 1892 and in the public domain, but credit it in the game anyway.
- Keep earlier drafts. Crossed-out handwritten pages make great B-roll.

---

## 6. Tech setup (day 1)

- Use the latest Ren'Py 8.x, and start a git repo on day 1. Commit often with real messages, because your git log is evidence that you did the work.
- Use OBS to record your coding sessions. You'll speed them up later for timelapses.
- AI coding assistants are allowed with no limits. The Ren'Py documentation and the Lemma Soft forums are also useful.
- Folder layout: `game/images/wallpaper/`, `game/images/john/`, `game/audio/sfx/`, `game/audio/voice/`.

---

## 7. Six-week timeline

| Week | Build | Film for the documentary |
|---|---|---|
| **1** | Instructor email, abstract, reread and annotate the story, chapter map, art-style tests, repo set up, **paper prototype** (act out the text box being taken away using index cards) | You annotating the book, the first sketches, the paper prototype, why you chose this story (on camera) |
| **2** | Draw the wallpaper (all 6 stages), scan the journal UI, draft chapters 1–2, **build a playable chapter 1 with the John interruption working** | Drawing timelapse, scanning, the first time the text box is taken away working |
| **3** | Draft chapters 3–6, room background and overlays, rollback off, idle-creep timer, **collect copyright-free sounds** | Choosing sound effects, script pages, code timelapse |
| **4** | Build chapters 2–5, record voices, **playtest 1** with 2–3 people | Friends playtesting, with their reactions, plus bugs |
| **5** | Chapter 6 finale (interface becomes wallpaper, creeping sprite), persistent second playthrough, fixes from playtest 1, **playtest 2** | Building the finale, before-and-after comparisons |
| **6** | Web and desktop builds, gameplay video capture, **edit the documentary**, record your reflection, submit | Final touches, and your reflection on camera |

**If you only have 3 weeks:** cut the idle creep, the persistent memory and the save-slot effect, cap the script at 2,500 words, and merge weeks 1–2, 3–4 and 5–6.

---

## 8. The 15-minute documentary

| Time | Required section | Content |
|---|---|---|
| 0:00–2:00 | Initial ideation and inspiration | Why Gilman, the moment you noticed "There comes John, and I must put this away," your personal way in |
| 2:00–4:30 | Research, sketching, planning | Annotated pages, the chapter map, art tests, the paper prototype, the instructor email |
| 4:30–10:30 | Execution and production | A montage of drawing, scanning, code timelapses, git log, sound selection, voice recording, bugs |
| 10:30–12:30 | Final touches | Playtest reactions, what you changed because of them, polishing chapter 6 |
| 12:30–15:00 | Reflection: hardest and most rewarding parts | Answered in your own words (prompts below) |

**Reflection prompts** (answer them yourself, honestly):
- What did you cut, and why?
- Which mechanic changed how you understood the story?
- What did the playtesters notice, and what did they miss?
- What was hardest, technically and creatively?
- What would you do differently?

Narrate it yourself or use captions. The rubric marks both "clearly narrated or captioned" and how well it's organised.

---

## 9. Submission checklist

- [ ] Abstract (350–500 words) submitted on **Turnitin**, and approved before you start building
- [ ] Documentary uploaded to YouTube as **unlisted** and the link emailed. Submit it before or with the final project.
- [ ] Final project: a web build and a Windows/Mac build in a **Google Drive folder shared with view access**, plus a gameplay video uploaded to YouTube as **unlisted** in case the build won't run
- [ ] Every link tested in a private/incognito window
- [ ] Credits screen in the game: Gilman, any free-to-use assets used, playtesters

---

## 10. Sources to cite

- Gilman, C. P. (1892). The yellow wall-paper. *The New England Magazine*. *Check the issue details.*
- Gilman, C. P. (1913, October). Why I wrote "The Yellow Wallpaper." *The Forerunner*. Her own account of the rest cure.
- Gilbert, S. M., & Gubar, S. (1979). *The madwoman in the attic*. Yale University Press. Supports reading the pattern as patriarchal text.
- Treichler, P. A. (1984). Escaping the sentence. *Tulsa Studies in Women's Literature, 3*(1/2), 61–77. Supports reading the wallpaper as suppressed speech, which backs your text-box mechanic directly.
- Hutcheon, L. (2006). *A theory of adaptation*. Routledge. Supports treating adaptation as a creative act.
- Bogost, I. (2007). *Persuasive games*. MIT Press. Supports the idea that game mechanics can make an argument.
- Team Salvato. (2017). *Doki Doki Literature Club!* [Video game]. Ren'Py precedent for horror built into the interface. Say how yours differs.

---

## 11. Risks

| Risk | What to do about it |
|---|---|
| The instructor says it's too text-heavy | Ask in week 1. Fallback: cut the script to about 1,500 words and lean harder on the visual stages |
| Art takes longer than planned | One reused room, partial figures for John and Jennie, and the narrator only in chapter 6 |
| It looks AI-made | Film every drawing being made, keep your scans and the original paper, use your handwriting font, keep a rough hand-drawn look |
| Scope creep | Build the MVP for all 6 chapters first; nothing from the "Should" list until then |
| Build won't run on the grader's machine | Web build plus a gameplay video uploaded to YouTube as a backup |

---

**Still to fill in:** the deadline, so the timeline can be fixed to real dates, and your choice of art style.
