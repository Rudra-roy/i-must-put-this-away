# Narrator voiceover: recording guide and lines

**The narrator is the woman writing the journal.** She is reading her own secret pages, almost to herself, never performing for an audience. 180 lines, about 3,400 words, roughly 25 to 30 minutes of speech with pauses. Plan for 2 to 3 hours including retakes.

## Setting (read this first)

**Where:** the quietest, softest room you can find. A walk-in wardrobe full of clothes is ideal; otherwise a bedroom with the door shut, a duvet over the desk or a blanket draped behind the mic. Switch off fans, fridge hum, heating and phone notifications. Close windows. No echo: clap once, and if you can hear it ring, add more soft things.

**Microphone:** a USB or headset mic is fine; a phone voice-memo app works if nothing else. Mouth about 15 cm (a hand-span) from the mic, slightly off to the side so breaths do not pop. A sock over the mic, or a pencil taped across it, works as a pop filter. Keep the same distance for the whole session.

**File format:** WAV, 48 kHz, mono (phone: the highest quality setting). Do not use noise reduction, auto-level, compression or any "voice enhance" setting. Peaks should reach about the middle of the meter, never red.

**Voice:** intimate, close and low, as if whispering to a page in a house where someone might be listening. Not theatrical, no accent unless it is natural, no actressy sighing. Keep a little breath in it. Read for sense, not for sound. The mood changes by chapter, shown at the top of each chapter below.

**Session routine:**
1. Start each chapter as its own recording: `chapter1.wav`, `chapter2.wav`, and so on.
2. Begin with 10 seconds of total silence (room tone). Do not move or breathe loudly.
3. Read each line **once, in order**, then stay completely silent for **2 full seconds** (count "one-Mississippi, two-Mississippi") before the next line. Do not read the line IDs aloud.
4. Pauses *inside* a line should be about one second, never longer than that, or my tool will think the line ended.
5. **If you make a mistake or want another go:** stay silent 2 seconds, then read the **whole line again from the start**. Do not stop recording. Do not say "sorry" or "again". I always use the last attempt.
6. Between chapters take a drink and a break. Keep the same mic position.
7. Lines marked INTERRUPTED stop mid-sentence on purpose: stop on the last word as if someone walked in, and do not drop your voice.

**After recording:** send me the six WAV files (or as many as are done, chapter by chapter, so I can start cutting while you carry on).

---

## How I cut it into individual lines

1. **Find the gaps.** `ffmpeg` marks every silence of 1.4 seconds or longer, which splits each chapter file into separate takes. Your one-second pauses stay inside a line; your two-second gaps split between lines.
2. **Match each take to its line.** A speech-recognition model (Whisper, running on this machine, nothing uploaded) listens to each take and I match it to the script text. The match is by words, not order, so retakes are handled: if the same line appears three times, the **last good take** is kept.
3. **Trim and clean.** 120 ms of silence is kept on each side, with a 10 ms fade so there are no clicks. A gentle high-pass filter at 80 Hz removes rumble. Every clip in a chapter gets the same volume gain, so the lines stay consistent with each other.
4. **Name and export.** One file per line, named by its ID (`c1_001.ogg`, `c1_001.mp3`) into `site/assets/audio/vo/`, and a `vo_manifest.json` with the exact start, end and duration of each. The game reads the manifest so the text typing can sync to the voice.
5. **Check.** The tool prints every line it could not match, every extra take it ignored, and any clip under 0.4 seconds or over 25 seconds. Anything flagged goes back to you as a short list of "please re-read these".
6. **Effects added afterwards, in editing** (you do not need to act any of them): the fragmenting-text glitch, trimmed endings for the interrupted lines, and a slight room tone bed under each clip.

If my tool misses something, the fallback is Audacity: Analyze, Sound Finder, then Export Multiple. It is slower but works.

---

## The lines

The ID in backticks is for me. Notes in italics are directions, not words to read.

---

## Chapter 1  (36 lines, 717 words)

**Voice for this chapter:** Calm, dry, amused. Observant. Quietly funny about the locks and about John. Warm toward him. She is still being sensible.


**Beat 1.2**

*(before this: [SFX: a pencil being tested, two short strokes, then writing])*

`c1_001` I have never been in this room before.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c1_001b` I have been in this room before.  
   ↳ *REPLAY VERSION: exactly the same tone and speed as the line above. Do not stress 'have'.*

`c1_002` I put that down first because it is the only thing today that I am sure of.

`c1_003` The house is let for the summer. It is old and much too large, with a hedge round the garden and a wall round the hedge.

`c1_004` There are a great many gates. I counted five from the carriage. Every one had a lock on it, and every lock had been oiled.

`c1_005` Nobody has lived here for years, and we got it for next to nothing. I asked John why, and he said lawyers. I said perhaps it was haunted.

*(before this: [JOHN-VO: Haunted? At this rent?])*

`c1_006` He laughed all the way down the stairs. He has a nice laugh. You could not call it unkind. I have tried.


**Beat 1.3**

`c1_007` John is a doctor. I ought to say so early, since it explains most of what follows.

`c1_008` My brother is a doctor as well. They have talked me over together, and they agree. It is very restful, being agreed about.

`c1_009` What they agree is that nothing is the matter. I have a nervous weakness, and it will pass off if I do not poke at it.

`c1_010` For this nothing I am given a tonic at eight, a powder at eleven, a walk at two if the wind is mild, and a glass of something brown at bedtime.

`c1_011` And rest. Rest goes in between, like the straw round china.

`c1_012` I am not to work. By work they mean writing. Nobody says the word. They say "work" and look at my hands.

`c1_013` So this notebook is not here, and I am not writing in it.

`c1_014` I can tell it what I think, because it is only paper, and paper has never once asked me to lie down.

*(before this: [JOHN-VO: You rest. I'll do the worrying for both of us.])*

`c1_015` He does, too. He is very certain — careful. He has thought of everything I could possibly want, and in most cases has decided against it.  
   ↳ *SELF-CORRECTION: say 'certain', a tiny hitch, then correct to 'careful'.*


**Beat 1.4**

`c1_016` I asked for the little room downstairs. It has a door to the garden, and roses that come right up to the glass.

`c1_017` He said it would not hold a second bed, and where would he sleep if I needed him? So we are at the top of the house, where the air is.

`c1_018` It was a nursery. It is a fine big room with light on every side, and I mean to be fair to it.

`c1_019` There are bars on the windows. That will have been for the children, so they should not fall.

`c1_020` There are iron rings in the wall. I expect that was for the children too.

`c1_021` The bed is nailed to the floor. I tried to shift it into the sun, and could not, and got down to see why. Four brackets. Eight nails.

`c1_022` I cannot think what the children did, to need that.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 1.5**

`c1_023` Then there is the wallpaper. I have been putting it off.

`c1_024` It is yellow. I do not mean a cheerful yellow. I mean the yellow of an old bruise, or of something that fell behind a stove.

`c1_025` The pattern has no manners. A curl sets off as if it knew where it was going, loses its nerve, doubles back, and runs into another curl doing the same.

`c1_026` I followed one from the door to see where it would end. I lost it behind the bedpost. Twice.

`c1_027` Somebody has torn it away in patches round the bed, as high as an arm would go. Whoever it was, I should like to shake her hand.

`c1_028` There is nothing behind it but plaster. I looked.

`c1_029` Well. It is only for three months. One can look at anything for three months.


**Beat 1.6**

*(before this: [SFX: footsteps, two floors down, climbing without hurry])*

`c1_030` There comes John, and I must put this away.

`c1_031` I only want to get one thing down before he reaches the landing. When the sun went off the wall just now I happened to look up, and the paper was  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice.*


**Beat 1.7**

*(before this: [JOHN-VO: Are you resting, dear?])*

`c1_032` I said that I was.

`c1_033` It is evening now. He sat with me an hour and read aloud, and I have lost the end of my sentence.

`c1_034` I turned back the page to find it. Anyone may look. It stops in the middle, just where I did.

`c1_035` It was something about the wall. It will come back to me. It is not as though I am going anywhere.


---

## Chapter 2  (30 lines, 624 words)

**Voice for this chapter:** Careful and guarded. She has started hiding things. Smaller, closer to the mic. Still reasonable on the surface.


**Beat 2.1**

`c2_001` Two weeks. I have not felt able to write. Or rather, I have felt able, and been looked at.

`c2_002` I must manage this differently. Jennie turns things over when she dusts.

`c2_003` Jennie is John's sister. She keeps house for us, and she keeps it beautifully, and I think she would find me easier if I came with a lid.

`c2_004` So from today I shall tear out each page as I finish it, and put it where nobody tidies.

`c2_005` There is a place low down behind the bed where the wallpaper has come loose. A page slides in quite flat. The old ones have gone in already.

*(before this: [SFX: a page torn neatly from a notebook, then sliding down between paper and plaster])*

`c2_006` It does mean I cannot go back and read what I said. I shall just have to remember it.

`c2_007` I used to have a very good memory.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 2.2**

`c2_008` John is out all day with his patients, and some nights too, when it is serious. I am not serious. He tells people so at dinner.

`c2_009` The baby is downstairs with Mary. He is a fat, contented little person, and I cannot hold him ten minutes before my hands start.

`c2_010` I hear him through the floor. He laughs at about four o'clock. I do not know what at.

`c2_011` I shall put down what I did on Tuesday, so that there is a record. I dressed. I ate an egg. I thanked everyone. I was back in bed by noon.


**Beat 2.3**

`c2_012` I asked John again about the wallpaper. I was careful. I said that it was ugly, and I did not say anything else about it.

`c2_013` He had half meant to have it changed. Then he considered it as a doctor.

*(before this: [JOHN-VO: First it's the paper, then the bed, then the bars. Where would we stop?])*

`c2_014` I had not mentioned the bars.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c2_015` He kissed the top of my head. He says giving in to a fancy is like feeding a stray.

`c2_016` It is his patience I cannot get round. If he shouted, I should have something to put in here.


**Beat 2.4**

`c2_017` I meant not to write about the paper today. Here is the paper.

`c2_018` There is a place that comes round again and again, where two of the curls droop together and there is a small round spot on either side.

`c2_019` On Monday I called them buds. But buds do not generally come in pairs, side by side, just that far apart.

`c2_020` All right. Eyes.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c2_021` They are all over the wall. The man who hung it was careless, and by the window one of each pair has slipped a little lower than the other.

`c2_022` It gives them the look of having just been told something.

`c2_023` When I was small I could frighten myself with a chest of drawers. I was rather proud of it. Mother called it my gift, until it was a symptom.

`c2_024` I have stopped undressing on that side of the room.


**Beat 2.5**

*(before this: [SFX: footsteps on the stairs, a little quicker than before])*

`c2_025` From the window I can see the lane, and most of the garden. There are people in it sometimes, under the vines. John asked me to describe them, and I said that they were all  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice.*


**Beat 2.6**

*(before this: [WORDLESS: The journal comes back blank. The pencil point hovers over the page, touches, makes one small dot, )*

`c2_026` I do not remember agreeing. I have gone over it, and I think what happened is that he said it, and I was tired.

`c2_027` He did not take the notebook. He put it in the drawer, and put my hand on the drawer, and told me that he trusted me.


**Beat 2.7**

`c2_028` There is something else in the paper. Under the first pattern there is another, fainter, the way hard writing comes through on to the next sheet.

`c2_029` It shows only when the sun is low, and only if I do not look straight at it. It seems to be waiting — printed badly.  
   ↳ *SELF-CORRECTION: say 'waiting', a tiny hitch, then correct to 'printed'.*

*(before this: [SFX: a woman humming on the stairs, and a tray with one loose cup])*

`c2_030` That is Jennie. She has a soft step, but she hums. I like her. I do like her. She thinks it was the pencil that made me ill.


---

## Chapter 3  (27 lines, 492 words)

**Voice for this chapter:** Tired. Slower, heavier. Lines are shorter and sometimes drift. Do not act sad; act worn out.


**Beat 3.2**

*(before this: [WORDLESS: The nursery at dusk, heard rather than seen. Below: plates, a child running, a string of firecracke)*

`c3_001` The Fourth is over, and so am I.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_002` Mother came for a week, and Nellie with all her children. John had prescribed me some company. In small doses, he said, like brandy.

`c3_003` I did nothing. Jennie did it all. I was shown — helped down at four o'clock and put in the good chair, and people came and were cheerful at me.  
   ↳ *SELF-CORRECTION: say 'shown', a tiny hitch, then correct to 'helped'.*

`c3_004` The children asked to see the nursery. John told them it was being used.

`c3_005` Mother said I looked rested. She said it twice, and the second time she said it to John.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [JOHN-VO: You did splendidly. Only a little tired.])*

`c3_006` Nobody had asked me. I should have said a little tired.  
   ↳ *SLOW: speak more slowly than normal (a little slower). Mid-line hold: pause about 1 second at the break, no longer.*


**Beat 3.3**

`c3_007` It takes me longer to write now. I have the word, and I go to put it down, and it has moved.  
   ↳ *FRAGMENTING: read it normally, slow and tired. I add the glitch in editing. SLOW: speak more slowly than normal (about half speed).*

`c3_008` I cry most days. It is not about anything. I try to get it done before John is home, so as not to use up his evening.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_009` If I am not stronger soon, I am to be sent to Dr. Weir Mitchell.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [JOHN-VO: He's a very good man. It's only something to think about.])*

`c3_010` I am not supposed to think about things.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_011` A friend of mine was under him. They put her to bed for six weeks and fed her on milk. She was not to sew, or sit up, or hold a pen.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_012` I asked her what he was like. She said, imagine John with a whole building.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_013` She writes very short letters now. They are mostly weather.  
   ↳ *FRAGMENTING: read it normally, slow and tired. I add the glitch in editing. SLOW: speak more slowly than normal (a little slower).*


**Beat 3.4**

`c3_014` So I made up my mind to talk to John sensibly. I had it all in order beforehand, first and second and third. First went quite well. Then I said that what frightens me is  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice. SLOW: speak more slowly than normal (a little slower).*

*(before this: [JOHN-VO: Are you resting, dear?])*

`c3_015` He carried me up to bed himself. He is strong, and there is not much of me, and from the landing it must have looked like a wedding.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_016` I did not get to third.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 3.5**

`c3_017` I lie here and do the pattern. It is the only exercise I am let. I start in the corner by the door, and I may not stop until it comes out somewhere.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_018` It does not come out anywhere.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_019` But it has changed, or I have learned how to look. There are lines in it that go straight up and down. I took them for the joins between the strips.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_020` There are too many for joins.  
   ↳ *FRAGMENTING: read it normally, slow and tired. I add the glitch in editing. SLOW: speak more slowly than normal (about half speed).*

`c3_021` I counted the bars on the window. Then I counted the bars on the wall. They come to the same.  
   ↳ *SLOW: speak more slowly than normal (a little slower). Mid-line hold: pause about 1 second at the break, no longer.*


**Beat 3.6**

*(before this: [SFX: nothing. No scrape. The house is quiet.])*

`c3_022` There was nobody there.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_023` I had the notebook under the blanket, and my hands folded, and my face ready. I did all that by myself.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c3_024` I wonder how long I have been doing it.  
   ↳ *FRAGMENTING: read it normally, slow and tired. I add the glitch in editing. SLOW: speak more slowly than normal (about half speed).*


**Beat 3.7**

`c3_025` I am glad of one thing. The baby does not have to sleep in here. If they had not given this room to me, then it would have been  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice. SLOW: speak more slowly than normal (a little slower).*

*(before this: [SFX: footsteps, door handle and paper scrape, almost on top of each other])*

`c3_026` I shall not mention the paper to them again. I have got wise. But I can say it here. Behind the bars there is a  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice. SLOW: speak more slowly than normal (a little slower).*

*(before this: [SFX: paper scrape, with no footsteps first])*

`c3_027` Please let me finish one  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice. FRAGMENTING: read it normally, slow and tired. I add the glitch in editing. SLOW: speak more slowly than normal (about half speed).*


---

## Chapter 4  (29 lines, 571 words)

**Voice for this chapter:** Awake in the middle of the night. A near-whisper, intimate, almost tender, a little fascinated. This is the quietest chapter.


**Beat 4.1**

*(before this: [SFX: paper scrape, then the door closing gently])*

`c4_001` John is asleep. I am the only one awake.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_002` I am writing by the moon. It comes in at one window and goes slowly round to the next, as if it were trying the locks.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_003` The paper is different at night. By day it is only ugly. At night it looks as if somebody had carried a lamp in behind it.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 4.2**

`c4_004` After every meal I have to lie flat for one hour. John holds the watch. I am to keep perfectly still and let it do me good. I have been practicing.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_005` So I keep still.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

*(before this: [WORDLESS: The journal goes. The pencil goes. Clicking does nothing at all. A pocket watch ticks. Behind the b)*

`c4_006` There is a woman in it.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 4.3**

`c4_007` I do not mean a likeness. I do not mean a face in a coal fire. She is stooping, and she has hold of the pattern — bars.  
   ↳ *SLOW: speak more slowly than normal (a little slower). SELF-CORRECTION: say 'pattern', a tiny hitch, then correct to 'bars'.*

`c4_008` I went across in my bare feet and put my palm on her. The wall was flat. It was a little warm. I felt like someone who has knocked at the wrong house.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 4.4**

*(before this: [JOHN-VO: You'll catch cold. Come back to bed.])*

`c4_009` It seemed a good time. He is kinder in the dark. I asked if he would please take me home.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_010` He said there were three weeks still to run. He said the painters were in. He said I had more color, and was eating, and that he was pleased with me.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_011` I said that I eat when he is there to see it.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [JOHN-VO: You're mending. I would know.])*

`c4_012` I said yes, my body is. I said it quite lightly. I said, but John, suppose a person were well in her body, and all the while her  
   ↳ *INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice. SLOW: speak more slowly than normal (a little slower).*

*(before this: [JOHN-VO: Never say that. Not even to me.])*

`c4_013` He sat straight up to say it. I know that look. He brings it home from the bad cases.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_014` So I left it there, and in five minutes he was asleep. He sleeps like a man who has done everything right.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 4.5**

`c4_015` I have found out how it works.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_016` While I write, she stays where she is. When I put down the pencil and rest, she comes — begins.  
   ↳ *SLOW: speak more slowly than normal (a little slower). SELF-CORRECTION: say 'comes', a tiny hitch, then correct to 'begins'.*

`c4_017` I shall put it down now, and see.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

*(before this: [IF: the player waited here, 10 seconds or more without input])*

`c4_018` There. First her hand, and then the whole front of the pattern after it, rattling like a gate.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_019` The more I rest, the stronger she gets. John would be so pleased. It is doing somebody good.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [IF: the player clicked on without waiting])*

`c4_020` I did not put it down. I find I would rather not know, tonight.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_021` She does not mind. She is a great deal better at resting than I am.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 4.6**

`c4_022` I sleep in the daytime now, or they think so. I lie with my eyes shut and breathe the way Jennie does. It is a kind of lying. It comes very easily.

`c4_023` By day she keeps still. I believe the pattern makes her. It must be tiring, to have people look at you all day long and only see the paper.

`c4_024` I have caught John staring at it. He came up for his hat. His hat was on his head.

`c4_025` And yesterday Jennie had her hand flat on the wall, low down, by the bed. Just where the pages are.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c4_026` I asked her what she was doing. I asked it very sweetly. She jumped, and said the yellow comes off on everything, and that it is all over my dresses, and would I please be careful.

`c4_027` I thought that was quick of her.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c4_028` They are not to have her. I saw her first.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 4.7**

`c4_029` It is nearly light. I am going to put the pencil down again, and this time I shall not pick it up first.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


---

## Chapter 5  (28 lines, 592 words)

**Voice for this chapter:** Low and practical, like someone making a plan. Secretive. Fewer jokes. Matter-of-fact about strange things.


**Beat 5.1**

`c5_001` I am so much better. Everybody says so.

`c5_002` I eat. I am quiet. I have something to look forward to in the mornings, and it has put some pink in me.

*(before this: [JOHN-VO: Look at that appetite. You see what rest can do?])*

`c5_003` I laughed when he did. I did not tell him whose doing it was.

`c5_004` There is one week left. I used to count the weeks the other way.


**Beat 5.2**

`c5_005` It rained for six days, and the smell came out. I noticed it our first afternoon here and was too polite to say.

`c5_006` It is not strong. It sits in the dining room like a guest nobody will own to. It gets to the landing before I do. I turn my head, quickly, and it is my hair.

`c5_007` For a while I thought I should have to burn the house down to get to the bottom of it. I mention that only because I have stopped.

`c5_008` I know what it is now. I went from room to room, and shut my eyes, and thought. It smells yellow.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 5.3**

`c5_009` I dropped my pencil, and it rolled off under the window, and I got down on the floor after it.

*(before this: [WORDLESS: The pencil rolls and stops. The room stays in its usual frame. Along the bottom of the wall a long )*

`c5_010` It goes all the way round. It is about as high as a shoulder, if a person were on her hands and knees.

`c5_011` Somebody has gone round this room, and gone round it, and gone round it. It takes a great deal of going to wear a thing that smooth.

`c5_012` I drew the first page out from behind the paper, to see what I had said about the room when we came. It is one short line. I read it several times.  
   ↳ *Mid-line hold: pause about 1 second at the break, no longer.*

`c5_013` Then I put it back.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 5.4**

`c5_014` It does move, that front pattern. She is the one shaking it. She tries the bars one after another, as you would try the doors along a corridor.

`c5_015` Some nights there is only her. Some nights the whole wall is women — busy.  
   ↳ *SELF-CORRECTION: say 'women', a tiny hitch, then correct to 'busy'.*

`c5_016` Now and then one gets her head through. Then the curls close up round it, and there is one more pair of those round white eyes.

`c5_017` So that is what they are.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 5.5**

`c5_018` I will tell you something, and you must keep it flat and dark with the rest. She gets out by day.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c5_019` I have seen her from the window. She was in the lane, going along low beside the hedge, and going quickly, like someone crossing a landing in her nightgown.

`c5_020` I ran to the next window, and she was there. And the next. I cannot turn round fast enough to catch her not being there.

`c5_021` When a cart came by she got in under the brambles until it had gone. I thought, that is sensible. That is what I do — would do.  
   ↳ *SELF-CORRECTION: say 'do', a tiny hitch, then correct to 'would'.*

`c5_022` I keep the door locked in the afternoons now. I only mention it.

`c5_023` It is getting hard to write here. There used to be more room on the page.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 5.6**

`c5_024` John has been asking Jennie about me. I heard them under the stairs. He had on his office voice. Does she sleep? Does she eat? Does she write?  
   ↳ *Mid-line hold: pause about 1 second at the break, no longer.*

`c5_025` Not a word in weeks, said Jennie. She was so proud of me.

`c5_026` Two days left. He will come and look for this. He will find it, and he will not be angry, and he will put his hand on my hand.

`c5_027` So it had better go in where the pages are. There is plenty of room back there. I have put my arm in, and I did not come to the plaster.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c5_028` Nobody is coming. I listened. I am putting it away myself.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


---

## Chapter 6  (30 lines, 409 words)

**Voice for this chapter:** The voice loosens. Lighter, faster, almost cheerful. The control goes out of it. The last line is calm, not triumphant.


**Beat 6.1**

*(before this: [SFX: the notebook sliding down behind the wallpaper, a long way, and no sound of it landing])*

`c6_001` I have it out again. It came back yellow.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_002` John was kept in town last night. Jennie offered to sleep in here with me. I told her I should rest so much better by myself.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_003` It is a wonderful word, rest. You can shut any door with it.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_004` The moon came round, and she began, and I got up to help.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 6.2**

*(before this: [SFX: one short strip of wallpaper tearing, on each click])*

`c6_005` She pushed.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [SFX: a second strip, longer])*

`c6_006` I pulled.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

*(before this: [SFX: a third strip, longer again])*

`c6_007` By morning we had it down as high as I can stretch, and halfway round. I do say we.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 6.3**

`c6_008` They have carried out the furniture. We go home tomorrow. They left the bed, on account of the nails.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_009` Jennie stood and stared at the wall. I said I did it because it was so ugly. She laughed. She told me she had been longing to do it herself, all summer.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_010` I expect she would.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_011` I said I was going to sleep, and nobody need come up with a tray. She closed the door so softly. She was pleased with me.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_012` My pages all came down with the paper. I tried to sort them. I cannot tell now which is the pattern and which is her — me.  
   ↳ *SLOW: speak more slowly than normal (a little slower). SELF-CORRECTION: say 'her', a tiny hitch, then correct to 'me'.*


**Beat 6.4**

`c6_013` The door is locked. Now the key.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 6.6**

*(before this: [WORDLESS: The pattern grows in from every edge of the screen, over the journal, the pen tick, the mute drawin)*

`c6_014` There.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_015` There is so much more room to write.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_016` I looked out once. The lane is full of them. They go so low, and so fast, and not one of them looks up at the house.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_017` I wonder if each of them had a room.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_018` I shall not go down. It is all green out there, and I should lose my way.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_019` In here I cannot. My shoulder goes into the mark as if it had been measured for it.  
   ↳ *SLOW: speak more slowly than normal (a little slower). Mid-line hold: pause about 1 second at the break, no longer.*

`c6_020` Round by the window. Round by the bed. Round by the door.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 6.7**

*(before this: [JOHN-VO: Are you resting? Darling, this door is locked.])*

`c6_021` That is John at the handle. This is where I put it away.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_022` I cannot think where I would put it. It is everywhere.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

*(before this: [JOHN-VO: Say something, dear. Anything at all.])*

`c6_023` Now he asks.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_024` I told him the key was in the garden, under a leaf. I told him three times, slowly and kindly, as one does with a patient.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*

`c6_025` He went quite quiet, and did as he was told.  
   ↳ *SLOW: speak more slowly than normal (a little slower).*


**Beat 6.8**

*(before this: [JOHN-VO: What have you done?])*

`c6_026` I told him, I've got out at last.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_027` I got all the way to the end of the sentence. So I said another.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_028` I said, you can't put me back!  
   ↳ *SLOW: speak more slowly than normal (about half speed).*


**Beat 6.9**

*(before this: [SFX: something heavy and soft falling on bare boards])*

`c6_029` He is lying right across my way. I went over him. I shall go over him again when I come round.  
   ↳ *SLOW: speak more slowly than normal (about half speed).*

`c6_030` Are you resting, John?  
   ↳ *SLOW: speak more slowly than normal (about half speed).*
