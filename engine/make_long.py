"""Horizontal (16:9) long-form story renderer, rebuilt Dec 18 2026 (same look as "The Perfect Man").

usage: python3 make_long.py episode.json out.mp4   (VERT=1 renders a 9:16 version for chapter Shorts)
Episode JSON: {"segs":[{"v":"N|D|M|M2|M3", "text":..., "shot":{...}, "dur":optional}], "voices":{...}}
Shot types:
  story  {clip}                     film clip, slow push-in, caption line
  dialog {clip, who}                film close-up + big quote with yellow name tag
  paint  {img}                      painting with slow drift + caption
  freeze {clip, stamp, bump?}       frozen, darkened frame + yellow tactic stamp
  hook   {clip, quote, stamp}       opening freeze with quote + stamp
  study  {img, year, fact, src}     painting left, year/fact/source right
  title  {big, small}               black title card
  chapter{n, name}                  chapter card (no voice; give "dur")
Any shot may carry "score": {"NAME": n, ...} to show the running tactic scoreboard.
"""
import json, os, sys, subprocess, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_short import tts, A2, SR

VERT = os.environ.get('VERT') == '1'
W, H, FPS = (1080, 1920, 24) if VERT else (1920, 1080, 24)
Y = (255, 214, 0)
FB = os.path.join(A2, 'font', 'MontserratBlack.ttf'); FS = os.path.join(A2, 'font', 'MontserratXB.ttf')
FA = os.path.join(A2, 'font', 'Anton.ttf')
_F = {}
def font(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]
VOICES = {'N': 'am_michael', 'D': 'am_fenrir', 'M': 'af_heart', 'M2': 'af_sarah', 'M3': 'bf_emma'}

_clips = {}
def clip(n):
    if n not in _clips:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A2, 'broll', n + '.mp4'), '-vf', 'fps=24,scale=624:480,format=gray',
                            '-f', 'rawvideo', '-'], capture_output=True).stdout
        a = np.frombuffer(r, np.uint8); k = a.size // (624 * 480)
        _clips[n] = a[:k * 624 * 480].reshape(k, 480, 624)
    return _clips[n]
_imgs = {}
def img(n):
    if n not in _imgs: _imgs[n] = cv2.imread(os.path.join(A2, 'img', n), cv2.IMREAD_GRAYSCALE)
    return _imgs[n]

def framed(g, z=1.0, dim=1.0):
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (96, 72)), (0, 0), 4), (W, H))
    bg = (bg * 0.35).astype(np.uint8)
    if VERT:
        fw = int(W * 1.18 * z); fh = int(fw * 480 / 624)
    else:
        fh = int(H * z); fw = int(624 * fh / 480)
    fg = cv2.resize(g, (fw, fh), interpolation=cv2.INTER_LINEAR)
    x0 = (W - fw) // 2; y0 = int(H * 0.40 - fh / 2) if VERT else (H - fh) // 2
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + fw), min(H, y0 + fh)
    bg[ys:ye, xs:xe] = fg[ys - y0:ye - y0, xs - x0:xe - x0]
    if dim != 1.0: bg = (bg * dim).astype(np.uint8)
    return bg

def painting(name, p, box=None):
    g = img(name); h, w = g.shape
    tw, th = box if box else (W, H)
    z = 1.0 + 0.08 * p
    s = max(tw / w, th / h) * z; rw, rh = int(w * s) + 1, int(h * s) + 1
    r = cv2.resize(g, (rw, rh), interpolation=cv2.INTER_AREA)
    x = int((rw - tw) * 0.5); y = int((rh - th) * (0.3 + 0.4 * p))
    return r[y:y + th, x:x + tw]

def wrap(d, txt, f, maxw):
    lines = ['']
    for w in txt.split():
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and lines[-1]: lines.append(w)
        else: lines[-1] = t
    return lines

def ctext(d, y, txt, f, col, sw=5):
    while d.textlength(txt, font=f) > W - 90 and f.size > 30: f = font(f.path, f.size - 4)
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0))

def caption(d, txt):
    if VERT:
        f = font(FB, 64); L = wrap(d, txt, f, W - 140)
        for i, l in enumerate(L): ctext(d, 1330 + 80 * i, l, f, (255, 255, 255))
    else:
        f = font(FS, 54); L = wrap(d, txt, f, 1500)
        for i, l in enumerate(L): ctext(d, H - 90 - 70 * (len(L) - i), l, f, (255, 255, 255), 4)

def quote(d, txt, who):
    f = font(FB, 70 if VERT else 78); L = wrap(d, '\u201c' + txt + '\u201d', f, W - 200 if VERT else 1600)
    y0 = 1400 if VERT else H - 110 - 95 * len(L)
    fw = font(FB, 40); tw = d.textlength(who, font=fw)
    d.rectangle([(W - tw) / 2 - 18, y0 - 70, (W + tw) / 2 + 18, y0 - 12], fill=Y)
    d.text(((W - tw) / 2, y0 - 66), who, font=fw, fill=(0, 0, 0))
    for i, l in enumerate(L): ctext(d, y0 + 95 * i, l, f, (255, 255, 255))

def stamp(d, txt, p):
    s = 1.25 - 0.25 * min(1, p * 4); f = font(FB, int(96 * s)); w = d.textlength(txt, font=f)
    y = 1150 if VERT else 600
    d.rectangle([(W - w) / 2 - 34, y - 14, (W + w) / 2 + 34, y + int(112 * s)], fill=Y)
    d.text(((W - w) / 2, y), txt, font=f, fill=(0, 0, 0))

def score(d, sc, bump, lt):
    x0, y0 = W - 330, (200 if VERT else 40)
    d.rectangle([x0, y0, W - 40, y0 + 40 + 52 * len(sc)], fill=(0, 0, 0))
    d.text((x0 + 20, y0 + 10), 'TACTICS USED', font=font(FS, 24), fill=(170, 170, 170))
    for i, (n, v) in enumerate(sc.items()):
        hot = n == bump and lt < 1.2
        d.text((x0 + 20, y0 + 45 + 52 * i), n, font=font(FB, 38), fill=Y if hot else (255, 255, 255))
        d.text((W - 90, y0 + 45 + 52 * i), str(v), font=font(FB, 46 if hot else 38), fill=Y)

def render_frame(s, lt, d):
    sh = s['shot']; k = sh['t']; p = lt / max(d, 0.01)
    if k in ('story', 'dialog'):
        fr = clip(sh['clip']); n = len(fr); sp = max(0.62, min(1.0, n / (d * FPS)))
        g = framed(fr[min(n - 1, int(lt * FPS * sp))], 1.0 + 0.06 * p)
    elif k in ('hook', 'freeze'):
        fr = clip(sh['clip']); hold = 0.45 if k == 'hook' else 0.0
        if lt < hold: g = framed(fr[min(len(fr) - 1, int(lt * FPS))])
        else: g = framed(fr[min(len(fr) - 1, int(hold * FPS))] if k == 'hook' else fr[-1], 1.04 + 0.03 * p, 0.62 if k == 'hook' else 0.55)
    elif k == 'paint':
        g = painting(sh['img'], p)
    elif k == 'study':
        g = np.full((H, W), 10, np.uint8)
        if VERT: g[0:1000, :] = painting(sh['img'], p, (W, 1000))
        else: g[:, 0:860] = painting(sh['img'], p, (860, H))
    else:
        g = np.zeros((H, W), np.uint8)
    im = Image.fromarray(cv2.cvtColor(g, cv2.COLOR_GRAY2RGB)); dr = ImageDraw.Draw(im)
    if k == 'story' or k == 'paint': caption(dr, s['text'])
    elif k == 'dialog': quote(dr, s['text'], sh['who'])
    elif k in ('hook', 'freeze') and lt >= (0.45 if k == 'hook' else 0):
        stamp(dr, sh['stamp'], (lt - (0.45 if k == 'hook' else 0)) / 0.5)
        if k == 'hook': ctext(dr, 1330 if VERT else 420, sh['quote'], font(FB, 96), (255, 255, 255))
        else: caption(dr, s['text'])
    elif k == 'study':
        a = min(1, lt / 0.4); x = 70 if VERT else 940; y = 1060 if VERT else 250
        dr.text((x, y), sh['year'], font=font(FB, 140 if VERT else 150), fill=tuple(int(c * a) for c in Y))
        f = font(FS, 54); L = wrap(dr, sh['fact'], f, W - 140 if VERT else 900)
        for i, l in enumerate(L): dr.text((x, y + 190 + i * 70), l, font=f, fill=tuple(int(255 * a) for _ in range(3)))
        dr.text((x, y + 220 + len(L) * 70), sh['src'], font=font(FS, 36), fill=tuple(int(160 * a) for _ in range(3)))
    elif k == 'title':
        a = min(1, lt / 0.6)
        ctext(dr, (820 if VERT else 430), sh['big'], font(FB, 150), tuple(int(255 * a) for _ in range(3)), 0)
        if sh.get('small'): ctext(dr, (1010 if VERT else 620), sh['small'], font(FS, 56), tuple(int(c * a) for c in Y), 0)
    elif k == 'chapter':
        a = min(1, lt / 0.5) * min(1, (d - lt) / 0.4)
        ctext(dr, (780 if VERT else 390), sh['n'], font(FS, 64), tuple(int(c * a) for c in Y), 0)
        ctext(dr, (870 if VERT else 480), sh['name'], font(FB, 170), tuple(int(255 * a) for _ in range(3)), 0)
    if 'score' in sh: score(dr, sh['score'], sh.get('bump'), lt)
    return im

def build(E, out):
    vo = dict(VOICES, **E.get('voices', {}))
    t = 0.0 if VERT else 0.4; tl = []
    for s in E['segs']:
        a = tts(s['text'], vo[s['v']], 0.97 if s['v'] == 'N' else 1.0) if s.get('v') else None
        vd = len(a) / SR if a is not None else 0
        pad = s.get('pad', {'freeze': 0.6, 'hook': 0.6, 'title': 0.8, 'study': 2.2}.get(s['shot']['t'], 0.28))
        d = s.get('dur', vd + pad); tl.append((s, t, d, a)); t += d
    TOT = t + (0.3 if VERT else 1.0); NF = int(TOT * FPS)
    mix = np.zeros(int(TOT * SR) + SR, np.float32)
    for s, st, d, a in tl:
        if a is not None: i = int((st + 0.08) * SR); mix[i:i + len(a)] += a
    import scipy.io.wavfile as wf
    os.makedirs('/tmp/ml', exist_ok=True); wf.write('/tmp/ml/vo.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    music = os.path.join(A2, 'music', E.get('music', 'gnoss2') + '.mp3')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', '/tmp/ml/vo.wav', '-stream_loop', '-1', '-i', music, '-filter_complex',
        f"[1:a]aecho=0.85:0.6:35|70:0.12|0.06,acompressor=threshold=0.12:ratio=3:attack=5:release=120,asplit=2[v][sc];[2:a]volume=0.30,afade=t=in:d=1.5,afade=t=out:st={TOT-2:.2f}:d=2[mm];[mm][sc]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=600[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
        '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
        '-t', f'{TOT:.2f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    black = Image.new('RGB', (W, H))
    for fi in range(NF):
        tt = fi / FPS; im = black
        for s, st, d, a in tl:
            if st <= tt < st + d: im = render_frame(s, tt - st, d); break
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    json.dump([[s.get('shot', {}).get('t'), s['shot'].get('name', ''), round(st, 2)] for s, st, d, a in tl], open(out + '.tl.json', 'w'))
    return TOT

if __name__ == '__main__':
    print('done', round(build(json.load(open(sys.argv[1])), sys.argv[2]), 1))
