"""planning/draw_simple.pdf: five easy sheets. Trace, fill in, scribble; one photo per sheet goes to tools/replace.py --sheet."""
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, black, HexColor
from reportlab.pdfgen import canvas
PALE = Color(.76, .87, .97); RED = HexColor('#B3261E'); c = canvas.Canvas('planning/draw_simple.pdf'); c.setTitle('Five easy sheets'); c.setAuthor(''); OUT = {}; N = [0]
def page(land, title, lines):
    if N[0]: c.showPage()
    N[0] += 1; W, H = A4[::-1] if land else A4; c.setPageSize((W, H)); c.setFillColor(RED); c.setFont('Helvetica-Bold', 20); c.drawString(46, H - 40, f'{N[0]}. {title}'); c.setFillColor(black); c.setFont('Helvetica', 12)
    for i, l in enumerate(lines): c.drawString(46, H - 60 - 16 * i, l)
    c.setFont('Helvetica', 9); c.drawCentredString(W / 2, 14, 'Black pen or marker. Photograph from above with all 4 black squares showing.')
    x0, y0, x1, y1 = 36, 40, W - 36, H - 78 - 16 * len(lines); [c.rect(x - 7, y - 7, 14, 14, 0, 1) for x in (x0, x1) for y in (y0, y1)]; OUT[str(N[0])] = dict(size=[round(x1 - x0), round(y1 - y0)], boxes=[]); page.f = (x0, y0, x1, y1); return x0 + 14, y0 + 12, x1 - x0 - 28, y1 - y0 - 24
def box(name, x, y, w, h, mode): # mode: fill = cut out and filled; lines = strokes only; place = strokes kept exactly where they are in the box
    x0, y0, x1, y1 = page.f; OUT[str(N[0])]['boxes'].append(dict(name=name, at=[round(v, 1) for v in (x - x0, y1 - y - h, w, h)], mode=mode)); c.setStrokeColor(PALE); c.setLineWidth(1); c.setDash(3, 3); c.rect(x, y, w, h); c.setDash()
def pen(w=3): c.setStrokeColor(PALE); c.setFillColor(PALE); c.setLineWidth(w); c.setLineCap(1); c.setLineJoin(1)
def path(pts, close=True, fill=0): # M point, or 6 numbers for a curve
    p = c.beginPath(); p.moveTo(*pts[0]); [p.curveTo(*q) if len(q) == 6 else p.lineTo(*q) for q in pts[1:]]; close and p.close(); c.drawPath(p, 1, fill)
def small(t, x, y, s=10): c.setFillColor(Color(.45, .66, .93)); c.setFont('Helvetica', s); c.drawCentredString(x, y, t)
# 1 scribbles
x, y, w, h = page(True, 'Scribbles', ['TOP: three quick ticks.   MIDDLE: cross out each word, every one differently.   BOTTOM: one pencil or pen dot in each box, all a bit different.'])
a = h * .30; [box(f'tick_{i + 1}', x + w / 2 + (i - 1) * 150 - 60, y + h - a, 120, a - 8, 'lines') for i in range(3)]
bw = (w - 30) / 4; bh = bw * 70 / 320; words = ['certain', 'waiting', 'shown', 'pattern', 'comes', 'women', 'do it', 'her own']
for i, t in enumerate(words): X, Y = x + i % 4 * (bw + 10), y + h - a - 22 - bh - i // 4 * (bh + 26); box(f'strike_{i + 1}', X, Y, bw, bh, 'place'); c.setFillColor(PALE); c.setFont('Times-Italic', 34); c.drawCentredString(X + bw / 2, Y + bh * .32, t)
d = min((w - 70) / 8, y + h - a - 22 - 2 * bh - 26 - 20 - y); [box(f'dot_{i + 1}', x + i * (w - d) / 7, y, d, d, 'place') for i in range(8)]
# 2 her hand
x, y, w, h = page(False, 'The woman’s hand: trace your own', ['Lay your free hand flat on the page, fingers up and spread, wrist on the two short lines.', 'Draw round it. Then go over the pale cuff at the bottom. Add fingernails if you like.'])
box('woman_hand', x, y, w, h, 'fill'); m = x + w / 2; pen(); path([(m - 62, y + 62), (m - 74, y + 12), (m + 74, y + 12), (m + 62, y + 62)]); c.line(m - 40, y + 62, m - 38, y + 100); c.line(m + 40, y + 62, m + 38, y + 100); small('join your hand to the cuff here', m, y + 34)
# 3 John's hand
x, y, w, h = page(True, 'John’s hand: trace your own again', ['Turn the page if that is easier. Your hand comes in FROM THE RIGHT, fingers pointing LEFT, relaxed, wrist on the two short lines.', 'Draw round it. Go over the pale cuff, and fill the sleeve in black.'])
box('john_hand', x, y, w, h, 'fill'); m = y + h / 2; r = x + w - 8; pen(); path([(r - 96, m - 62), (r - 96, m + 62), (r - 70, m + 70), (r - 70, m - 70)]); c.line(r - 96, m + 40, r - 132, m + 38); c.line(r - 96, m - 40, r - 132, m - 38); path([(r - 70, m - 84), (r - 70, m + 84), (r, m + 96), (r, m - 96)], fill=1); small('fill in black', r - 35, m)
# 4 easy shapes
x, y, w, h = page(True, 'Easy shapes: go over the pale lines', ['Key: go over it with a thick pen.   Bell: go over it, then draw it again with a big X on top.   Shoes: fill them in black.'])
hw, hh = (w - 14) / 2, (h - 14) / 2
def bell(X, Y): pen(4); path([(X - 62, Y - 50), (X - 38, Y - 30, X - 44, Y + 30, X - 22, Y + 44), (X - 8, Y + 54, X + 8, Y + 54, X + 22, Y + 44), (X + 44, Y + 30, X + 38, Y - 30, X + 62, Y - 50)]); c.circle(X, Y - 60, 9); path([(X - 8, Y + 52), (X - 12, Y + 88, X + 12, Y + 88, X + 8, Y + 52)], False)
X, Y = x + hw * .25, y + hh * 1.5 + 14
box('key', x, y + hh + 14, hw * .5 - 7, hh, 'lines'); pen(9); X = x + hw * .25 - 3; c.circle(X, Y + 58, 26); c.line(X, Y + 32, X, Y - 80); c.line(X, Y - 76, X + 30, Y - 76); c.line(X, Y - 52, X + 24, Y - 52)
bwid = (w - hw * .5 - 7 - 14) / 2; bx = x + hw * .5 + 7
for i, n in enumerate(('sound_on', 'sound_off')): X = bx + i * (bwid + 14); box(n, X, y + hh + 14, bwid, hh, 'fill'); bell(X + bwid / 2, Y - 8)
pen(5); X = bx + 1.5 * bwid + 14; c.line(X - 72, Y - 76, X + 72, Y + 80); c.line(X - 72, Y + 80, X + 72, Y - 76)
box('john_shoes', x, y, w, hh, 'fill'); pen(3)
for X in (x + w * .32, x + w * .68): Y0 = y + hh * .24; pen(3); path([(X - 105, Y0), (X - 118, Y0 + 40, X - 92, Y0 + 88, X, Y0 + 88), (X + 92, Y0 + 88, X + 118, Y0 + 40, X + 105, Y0)], fill=1); small('fill in black', X, Y0 + 36)
# 5 shadow
x, y, w, h = page(False, 'John’s shadow: fill it in', ['Colour the whole man black with a marker. No face, no details. Rough edges are good.'])
box('john_shadow', x, y, w, h, 'fill'); m = x + w / 2; b = y + 16; t = y + h - 14; pen(2); R = 44; c.circle(m, t - R, R, 1, 1); sh = t - 2 * R - 6
path([(m - 24, sh + 12), (m + 24, sh + 12), (m + 34, sh - 12, m + 100, sh - 14, m + 112, sh - 50), (m + 134, sh - 180), (m + 128, sh - 280), (m + 98, sh - 280), (m + 92, sh - 190), (m + 104, b + 150), (m + 62, b + 150), (m + 56, b + 22), (m + 82, b), (m + 12, b), (m + 8, b + 150), (m - 8, b + 150), (m - 12, b), (m - 82, b), (m - 56, b + 22), (m - 62, b + 150), (m - 104, b + 150), (m - 92, sh - 190), (m - 98, sh - 280), (m - 128, sh - 280), (m - 134, sh - 180), (m - 112, sh - 50), (m - 100, sh - 14, m - 34, sh - 12, m - 24, sh + 12)], fill=1); small('fill in black', m, sh - 120, 13)
c.save(); json.dump(OUT, open('planning/simple_sheets.json', 'w'), indent=1); print(N[0], 'sheets,', sum(len(v['boxes']) for v in OUT.values()), 'pictures')
