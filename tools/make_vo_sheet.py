"""script.md -> narrator recording sheet (md) + line list (csv). Run from the project root."""
import re, csv, sys
SRC, OUT_MD, OUT_CSV = 'planning/script.md', 'planning/narrator_vo_lines.md', 'planning/narrator_vo_lines.csv'
MOOD = {
 1: "Calm, dry, amused. Observant. Quietly funny about the locks and about John. Warm toward him. She is still being sensible.",
 2: "Careful and guarded. She has started hiding things. Smaller, closer to the mic. Still reasonable on the surface.",
 3: "Tired. Slower, heavier. Lines are shorter and sometimes drift. Do not act sad; act worn out.",
 4: "Awake in the middle of the night. A near-whisper, intimate, almost tender, a little fascinated. This is the quietest chapter.",
 5: "Low and practical, like someone making a plan. Secretive. Fewer jokes. Matter-of-fact about strange things.",
 6: "The voice loosens. Lighter, faster, almost cheerful. The control goes out of it. The last line is calm, not triumphant.",
}
rows, ch, beat, prev_cue, n = [], 0, '', '', {}
def clean(t):
    note = []
    if '{cut}' in t: note.append("INTERRUPTED: stop on the last word as if John walked in. Do not finish the thought, do not drop your voice.")
    if '{frag}' in t: note.append("FRAGMENTING: read it normally, slow and tired. I add the glitch in editing.")
    m = re.search(r'\{slow=(\d+)\}', t)
    if m: note.append("SLOW: speak more slowly than normal" + (" (about half speed)" if int(m.group(1)) <= 14 else " (a little slower)") + ".")
    if '{pause=' in t: note.append("Mid-line hold: pause about 1 second at the break, no longer.")
    for w in re.findall(r'\{struck\}(.*?)\{/struck\}\s*(\w+)', t):
        note.append(f"SELF-CORRECTION: say '{w[0]}', a tiny hitch, then correct to '{w[1]}'.")
    t = re.sub(r'\{struck\}(.*?)\{/struck\}', lambda m: m.group(1) + ' \u2014', t)  # spoken order: struck word then the correction
    t = re.sub(r'\{[^}]*\}', '', t)
    return re.sub(r'\s+', ' ', t).strip(), ' '.join(note)
for line in open(SRC, encoding='utf-8'):
    line = line.rstrip('\n')
    if m := re.match(r'## Chapter (\d+)', line): ch = int(m[1]); continue
    if re.match(r'## ', line) and not line.startswith('## Chapter'): ch = 0; continue
    if m := re.match(r'### (\d+\.\d+)', line): beat = m[1]; continue
    if not ch: continue
    if line.startswith('[JOHN-VO') or line.startswith('[SFX') or line.startswith('[WORDLESS') or line.startswith('[IF'):
        prev_cue = line; continue
    if line.startswith('>'):
        text, note = clean(line[1:].strip())
        if not text: continue
        n[ch] = n.get(ch, 0) + 1
        lid = f"c{ch}_{n[ch]:03d}"
        ctx = prev_cue if prev_cue else ''
        if ctx.startswith('[IF') or ctx.startswith('[JOHN'): pass
        rows.append(dict(id=lid, chapter=ch, beat=beat, text=text, direction=note, before=ctx[:110]))
        prev_cue = ''
# replay-only line (second_playthrough.md, candidate A); recorded straight after c1_001
rows.insert(1, dict(id='c1_001b', chapter=1, beat='1.2', text='I have been in this room before.',
    direction="REPLAY VERSION: exactly the same tone and speed as the line above. Do not stress 'have'.", before=''))
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id','chapter','beat','text','direction','before']); w.writeheader(); w.writerows(rows)
old = open(OUT_MD, encoding='utf-8').read()
out = [old[:old.index('---\n\n## Chapter 1')].rstrip('- \n').replace('179 lines', f'{len(rows)} lines')]
for c in range(1, 7):
    cr = [r for r in rows if r['chapter'] == c]
    words = sum(len(r['text'].split()) for r in cr)
    out += [f"\n---\n\n## Chapter {c}  ({len(cr)} lines, {words} words)\n", f"**Voice for this chapter:** {MOOD[c]}\n"]
    last = ''
    for r in cr:
        if r['beat'] != last: out.append(f"\n**Beat {r['beat']}**\n"); last = r['beat']
        if r['before']: out.append(f"*(before this: {r['before']})*\n")
        out.append(f"`{r['id']}` {r['text']}" + (f"  \n   ↳ *{r['direction']}*" if r['direction'] else '') + "\n")
open(OUT_MD, 'w', encoding='utf-8').write('\n'.join(out))
print(len(rows), 'lines;', {c: sum(1 for r in rows if r['chapter']==c) for c in range(1,7)})
