import math
import re
"""Vertical "Every Type of X Explained" Short renderer (rebuild, Dec 18 2026).

usage: python3 make_short.py spec.json out.mp4
Assets: A2 env var (default ../a2) with broll/, img/, music/, font/.
Voices: Kokoro ONNX (kokoro-v1.0.int8.onnx + voices-v1.0.bin in MODELS env, default ..).
"""
import json, os, sys, random, subprocess, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 24, 24000
HERE = os.path.dirname(os.path.abspath(__file__))
A2 = os.environ.get('A2', os.path.join(HERE, '..', 'a2'))
MODELS = os.environ.get('MODELS', os.path.join(HERE, '..'))
Y = (255, 214, 0); WHITE = (255, 255, 255)
BAD_IMG = {'aic_goya2', 'paris', 'aic_durer', 'jealousy', 'cain', 'anatomy', 'aic_hourglass', 'twain', 'franklin', 'dying_gaul',
           'laocoon', 'icarus', 'saturn', 'death_socrates', 'thinker', 'aic_sisyphus', 'degas', 'school_athens'}
BAD_CLIP = {'Detour_x3', 'ScarletStreet_x8', 'line_gaslight', 'line_guilt', 'line_kidding'}
F = {}
def font(name, size):
    k = (name, size)
    if k not in F: F[k] = ImageFont.truetype(os.path.join(A2, 'font', name), size)
    return F[k]

# ---------------- voice ----------------
_k = None
def tts(text, voice, speed=1.0):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.int8.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    a, sr = _k.create(text, voice=voice, speed=speed, lang='en-us')
    a = np.asarray(a, np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, idx[0] - 1200): idx[-1] + 3600]
    a = a / (np.abs(a).max() + 1e-6) * 0.9
    n = int(0.012 * SR); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a

def word_times(text, dur):
    words = text.split()
    w = np.array([len(re.sub(r'[^A-Za-z0-9]', '', x)) + 2.5 for x in words], float)
    t = np.concatenate([[0], np.cumsum(w)]) / w.sum() * dur
    return [(words[i], t[i], t[i + 1]) for i in range(len(words))]

def chunks(wt, maxw=3, maxc=16):
    out, cur = [], []
    for w in wt:
        if cur and (len(cur) >= maxw or sum(len(x[0]) for x in cur) + len(w[0]) > maxc):
            out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in '.,?!:' and len(cur) >= 1: out.append(cur); cur = []
    if cur: out.append(cur)
    return [(' '.join(x[0] for x in c), c[0][1], c[-1][2]) for c in out]

# ---------------- visuals ----------------
def load_clip(name):
    p = os.path.join(A2, 'broll', name + '.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'fps=24,scale=-2:1920,crop=1080:1920,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(r, np.uint8)
    n = fr.size // (W * H)
    return fr[:n * W * H].reshape(n, H, W) if n else None

def load_img(name):
    im = cv2.imread(os.path.join(A2, 'img', name + '.jpg'), cv2.IMREAD_GRAYSCALE)
    h, w = im.shape; s = max(W * 1.15 / w, H * 1.15 / h)
    im = cv2.resize(im, (int(w * s) + 2, int(h * s) + 2), interpolation=cv2.INTER_AREA)
    dp = os.path.join(A2, 'depth', name + '.png')
    if os.path.exists(dp):  # Dec 22: 2.5D depth parallax ("living painting") when a depth map exists
        d = cv2.imread(dp, cv2.IMREAD_GRAYSCALE)
        d = cv2.GaussianBlur(cv2.resize(d, (im.shape[1], im.shape[0])).astype(np.float32) / 255.0, (0, 0), 5)
        return (im, d)
    return im

def parallax(pair, p, seed):
    im, d = pair; h, w = im.shape; rnd = random.Random(seed)
    sx = rnd.choice([-1, 1]); push = rnd.random() < 0.6
    e = p * p * (3 - 2 * p)
    cx, cy = w / 2, h * 0.45
    ys, xs = _grid(h, w)
    z = (1.0 + 0.06 * e) if push else (1.06 - 0.06 * e)
    sc = z + (0.07 * e if push else 0.07 * (1 - e)) * (d - 0.5)
    mx = (cx + (xs - cx) / sc - sx * 28 * (e - 0.5) * (d - 0.3)).astype(np.float32)
    my = (cy + (ys - cy) / sc).astype(np.float32)
    out = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    y0 = (h - H) // 2; x0 = (w - W) // 2
    return out[y0:y0 + H, x0:x0 + W]

_G = {}
def _grid(h, w):
    if (h, w) not in _G:
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); _G[(h, w)] = (ys, xs)
    return _G[(h, w)]

def kenburns(im, p, seed):
    h, w = im.shape; rnd = random.Random(seed)
    z = 1.0 + 0.10 * p if rnd.random() < .5 else 1.10 - 0.10 * p
    cw, ch = int(W * 1.0 / z * (w / (W * 1.15)) * 1.0), int(H / z * (h / (H * 1.15)))
    cw, ch = min(w, max(W // 2, int(w / 1.15 / z))), min(h, max(H // 2, int(h / 1.15 / z)))
    x = int((w - cw) * (0.3 + 0.4 * p)); y = int((h - ch) * 0.35)
    return cv2.resize(im[y:y + ch, x:x + cw], (W, H), interpolation=cv2.INTER_LINEAR)

_vig = None
def vignette():
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
        _vig = np.clip(1.05 - d * 0.75, 0.35, 1.0).astype(np.float32)
    return _vig

# ---------------- text ----------------
def draw_center(d, y, txt, f, fill, stroke=6):
    w = d.textlength(txt, font=f)
    while w > W - 100 and f.size > 30:
        f = ImageFont.truetype(f.path, f.size - 4); w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def draw_words(d, y, words, f, key, italic=False):
    sp = d.textlength(' ', font=f); widths = [d.textlength(w, font=f) for w in words]
    tot = sum(widths) + sp * (len(words) - 1)
    if tot > W - 90:
        f = ImageFont.truetype(f.path, int(f.size * (W - 90) / tot)); sp = d.textlength(' ', font=f)
        widths = [d.textlength(w, font=f) for w in words]; tot = sum(widths) + sp * (len(words) - 1)
    x = (W - tot) / 2
    for w, ww in zip(words, widths):
        c = Y if re.sub(r'[^a-z]', '', w.lower()) in key else WHITE
        d.text((x, y), w, font=f, fill=c, stroke_width=0 if italic else 6, stroke_fill=(0, 0, 0))
        x += ww + sp

STOP = set('the a an and or but to of in on at is it you your they them their that this with for be are was i me my we he she his her so if as not just do did dont its im'.split())
def keywords(text):
    ws = [re.sub(r'[^a-z]', '', w.lower()) for w in text.split()]
    cand = [w for w in ws if w and w not in STOP and len(w) > 3]
    cand.sort(key=len, reverse=True)
    return set(cand[:max(1, len(ws) // 4)])

# ---------------- build ----------------
TYPE = '/usr/share/fonts/X11/Type1/c0419bt_.pfb'
def tw(sz):  # typewriter font
    for f in ['/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return font('MontserratBlack.ttf', sz)
def stamp(im, txt, cx, cy, sz=96, ang=-12, col=(210, 30, 30)):
    f = tw(sz); w = int(ImageDraw.Draw(im).textlength(txt, font=f)) + 60; h = sz + 50
    st = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([4, 4, w - 4, h - 4], 12, outline=col + (235,), width=8)
    sd.text((30, 18), txt, font=f, fill=col + (235,))
    st = st.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)

def build(spec, out):
    global Y
    STYLE = spec.get('style', 'classic')
    Y = (255, 72, 60) if STYLE == 'casefile' else (255, 214, 0)
    if STYLE == 'casefile':
        lut = [np.clip(np.arange(256) * k, 0, 255).astype(np.uint8) for k in (0.78, 0.9, 1.0)]  # BGR-free: R,G,B multipliers applied below
    rnd = random.Random(spec.get('seed', 7))
    nv, pv = spec.get('narrator', 'am_michael'), spec.get('voices', {})
    segs = []  # (kind, text, audio, meta)
    # Dec 22 (Sebastian): don't spend the first 1-2 s saying "Every type of X, explained." The title card
    # already shows it on screen, so the voice starts straight on the curiosity line.
    hook = spec['hook']
    import re as _re
    if spec.get('keep_title_line') is not True:
        hook = _re.sub(r'^\s*every (type|kind) of [^.?!]*[.?!]\s*', '', hook, flags=_re.I) or spec['hook']
    segs.append(('hook', hook, tts(hook, nv, 1.05), {}))
    # Hook intensifier (Dec 19): one line right after the hook that raises the stakes / opens a loop.
    if spec.get('intensifier'):
        segs.append(('say', spec['intensifier'], tts(spec['intensifier'], nv, 1.08), {'i': -1}))
    rehooks = {int(k): v for k, v in spec.get('rehooks', {}).items()}
    if spec.get('rehook'): rehooks.setdefault(spec.get('rehook_after', 2), spec['rehook'])
    for i, it in enumerate(spec['items']):
        segs.append(('itemcard', f"Number {['one','two','three','four','five','six'][i]}. {it['name']}.",
                     None, {'i': i}))
        segs[-1] = ('itemcard', segs[-1][1], tts(segs[-1][1], nv, 1.05), {'i': i})
        segs.append(('phrase', it['line'], tts(it['line'], pv.get(it.get('g', 'm'), 'am_fenrir'), 1.0), {'i': i}))
        segs.append(('say', it['what'], tts(it['what'], nv, 1.05), {'i': i}))
        segs.append(('say', it['fix'], tts(it['fix'], nv, 1.05), {'i': i, 'fix': True}))
        if i in rehooks:
            segs.append(('say', rehooks[i], tts(rehooks[i], nv, 1.08), {'i': i}))
    segs.append(('say', spec['end'], tts(spec['end'], nv, 1.05), {'i': len(spec['items']) - 1, 'end': True}))
    # timeline
    t = 0.0; tl = []
    for k, txt, a, m in segs:
        d = len(a) / SR
        pad = {'itemcard': 0.12, 'phrase': 0.18, 'hook': 0.15}.get(k, 0.1)
        if m.get('end'): pad = 0.0
        tl.append((k, txt, a, m, t, d)); t += d + pad
    TOT = t + 0.05; NF = int(TOT * FPS)
    # audio
    mix = np.zeros(int(TOT * SR) + SR, np.float32)
    for k, txt, a, m, st, d in tl:
        if k == 'phrase':  # Dec 22: character lines sit in a small dark room (short reverb) so they feel overheard
            n_ir = int(0.45 * SR); ir = np.random.default_rng(3).normal(0, 1, n_ir).astype(np.float32) * np.exp(-np.arange(n_ir) / (0.11 * SR)).astype(np.float32)
            ir[0] = 6.0; ir /= np.abs(ir).sum() / 6.0
            wet = np.convolve(a, ir)[:len(a) + n_ir // 2]; a = np.concatenate([a, np.zeros(len(wet) - len(a), np.float32)]) * 0.75 + wet * 0.35
            a = a / (np.abs(a).max() + 1e-6) * 0.9
        i = int(st * SR); mix[i:i + len(a)] += a
    os.makedirs('/tmp/ms', exist_ok=True)
    import scipy.io.wavfile as wf
    wf.write('/tmp/ms/vo.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    # captions per segment
    caps = []
    for k, txt, a, m, st, d in tl:
        if k == 'itemcard': continue
        for c, a0, a1 in chunks(word_times(txt, d)):
            caps.append((st + a0, st + a1, c, k, m, keywords(txt)))
    # shots: change every ~1.7s, never across item card boundaries randomly
    pool_c = [f[:-4] for f in sorted(os.listdir(os.path.join(A2, 'broll'))) if f.endswith('.mp4') and f[:-4] not in BAD_CLIP]
    pool_i = [f[:-4] for f in sorted(os.listdir(os.path.join(A2, 'img'))) if f.endswith('.jpg') and f[:-4] not in BAD_IMG]
    rnd.shuffle(pool_c); rnd.shuffle(pool_i)
    shots = []; s = 0.0; ci = ii = 0
    cuts = sorted(set([st for k, _, _, _, st, _ in tl if k in ('itemcard', 'phrase')]))
    while s < TOT:
        nxt = [c for c in cuts if c > s + 0.9]
        e = min(s + rnd.uniform(1.5, 2.1), nxt[0] if nxt else TOT)
        if e - s < 0.9: e = min(TOT, s + 0.9)
        if rnd.random() < 0.55:
            shots.append(('clip', pool_c[ci % len(pool_c)], s, e)); ci += 1
        else:
            shots.append(('img', pool_i[ii % len(pool_i)], s, e)); ii += 1
        s = e
    print('SHOTS', [(k, n, round(a, 1)) for k, n, a, b in shots], file=sys.stderr)
    # Dec 22: sound design bed: low uneasy drone + soft whoosh on every cut + soft tick on item cards
    nfx = int(TOT * SR) + SR; tfx = np.arange(nfx, dtype=np.float32) / SR
    fx = (0.035 * np.sin(2 * np.pi * 49 * tfx) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.08 * tfx)) + 0.02 * np.sin(2 * np.pi * 73.4 * tfx + np.sin(2 * np.pi * 0.05 * tfx))).astype(np.float32)
    rg = np.random.default_rng(11)
    for kind, name, s0, e0 in shots[1:]:
        n = int(0.35 * SR); k0 = int(s0 * SR) - n // 2
        if k0 < 0 or k0 + n >= nfx: continue
        w_ = rg.normal(0, 1, n).astype(np.float32); env = np.sin(np.linspace(0, np.pi, n)) ** 2
        w_ = np.convolve(w_, np.ones(24) / 24, 'same') * env * 0.05; fx[k0:k0 + n] += w_
    for k, txt, a, m, st, d in tl:
        if k == 'itemcard':
            n = int(0.1 * SR); k0 = int(st * SR); x = np.arange(n) / SR
            if k0 + n < nfx: fx[k0:k0 + n] += (0.12 * np.sin(2 * np.pi * 660 * x) * np.exp(-x * 45)).astype(np.float32)
    wf.write('/tmp/ms/fx.wav', SR, (np.clip(fx, -1, 1) * 32767).astype(np.int16))
    cache = {}
    def bg(fi):
        tt = fi / FPS
        for kind, name, s0, e0 in shots:
            if s0 <= tt < e0: break
        p = (tt - s0) / max(0.01, e0 - s0)
        if kind == 'clip':
            if name not in cache: cache[name] = load_clip(name)
            fr = cache[name]
            if fr is None or len(fr) == 0: return np.zeros((H, W), np.uint8)
            return fr[min(len(fr) - 1, int((tt - s0) * FPS))]
        if name not in cache: cache[name] = load_img(name)
        if isinstance(cache[name], tuple): return parallax(cache[name], p, hash(name) & 255)
        return kenburns(cache[name], p, hash(name) & 255)
    vig = vignette()
    global _GRAIN
    _GRAIN = [np.random.default_rng(k).normal(0, 7, (H, W)).astype(np.float32) for k in range(6)]
    names = [it['name'].upper() for it in spec['items']]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', '/tmp/ms/vo.wav', '-stream_loop', '-1', '-i', os.path.join(A2, 'music', spec.get('music', 'gnoss2') + '.mp3'), '-i', '/tmp/ms/fx.wav',
                           '-filter_complex', f"[1:a]acompressor=threshold=0.12:ratio=3:attack=5:release=120,asplit=2[v][sc];[2:a]volume=0.28,afade=t=in:d=1[mm];[mm][sc]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[m];[v][m][3:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
                           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-t', f'{TOT:.2f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    title_end = tl[0][4] + tl[0][5] + 0.15
    for fi in range(NF):
        tt = fi / FPS
        g8 = bg(fi)
        # Dec 22 uncanny pass: character lines get a slow push-in and a blood-red duotone; everything gets bloom, grain, flicker
        ph = None
        for k, txt, a, m, st, dd in tl:
            if k == 'phrase' and st - 0.1 <= tt < st + dd + 0.25: ph = (tt - st) / max(0.1, dd)
        if ph is not None:
            z = 1.0 + 0.06 * min(1.0, max(0.0, ph))
            M = cv2.getRotationMatrix2D((W / 2, H * 0.42), 0, z); g8 = cv2.warpAffine(g8, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        small = cv2.resize(g8, (W // 4, H // 4)); bl = cv2.resize(cv2.GaussianBlur(np.clip(small.astype(np.int16) - 150, 0, 255).astype(np.uint8), (0, 0), 6), (W, H))
        flick = 0.97 + 0.03 * math.sin(tt * 47.0) * math.sin(tt * 13.0)
        g = (g8.astype(np.float32) * vig * 0.80 + bl.astype(np.float32) * 0.35) * flick
        g = np.clip(g + _GRAIN[fi % 6], 0, 255)
        if ph is not None:
            a_ = min(1.0, max(0.0, min(ph * 4, (1.25 - ph) * 4))) * 0.85
            frame = np.dstack([np.clip(g * (1.0 + 0.15 * a_), 0, 255), g * (1.0 - 0.55 * a_), g * (1.0 - 0.6 * a_)]).astype(np.uint8)
        else:
            frame = cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_GRAY2RGB)
        if STYLE == 'casefile':  # aged-paper tint: warm, slightly faded
            g8 = frame[:, :, 0]
            frame = cv2.merge([cv2.LUT(g8, lut[2]), cv2.LUT(g8, lut[1]), cv2.LUT(g8, lut[0])])
        im = Image.fromarray(frame); d = ImageDraw.Draw(im)
        cur = None
        for k, txt, a, m, st, dd in tl:
            if st <= tt < st + dd + 0.2: cur = (k, m, st, dd)
        # current item index
        ci_ = -1
        for k, txt, a, m, st, dd in tl:
            if st <= tt and 'i' in m: ci_ = m['i']
        if tt < title_end and STYLE == 'casefile':
            draw_center(d, 470, spec.get('title_top', 'CASE FILES'), tw(84), (240, 228, 205))
            draw_center(d, 590, spec['title_word'], font('Anton.ttf', 220), WHITE, 8)
            draw_center(d, 850, spec.get('title_bottom', ''), tw(64), (240, 228, 205))
            stamp(im, 'CLASSIFIED', W / 2, 1060, 90, -8)
        elif tt < title_end:
            draw_center(d, 520, spec['title_top'], font('Anton.ttf', 92), WHITE)
            draw_center(d, 625, spec['title_word'], font('Anton.ttf', 230), Y, 8)
            draw_center(d, 880, spec['title_bottom'], font('Anton.ttf', 92), WHITE)
            if spec.get('part'):
                f = font('MontserratBlack.ttf', 44); w = d.textlength(spec['part'], font=f)
                d.rounded_rectangle([(W - w) / 2 - 22, 1000, (W + w) / 2 + 22, 1066], 10, fill=Y)
                d.text(((W - w) / 2, 1006), spec['part'], font=f, fill=(0, 0, 0))
        else:
            f = font('MontserratBlack.ttf', 34) if STYLE != 'casefile' else tw(34)
            if STYLE == 'casefile' and ci_ >= 0:
                d.text((70, 100), 'SUSPECTS', font=tw(30), fill=Y, stroke_width=2, stroke_fill=(0, 0, 0))
            for j in range(ci_ + 1):
                d.text((70, 150 + j * 46), f"{j+1}. {names[j]}", font=f, fill=Y if j == ci_ else WHITE,
                       stroke_width=3, stroke_fill=(0, 0, 0))
        if cur and cur[0] == 'itemcard':
            k, m, st, dd = cur
            pp = min(1, (tt - st) / 0.25); s = 1.25 - 0.25 * pp
            if STYLE == 'casefile':
                draw_center(d, 720, f"CASE #{m['i']+1:02d}", tw(int(96 * s)), (240, 228, 205), 6)
                draw_center(d, 860, names[m['i']], font('Anton.ttf', int(120 * s)), WHITE, 6)
                if tt - st > 0.35: stamp(im, 'IDENTIFIED', W / 2 + 150, 1110, 64, -12)
            else:
                draw_center(d, 760, f"#{m['i']+1}", font('Anton.ttf', int(190 * s)), Y, 8)
                draw_center(d, 990, names[m['i']], font('Anton.ttf', int(110 * s)), WHITE, 6)
        for c0, c1, c, k, m, key in caps:
            if c0 <= tt < c1 + 0.05:
                if k == 'phrase':
                    lab = names[m['i']] + ':'
                    fl = font('MontserratBlack.ttf', 30); w = d.textlength(lab, font=fl)
                    d.text(((W - w) / 2, 1150), lab, font=fl, fill=(200, 200, 200))
                    draw_words(d, 1200, c.split(), font('PlayfairItalic.ttf', 84), key, True)
                elif m.get('fix') and STYLE in ('sayback', 'casefile'):
                    lab = 'SAY THIS:' if STYLE == 'sayback' else 'COUNTER-MOVE:'
                    fl = font('MontserratBlack.ttf', 34); w = d.textlength(lab, font=fl)
                    d.rounded_rectangle([(W - w) / 2 - 16, 1118, (W + w) / 2 + 16, 1166], 8, fill=Y)
                    d.text(((W - w) / 2, 1122), lab, font=fl, fill=(0, 0, 0))
                    draw_words(d, 1190, c.upper().split(), font('MontserratBlack.ttf', 78), key)
                else:
                    draw_words(d, 1180, c.upper().split(), font('MontserratBlack.ttf', 78), key)
                break
        d.rectangle([0, H - 14, int(W * tt / TOT), H], fill=Y)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    return TOT

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    # Standalone rule (Dec 19): no 'Part N' anywhere — it wastes the first seconds and makes videos feel incomplete.
    spec.pop('part', None)
    spec['hook'] = re.sub(r'\s*Part [\w-]+\.', '', spec['hook'], flags=re.I).strip()
    print('done', round(build(spec, sys.argv[2]), 1))
