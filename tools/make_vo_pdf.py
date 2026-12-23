"""Recording PDFs for the two voices. Run after make_vo_sheet.py, from the project root."""
import csv, re
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph as P, Spacer, Table, TableStyle, PageBreak, KeepTogether
src = open('tools/make_vo_sheet.py', encoding='utf-8').read(); MOOD = eval(src[src.index('MOOD = ') + 7: src.index('\nrows,')])
grey, pale = HexColor('#555555'), HexColor('#EEEAE0')
H1 = S('h1', fontName='Helvetica-Bold', fontSize=24, leading=29, spaceAfter=8)
H2 = S('h2', fontName='Helvetica-Bold', fontSize=16, leading=20, spaceBefore=12, spaceAfter=6)
B = S('b', fontName='Helvetica', fontSize=12, leading=17, spaceAfter=5)
N = S('n', parent=B, leftIndent=20, firstLineIndent=-20, spaceAfter=6)
LINE = S('line', fontName='Times-Roman', fontSize=16, leading=22)
DIR = S('dir', fontName='Helvetica-Bold', fontSize=10.5, leading=14, spaceBefore=3)
ID = S('id', fontName='Helvetica-Bold', fontSize=9.5, leading=22, textColor=grey)
CUE = S('cue', fontName='Helvetica-Oblique', fontSize=10, leading=13, textColor=grey, spaceBefore=4, spaceAfter=2)
def box(flow, bg=pale): return Table([[flow]], colWidths=[495], style=TableStyle([('BACKGROUND', (0, 0), (-1, -1), bg), ('BOX', (0, 0), (-1, -1), 1.2, black), ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 9)]))
def row(i, text, note):
    t = Table([[P(i, ID), [P(escape(text), LINE)] + ([P('&gt;&gt; ' + note, DIR)] if note else [])]], colWidths=[52, 443], style=TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 8), ('LINEBELOW', (0, 0), (-1, -1), .5, HexColor('#BBBBBB'))]))
    return t
def build(path, title, flow):
    def foot(c, d): c.setFont('Helvetica', 9); c.setFillColor(grey); c.drawString(50, 28, title); c.drawRightString(A4[0] - 50, 28, f'Page {d.page}')
    SimpleDocTemplate(path, pagesize=A4, leftMargin=50, rightMargin=50, topMargin=46, bottomMargin=50, title=title).build(flow, onFirstPage=foot, onLaterPages=foot); print(path)

rows = list(csv.DictReader(open('planning/narrator_vo_lines.csv', encoding='utf-8')))
steps = ['<b>ONE FILE PER CHAPTER.</b> Name them chapter1.wav, chapter2.wav ... chapter6.wav.',
 '<b>START WITH 10 SECONDS OF SILENCE.</b> Sit still, breathe quietly.',
 '<b>READ EACH LINE ONCE, IN ORDER.</b> Do not read the small codes (c1_001) or the bold notes aloud.',
 '<b>STAY SILENT FOR 2 FULL SECONDS AFTER EVERY LINE.</b> Count "one Mississippi, two Mississippi". The computer cuts the file at these gaps.',
 '<b>INSIDE A LINE, NEVER PAUSE LONGER THAN 1 SECOND.</b>',
 '<b>MADE A MISTAKE? DO NOT STOP RECORDING.</b> Stay silent for 2 seconds, then read the <b>whole line</b> again. The last try is the one used.',
 '<b>SEND CHAPTER 1 AS SOON AS IT IS DONE</b>, before recording the rest, so the sound can be checked.']
room = ['<b>QUIET, SOFT ROOM.</b> A wardrobe full of clothes is best. Or a bedroom with a blanket over the desk. Fan, AC and phone notifications OFF, windows shut.',
 '<b>MIC ONE HAND-SPAN FROM YOUR MOUTH</b>, slightly to the side. Keep the same distance all day. A phone is fine if there is no mic.',
 '<b>WAV, 48 kHz, MONO.</b> On a phone choose the highest quality. <b>Turn OFF</b> noise reduction, auto volume and "voice enhance".']
voice = ['<b>WHO YOU ARE:</b> a woman in 1892, secretly writing in a notebook she is forbidden to have. You are reading your own page almost to yourself.',
 '<b>CLOSE, LOW, INTIMATE.</b> Someone in the house might be listening. <b>Do not perform, do not cry, do not sigh.</b> Dry and clever is better than sad.',
 '<b>READ THE BOLD NOTE UNDER A LINE BEFORE YOU SAY IT.</b> It tells you when to slow down, stop short or correct yourself.']
def num(L): return [P(f'<b>{i}.</b>&nbsp;&nbsp;{t}', N) for i, t in enumerate(L, 1)]
fl = [P('Narrator recording script', H1), P(f'I Must Put This Away, from "The Yellow Wall-Paper". {len(rows)} lines, 6 chapters, about 2 to 3 hours with breaks.', B), P('HOW TO RECORD', H2), box(num(steps)), P('YOUR ROOM AND MIC', H2), *num(room), P('YOUR VOICE', H2), *num(voice)]
for c in range(1, 7):
    R = [r for r in rows if r['chapter'] == str(c)]
    fl += [PageBreak(), P(f'Chapter {c}', H1), box([P(f'<b>RECORD AS: chapter{c}.wav</b> &nbsp; ({len(R)} lines) &nbsp; 10 seconds of silence first, 2 seconds after every line.', B), P(f'<b>MOOD:</b> {MOOD[c]}', B)]), Spacer(1, 6)]
    for r in R:
        note = re.sub(r'^([A-Z][A-Z\- ]+(?:VERSION)?:)', r'\1', escape(r['direction']))
        k = [row(r['id'], r['text'], note)]
        if m := re.match(r'\[JOHN-VO: (.*?)\]?$', r['before']): k.insert(0, P(f'(John has just said: "{escape(m[1])}")', CUE))
        fl.append(KeepTogether(k))
    fl.append(P(f'<b>END OF CHAPTER {c}. Stay silent 5 seconds, then stop recording.</b>', S('e', parent=B, spaceBefore=12)))
build('planning/narrator_recording_script.pdf', 'Narrator recording script', fl)

J = [m.groups() for m in (re.match(r'\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|', l) for l in open('planning/john_vo_lines.md', encoding='utf-8')) if m]
js = ['<b>ONE FILE: john.wav.</b> Start with 10 seconds of silence.', '<b>READ THE LINES IN ORDER, 3 TIMES EACH:</b> as directed, then softer, then faster. Leave <b>2 full seconds of silence</b> between tries.',
 '<b>DO NOT ACT "FAR AWAY".</b> Doors and distance are added by computer. Speak close to the mic.', '<b>HE IS KIND.</b> He is fond of her, busy and sure he is right. <b>He is not a villain.</b> If a line sounds sinister, do it again and think about dinner.']
fl = [P("John's recording script", H1), P(f'{len(J)} short lines, about 20 minutes. Same room and mic rules as the narrator: quiet soft room, one hand-span from the mic, WAV 48 kHz mono, no effects.', B), P('HOW TO RECORD', H2), box(num(js)), P('THE LINES', H2)]
note = lambda h, d: '<b>' + escape(h.strip()) + '.</b> ' + escape(d.strip().replace('*', ''))
fl += [KeepTogether([row(n, l.strip(), note(h, d))]) for n, b, l, h, d in J]
fl += [P('SOUNDS, NO WORDS (after the lines)', H2), *num(['A short warm laugh.', 'Slow sleeping breath, 30 seconds.', 'Reading aloud in a low murmur, words too quiet to make out, 20 seconds.', 'One sharp breath in, as if about to faint.'])]
build('planning/john_recording_script.pdf', "John's recording script", fl)
