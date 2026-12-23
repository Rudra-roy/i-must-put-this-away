"""planning/drawing_storyboard.pdf: what to draw, where it is seen, and pale pages to draw over.
Needs the scene stills in build/ref/. Run from the project root."""
import io, json, math, random, os
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
F = 'assets_src/visual/fonts/'; pdfmetrics.registerFont(TTFont('Fell', F + 'imfell/IMFeENrm28P.ttf')); IMG, OLD = 'site/assets/img/', 'assets_src/standins/'
W, H = landscape(A4); M = 30; RED, GREY, PAPER = HexColor('#B3261E'), HexColor('#666666'), HexColor('#F3EDDC'); random.seed(4); pg = [0]
c = canvas.Canvas('planning/drawing_storyboard.pdf', pagesize=(W, H)); c.setTitle('What to draw: storyboard sheet'); c.setAuthor('')
def pic(n): return Image.open((OLD if os.path.exists(f'{OLD}{n}.webp') else IMG) + n + '.webp').convert('RGBA')
def jpg(im, q=82): b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q); b.seek(0); return ImageReader(b)
def flat(im, bg=(255, 255, 255)): o = Image.new('RGBA', im.size, bg + (255,)); o.alpha_composite(im); return o.convert('RGB')
def fit(im, x, y, w, h, q=85, up=None): # centred in a box
    k = min(w / im.width, h / im.height, up or 99); a, b = im.width * k, im.height * k; c.drawImage(jpg(im, q), x + (w - a) / 2, y + (h - b) / 2, a, b)
def para(t, x, y, w, size=9.6, font='Helvetica', col=black, lead=None): # draws downwards from y, returns the new y
    p = Paragraph(t, S('p', fontName=font, fontSize=size, leading=lead or size * 1.3, textColor=col)); _, h = p.wrap(w, 999); p.drawOn(c, x, y - h); return y - h
def ring(cx, cy, rx, ry): # a circle drawn by hand: goes round a little more than once
    c.setStrokeColor(RED); c.setLineWidth(2.3); c.setLineCap(1); p = c.beginPath(); n = 70; a0 = random.uniform(-2.4, -1.8)
    for i in range(n + 1): a = a0 + i / n * 6.9; k = 1 + .05 * math.sin(a * 1.7 + a0) + .06 * i / n; X, Y = cx + rx * k * math.cos(a), cy + ry * k * math.sin(a); p.lineTo(X, Y) if i else p.moveTo(X, Y)
    c.drawPath(p)
def page(title=None, sub=None):
    if pg[0]: c.showPage()
    pg[0] += 1; c.setFont('Helvetica', 8); c.setFillColor(GREY); c.drawRightString(W - M, 14, f'I Must Put This Away: what to draw   {pg[0]}'); c.setFillColor(black)
    if title: c.setFont('Fell', 23); c.drawString(M, H - 42, title)
    if sub: c.setFont('Helvetica', 10); c.setFillColor(GREY); c.drawRightString(W - M, H - 40, sub); c.setFillColor(black)
CW = (W - 2 * M - 2 * 18) / 3
def card(i, no, title, scene, circ, refs, how, notes, name, cols=0, dark=None):
    x = M + i * (CW + 18); y = H - 56; h = CW * 9 / 16; c.setFont('Fell', 16); c.drawString(x + 24, y - 14, title); c.setFillColor(RED); c.circle(x + 9, y - 9, 9, 0, 1); c.setFillColor(white); c.setFont('Helvetica-Bold', 10); c.drawCentredString(x + 9, y - 12.5, str(no)); c.setFillColor(black); y -= 22 + h
    c.drawImage(jpg(Image.open(f'build/ref/{scene}.png').convert('RGB').resize((960, 540), Image.LANCZOS)), x, y, CW, h); c.setLineWidth(1.4); c.setStrokeColor(black); c.rect(x, y, CW, h); k = CW / 1920; cx, cy, rx, ry = circ
    c.saveState(); q = c.beginPath(); q.rect(x - 3, y - 3, CW + 6, h + 6); c.clipPath(q, 0, 0); ring(x + cx * k, y + h - cy * k, rx * k, ry * k); c.restoreState()
    y -= 13; c.setFont('Helvetica-Bold', 9); c.setFillColor(RED); c.drawString(x, y, 'DRAW THIS'); c.setFillColor(GREY); c.setFont('Helvetica', 9); c.drawRightString(x + CW, y, how); c.setFillColor(black); bh = 196; y -= 5 + bh
    c.setLineWidth(.8); c.setDash(4, 3); c.rect(x, y, CW, bh); c.setDash(); cols = cols or len(refs); rows = -(-len(refs) // cols); a, b = (CW - 12) / cols, (bh - 10) / rows
    for j, r in enumerate(refs): im = r if isinstance(r, Image.Image) else pic(r); bb = im.getbbox() if im.mode == 'RGBA' else None; im = im.crop(bb) if bb else im; fit(flat(im) if im.mode == 'RGBA' else im, x + 6 + j % cols * a + 3, y + 5 + (rows - 1 - j // cols) * b + 3, a - 6, b - 6)
    y -= 5
    for n in notes: c.setFont('Helvetica-Bold', 10); c.drawString(x, y - 11, '\u2022'); y = para(n, x + 9, y - 1, CW - 9) - 1.5
    para(f'File name: <b>{name}</b>', x, 34 + 12, CW, 8.5, col=GREY)

# 1: how to, and the checklist
page('What to draw'); y = para('The game already works with placeholder pictures. Each drawing you finish replaces one, so stop whenever you like.', M, H - 52, 420, 11.5)
steps = ['<b>BLACK PEN ON PLAIN WHITE PAPER.</b> No pencil (except the dots), no colour, no lined paper.', '<b>ONE DRAWING PER SHEET</b>, as big as the card says. Bigger is fine. (Ticks, dots and crossings-out are small: see their cards.)', '<b>CLOSE THE OUTLINE</b> all the way round. The inside becomes paper-coloured by itself.', '<b>USE LINES FOR SHADOW</b>, not grey smudges: rows of thin strokes, crossed where it is darkest.', '<b>DO NOT COPY THE REFERENCE EXACTLY.</b> Keep its pose and direction. The hand should look like yours.', '<b>PHOTOGRAPH IT FROM STRAIGHT ABOVE</b> in daylight, with no shadow on it. A scan is even better.', '<b>KEEP EVERY SHEET</b> and film yourself drawing. That is your proof and your documentary footage.', '<b>SEND ME THE PHOTO</b> and say which number it is. I put it into the game.']
c.setFillColor(PAPER); c.rect(M, 64, 430, y - 78, 0, 1); c.setFillColor(black); y -= 34; c.setFont('Helvetica-Bold', 14); c.drawString(M + 12, y - 6, 'HOW TO DRAW FOR THE GAME'); y -= 20
for i, t in enumerate(steps, 1): c.setFont('Helvetica-Bold', 12); c.setFillColor(RED); c.drawString(M + 12, y - 13, str(i)); c.setFillColor(black); y = para(t, M + 32, y - 2, 385, 12, lead=16) - 11
x = 488; y = H - 60
for head, L in (('DO THESE FIRST', ['1  Your handwriting', '2  John’s hand', '3  The woman’s hand', '4  Eight crossings-out', '5  Three ticks']), ('THEN THESE, ONE SMALL DRAWING EACH', ['6  John’s shoes', '7  John’s coat', '8  John’s shadow', '9  Jennie at the door', '10  Jennie’s hem and shoes', '11  The key', '12  The bell, and the bell crossed out', '13  Eight pencil dots']), ('BIG ONES, DRAWN OVER A PALE PRINT', ['14  The creeping woman, 12 steps', '15  The woman behind the bars', '16  The bed', '17  The washstand', '18  The room', '19  The wallpaper'])):
    c.setFont('Helvetica-Bold', 11); c.setFillColor(RED); c.drawString(x, y, head); c.setFillColor(black); y -= 19
    for t in L: c.setLineWidth(1); c.setStrokeColor(black); c.rect(x, y - 1.5, 10, 10); c.setFont('Helvetica', 11.5); c.drawString(x + 18, y, t); y -= 17.5
    y -= 11
# 2: handwriting
page('1   Your handwriting', 'Used in every line of the game. This one drawing changes the most.'); y = H - 62
y = para('<b>Make the font at calligraphr.com:</b> download its blank template, fill it in with a black pen, scan it and upload it there. Send me the font file it gives you (.ttf or .otf). If the free version runs out of letters, do block A only: that covers the whole script.', M, y, W - 2 * M, 11.5, lead=15.5) - 12
def block(t, s, y, size=27, lead=36): c.setFont('Helvetica-Bold', 11); c.setFillColor(RED); c.drawString(M, y - 10, t); c.setFillColor(black); return para(s, M, y - 17, W - 2 * M, size, 'Fell', lead=lead) - 13
y = block('A. MUST HAVE: every letter the script uses', 'a b c d e f g h i j k l m n o p q r s t u v w x y&nbsp;&nbsp;&nbsp; . , ’ “ ” ? !<br/>A B D E F H I J M N O P R S T U W Y', y)
y = block('B. ALSO, so you can change lines later', 'z&nbsp;&nbsp; C G K L Q V X Z&nbsp;&nbsp; 0 1 2 3 4 5 6 7 8 9&nbsp;&nbsp; ; : - ( ) ‘ and a long dash', y)
y = block('C. THREE DIFFERENT VERSIONS OF THESE, if the template lets you. Repeated letters give a font away', 'e&nbsp; t&nbsp; o&nbsp; a&nbsp; n&nbsp; h&nbsp; i&nbsp; s&nbsp; I&nbsp;&nbsp;&nbsp; and the pairs&nbsp; ll&nbsp; oo&nbsp; ee&nbsp; th&nbsp; he', y)
y = para('<b>HOW SHE WRITES:</b> quickly, small and a little slanted, on a notebook she has to hide. Not neat, and not a mess. <b>Write normally. Do not draw the letters.</b>', M, y, W - 2 * M, 11.5, lead=15.5) - 12
block('D. FOUR LINES WRITTEN BIG, with a brush or a thick marker. They go straight on the wall in chapter 6', 'There.&nbsp;&nbsp;&nbsp;&nbsp; I’ve got out at last.&nbsp;&nbsp;&nbsp;&nbsp; You can’t put me back!&nbsp;&nbsp;&nbsp;&nbsp; Are you resting, John?', y, 24, 32)
# 3 to 6: small drawings
page('Do these first', 'The red ring shows where your drawing appears.')
card(0, 2, 'John’s hand', 'hand_door', (1655, 452, 105, 85), ['john_hand'], 'about 20 cm wide', ['<b>A man’s hand</b> coming in from the right, fingers pointing left, relaxed and open.', '<b>Dark sleeve and white cuff.</b> Let the sleeve run off the paper.', 'Kind, not threatening. It takes the notebook, and in the end it lies on the floor.'], 'john_hand')
card(1, 3, 'The woman’s hand', 'woman_wall', (795, 590, 135, 160), ['woman_hand'], 'about 15 cm tall', ['<b>A hand pressed flat</b> against a wall, fingers up and spread.', '<b>A frilled cuff</b> at the wrist.', 'Lay your free hand on the paper and draw round it, then add the nails and joints.'], 'woman_hand')
card(2, 4, 'Eight crossings-out', 'strike', (1068, 741, 88, 48), [f'strike_{i}' for i in range(1, 9)], '8 strokes, each 8 cm long', ['<b>Only the strokes, not the words.</b> All eight can share one sheet, well apart.', '<b>1</b> one tidy line. <b>2</b> tidy, a bit too long. <b>3</b> two lines. <b>4</b> two quick lines. <b>5</b> slips off the end. <b>6</b> tight zigzag. <b>7</b> heavy, gone over many times. <b>8</b> one faint line.'], 'strike_1 to strike_8', cols=2)
page('One small drawing each', 'Black shapes with a few thin white gaps for folds.')
card(0, 5, 'Three ticks', 'strike', (1455, 996, 75, 62), ['tick_1', 'tick_2', 'tick_3'], '3 ticks, each 4 cm', ['<b>A quick pen tick</b>, the kind you make without looking.', '<b>Three times, not identical.</b> The game takes turns with them.', 'It tells the player that a line is finished.'], 'tick_1 to tick_3')
card(1, 6, 'John’s shoes', 'shoes', (1725, 742, 125, 48), ['john_shoes'], 'about 20 cm wide', ['<b>Two black shoes from the front</b>, seen low, as if through the gap under a door.', '<b>Wide and very flat.</b> Only the front of each shoe shows.', 'The player learns that shoes mean the notebook is about to go.'], 'john_shoes')
card(2, 7, 'John’s coat', 'coat', (1755, 400, 130, 235), ['john_coat'], 'about 20 cm tall', ['<b>A long overcoat on a hook</b>, with nobody in it.', '<b>Fill it black</b>, leaving thin white lines for folds, collar and buttons.', 'It should look a little as if he were in the room.'], 'john_coat')
page('One small drawing each')
card(0, 8, 'John’s shadow', 'shadow', (790, 400, 195, 365), ['john_shadow'], 'about 25 cm tall', ['<b>A standing man as one flat black shape.</b> Long coat, no face, no details.', '<b>Only the outline matters.</b> Fill it with a marker.', 'The game makes it see-through on the wall.'], 'john_shadow')
card(1, 9, 'Jennie at the door', 'jennie', (1700, 465, 125, 300), ['jennie_door'], 'about 25 cm tall', ['<b>Shoulder to shoes, no head.</b> Dark dress, big sleeve, white apron.', '<b>One hand at her waist.</b>', '<b>Keep it narrow:</b> she shows through a half-open door.'], 'jennie_door')
card(2, 10, 'Jennie’s hem and shoes', 'hem', (1720, 742, 125, 48), ['jennie_hem'], 'about 20 cm wide', ['<b>The bottom of a skirt and apron</b> with two small shoes under it.', '<b>Wide and very flat</b>, like John’s shoes.', 'It must look different from John’s at a glance: lighter and softer.'], 'jennie_hem')
page('One small drawing each')
card(0, 11, 'The key', 'key', (300, 345, 185, 240), ['key'], 'about 12 cm tall', ['<b>An old iron door key</b>, upright.', '<b>Draw it thick.</b> It is on screen for half a second, falling past the window.'], 'key')
card(1, 12, 'The bell', 'plain', (1855, 64, 62, 58), ['sound_on', 'sound_off'], '2 drawings, each 8 cm', ['<b>A small hand bell.</b> This is the sound button.', '<b>Then the same bell crossed out</b>, for sound off.', 'Few lines, thick lines. It is very small on screen.'], 'sound_on, sound_off')
card(2, 13, 'Eight pencil dots', 'dots', (960, 870, 570, 180), [f'dot_{i}' for i in range(1, 9)], '8 dots, each about 5 mm', ['<b>Press a soft pencil or pen down and lift it.</b> Eight times, well apart on one sheet.', '<b>All different:</b> some round, some smudged, one nearly a dash.', 'In chapter 2 she cannot write, and each click leaves only a dot.'], 'dot_1 to dot_8', cols=4)
# 7, 8: the big ones
cr = pic('creep'); six = Image.new('RGBA', (1440, 600)); [six.alpha_composite(cr.crop((i * 960, 0, i * 960 + 480, 300)), (i % 3 * 480, i // 3 * 300)) for i in range(6)]
back, head, hands, push = (pic('wp_fig_' + n) for n in ('back', 'head', 'hands', 'push')); fig = Image.new('RGBA', (1920, 1080)); [fig.alpha_composite(a) for a in (back, head, hands)]
page('The big ones', 'Print the pale pages at the end and draw straight over them.')
card(0, 14, 'The creeping woman', 'creep', (1050, 980, 185, 115), [six.crop((0, 0, 1440, 600))], 'pages 9 and 10', ['<b>Twelve steps of one movement.</b> Hands and knees, long dress, hair hanging forward.', '<b>Fill the dress black</b>, leaving thin white gaps for the folds.', '<b>The best one to film.</b> She circles the screen at the end.'], 'creep (2 pages)')
card(1, 15, 'The woman behind the bars', 'bars', (730, 360, 260, 330), [fig, push], 'pages 11 to 14', ['<b>Four separate drawings:</b> bent back and skirt; head and hair; two hands; and the whole woman pushing.', '<b>No face.</b> The hair hides it.', 'The parts appear one at a time, so stay close to the pale lines.'], 'wp_fig_back, _head, _hands, _push')
card(2, 16, 'The bed', 'plain', (1165, 560, 350, 245), ['bed'], 'page 15', ['<b>Iron bed, white pillow, heavy blanket.</b>', '<b>The feet are nailed to the floor</b> with brackets. Make them easy to see.', 'Stay on the pale lines, because the shadows and torn paper fit round it.'], 'bed')
page('The big ones')
room = Image.new('RGB', (1920, 1080), (255, 255, 255)); rm = pic('room'); room.paste(rm, (0, 0), rm); wall = pic('wp_base_a').crop((0, 60, 1100, 700)).convert('RGB')
card(0, 17, 'The washstand', 'plain', (622, 585, 125, 175), ['washstand'], 'page 16', ['<b>A small wooden stand</b> with a jug and basin on top and a cup below.', '<b>Stay on the pale lines.</b>'], 'washstand')
card(1, 18, 'The room', 'plain', (960, 540, 945, 520), [room], 'page 17', ['<b>Window with nine bars, door, skirting, floorboards.</b>', '<b>Leave the wall empty.</b> The wallpaper goes there.', '<b>Keep the middle of the floor light.</b> The notebook covers it.'], 'room')
card(2, 19, 'The wallpaper', 'plain', (1240, 200, 330, 175), [wall], 'ask me before you start', ['<b>Drooping curls with round spots in pairs</b>, in yellow and brown. It should be ugly.', '<b>One sheet, then traced twice more</b>, so that it trembles.', '<b>Do this last.</b> The eyes, bars and women all sit on the present pattern.'], 'wp_base_a, _b, _c')
# trace pages: pale blue print, four black squares the importer looks for
def pale(im): # darkness of the picture -> pale blue
    g = flat(im).convert('L'); return Image.merge('RGB', [g.point(lambda v, t=t: int(t + (255 - t) * v / 255)) for t in (165, 203, 238)])
T = {}; first = pg[0] + 1
def trace(name, im, title, note):
    page(); w, h = im.size; k = min((W - 2 * 46) / w, (H - 60 - 52) / h); a, b = w * k, h * k; x, y = (W - a) / 2, 34 + (H - 60 - 52 - b) / 2 + 12; c.drawImage(jpg(pale(im), 90), x, y, a, b); o = 13; r = 7
    for X, Y in ((x - o, y - o), (x + a + o, y - o), (x - o, y + b + o), (x + a + o, y + b + o)): c.setFillColor(black); c.rect(X - r, Y - r, 2 * r, 2 * r, 0, 1)
    c.setFont('Fell', 15); c.drawString(M + 30, H - 25, title); c.setFont('Helvetica-Bold', 9); c.drawRightString(W - M - 30, H - 24, note); T[name] = dict(o=round(o / k, 3), page=pg[0], size=[w, h])
def grid(a, b): g = Image.new('RGBA', (1440, 600)); [g.alpha_composite(cr.crop((i * 480, 0, i * 480 + 480, 300)), ((i - a) % 3 * 480, (i - a) // 3 * 300)) for i in range(a, b)]; return g
G = 'BLACK PEN OVER THE PALE LINES. KEEP THE 4 SQUARES IN THE PHOTO.'
trace('creep_1', grid(0, 6), '14   The creeping woman, steps 1 to 6', G); trace('creep_2', grid(6, 12), '14   The creeping woman, steps 7 to 12', G)
def boxed(name, ims, title, box=None):
    u = Image.new('RGBA', (1920, 1080)); [u.alpha_composite(i) for i in ims]; b = u.getbbox(); b = box or (max(0, b[0] - 24), max(0, b[1] - 24), min(1920, b[2] + 24), min(1080, b[3] + 24)); trace(name, u.crop(b), title, G); T[name]['box'] = list(b)
B = (480, 60, 1040, 720)
for n, im, t in (('wp_fig_back', back, 'her back and skirt'), ('wp_fig_head', head, 'her head and hair'), ('wp_fig_hands', hands, 'her two hands (the bars pass through the gaps)'), ('wp_fig_push', push, 'the whole woman, pushing')): boxed(n, [im], '15   Behind the bars: ' + t, B if n in ('wp_fig_back', 'wp_fig_push') else None)
boxed('bed', [pic('bed')], '16   The bed'); boxed('washstand', [pic('washstand')], '17   The washstand'); boxed('room', [rm], '18   The room', (0, 0, 1920, 1080))
need = {ch for b in json.load(open('site/play/story.json')).values() for e in b for tk in (e.get('t') or []) + (e.get('replay') or []) for ch in tk.get('s', '') if not ch.isspace()}
assert need <= set('abcdefghijklmnopqrstuvwxyABDEFHIJMNOPRSTUWY.,’“”?!'), need - set('abcdefghijklmnopqrstuvwxyABDEFHIJMNOPRSTUWY.,’“”?!')
c.save(); json.dump(T, open('planning/trace_pages.json', 'w'), indent=1); print(pg[0], 'pages; trace pages start at', first, {k: v['page'] for k, v in T.items()})
