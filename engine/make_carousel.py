"""Carousel / quote-card maker (1080x1350) in channel style. usage: python3 make_carousel.py spec.json outdir"""
import json, os, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
A2 = os.environ.get('A2', '/home/claude/work/a2'); W, H = 1080, 1350; Y = (255, 214, 0)
f = lambda n, s: ImageFont.truetype(os.path.join(A2, 'font', n), s)
def wrap(d, t, fo, mw):
    L = ['']
    for w in t.split():
        x = (L[-1] + ' ' + w).strip()
        if d.textlength(x, font=fo) > mw and L[-1]: L.append(w)
        else: L[-1] = x
    return L
def bg(img, dim=0.45):
    g = cv2.imread(os.path.join(A2, 'img', img), cv2.IMREAD_GRAYSCALE); h, w = g.shape; s = max(W / w, H / h)
    g = cv2.resize(g, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
    y = (g.shape[0] - H) // 3; x = (g.shape[1] - W) // 2; g = (g[y:y + H, x:x + W] * dim).astype(np.uint8)
    yy = np.linspace(0, 1, H)[:, None]; g = (g * (1 - 0.55 * yy)).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(g, cv2.COLOR_GRAY2RGB))
def foot(d, i, n):
    d.text((60, H - 80), '@007socials', font=f('MontserratBlack.ttf', 30), fill=(200, 200, 200))
    if n: t = f'{i}/{n}'; d.text((W - 60 - d.textlength(t, font=f('MontserratBlack.ttf', 30)), H - 80), t, font=f('MontserratBlack.ttf', 30), fill=Y)
def center(d, y, t, fo, c):
    d.text(((W - d.textlength(t, font=fo)) / 2, y), t, font=fo, fill=c, stroke_width=4, stroke_fill=(0, 0, 0))
S = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
n = len(S['slides']); files = []
for i, s in enumerate(S['slides'], 1):
    im = bg(s.get('img', 'hammershoi2.jpg'), s.get('dim', 0.45)); d = ImageDraw.Draw(im)
    if s['type'] == 'cover':
        y = 360
        for l in s['top']: center(d, y, l, f('Anton.ttf', 110), (255, 255, 255)); y += 125
        for l in s['big']: center(d, y, l, f('Anton.ttf', 190), Y); y += 205
        for l in wrap(d, s['sub'], f('MontserratBlack.ttf', 46), 900): center(d, y + 10, l, f('MontserratBlack.ttf', 46), (255, 255, 255)); y += 60
        if s.get('swipe'): center(d, H - 200, 'SWIPE  →', f('MontserratBlack.ttf', 40), Y)
    elif s['type'] == 'item':
        d.text((70, 120), f"#{s['n']}", font=f('Anton.ttf', 150), fill=Y, stroke_width=4, stroke_fill=(0, 0, 0))
        d.text((70, 300), s['name'].upper(), font=f('Anton.ttf', 80), fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
        y = 450
        for l in wrap(d, '\u201c' + s['quote'] + '\u201d', f('PlayfairItalic.ttf', 64), 940): d.text((70, y), l, font=f('PlayfairItalic.ttf', 64), fill=(255, 255, 255)); y += 80
        y += 40
        for lab, txt in (('WHAT IT MEANS', s['means']), ('WHAT TO DO', s['do'])):
            d.text((70, y), lab, font=f('MontserratBlack.ttf', 32), fill=Y); y += 48
            for l in wrap(d, txt, f('MontserratBlack.ttf', 44), 940): d.text((70, y), l, font=f('MontserratBlack.ttf', 44), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0)); y += 58
            y += 30
    elif s['type'] == 'end':
        y = 470
        for l in wrap(d, s['text'], f('Anton.ttf', 110), 940): center(d, y, l, f('Anton.ttf', 110), (255, 255, 255)); y += 125
        for l in wrap(d, s.get('sub', ''), f('MontserratBlack.ttf', 44), 900): center(d, y + 20, l, f('MontserratBlack.ttf', 44), Y); y += 58
    elif s['type'] == 'quote':
        y = 380; fo = f('PlayfairItalic.ttf', 96)
        for l in wrap(d, '\u201c' + s['quote'] + '\u201d', fo, 920): center(d, y, l, fo, (255, 255, 255)); y += 118
        center(d, y + 60, s['label'], f('MontserratBlack.ttf', 50), Y)
    foot(d, i, n if n > 1 else 0)
    p = os.path.join(out, f'{i:02d}.jpg'); im.save(p, quality=92); files.append(p)
print('\n'.join(files))
