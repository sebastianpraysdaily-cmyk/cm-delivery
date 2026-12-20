"""Retention-tuned AI-scene story renderer, v2 (Dec 20, 2026).
Adds to make_story.py: multi-shot segments (cut every ~2 s with punch-in crops), camera shake, flashes,
a step tracker (D-A-R), word-by-word karaoke captions, film grain + lamp flicker, and an audio arc
(tension bed -> silence beat -> warm bed, soft risers into reveals, whooshes on cuts). Soft audio only.

usage: A2=... MODELS=... python3 engine/make_story2.py spec.json out.mp4
segment keys: lines [[voice|"file:path", text]], shots [{src,crop,move,w}] (or src/crop/move), label, big,
              shake (px), flash ([r,g,b]), step (0..n-1 for tracker), mus (music gain 0..1),
              riser (bool), pre (s of silence before voice), pad (s after)
spec keys: assets, accent, music, music2, switch (segment index where music2 takes over), tracker [labels], keys
"""
import os, sys, json, re, subprocess, math
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from make_short import tts, word_times, chunks, SR, A2

W, H, FPS = 1080, 1920, 30
CAPF = os.path.join(A2, 'font', 'MontserratBlack.ttf')
ANTON = os.path.join(A2, 'font', 'Anton.ttf')
def fnt(sz, p=CAPF): return ImageFont.truetype(p, sz)
def ease(t): return t * t * (3 - 2 * t)

def load_line(v, txt, speed=1.0):
    if v.startswith('file:'):
        a, sr0 = sf.read(v[5:], dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        if sr0 != SR: a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr0), endpoint=False), np.arange(len(a)), a).astype(np.float32)
        idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 2400]
        a = a / (np.abs(a).max() + 1e-6) * 0.9
        n = int(0.01 * SR); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
        return a
    return tts(txt, v, speed)

def cover(img, crop=None):
    h, w = img.shape[:2]
    if crop:
        x0, y0, x1, y1 = crop; img = img[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]; h, w = img.shape[:2]
    s = max(W / w, H / h)
    img = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_LANCZOS4)
    y = (img.shape[0] - H) // 2; x = (img.shape[1] - W) // 2
    return img[y:y + H, x:x + W]

def move(base, p, mv, dx=0.0, dy=0.0):
    s0, s1, fx0, fy0, fx1, fy1 = mv; e = ease(p)
    s = s0 + (s1 - s0) * e; fx = fx0 + (fx1 - fx0) * e; fy = fy0 + (fy1 - fy0) * e
    M = np.float32([[s, 0, W / 2 - s * fx * W + dx], [0, s, H / 2 - s * fy * H + dy]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def blend(frame, ov, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0: return
    if scale != 1.0:
        ov = cv2.resize(ov, (max(1, int(ov.shape[1] * scale)), max(1, int(ov.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = ov.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    o = ov[ya - y0:yb - y0, xa - x0:xb - x0]
    a = (o[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = (roi * (1 - a) + o[:, :, :3][:, :, ::-1].astype(np.float32) * a).astype(np.uint8)

def text_img(words, font, hi=None, acc=(255, 96, 82), stroke=9):
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    sp = tmp.textlength(' ', font=font); ws = [tmp.textlength(w, font=font) for w in words]
    tw = sum(ws) + sp * (len(words) - 1)
    im = Image.new('RGBA', (int(tw) + 60, font.size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for i, w in enumerate(words):
        col = acc + (255,) if i == hi else (255, 255, 255, 255)
        d.text((x, 22), w, font=font, fill=col, stroke_width=stroke, stroke_fill=(8, 8, 12, 255)); x += ws[i] + sp
    return np.array(im)

def pill(txt, acc, sz=60):
    f = fnt(sz); tw = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(txt, font=f)
    im = Image.new('RGBA', (int(tw) + 70, sz + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 22, fill=acc + (245,))
    d.text((35, 14), txt, font=f, fill=(14, 14, 18, 255)); return np.array(im)

def tracker_img(labels, active, acc):
    f = fnt(40); n = len(labels); bw, gap = 230, 20
    im = Image.new('RGBA', (n * bw + (n - 1) * gap, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(labels):
        x = i * (bw + gap); on = i == active; done = i < active
        fill = acc + (240,) if on else ((255, 255, 255, 200) if done else (0, 0, 0, 120))
        d.rounded_rectangle([x, 0, x + bw, 79], 18, fill=fill, outline=(255, 255, 255, 160), width=2)
        tw = d.textlength(l, font=f); d.text((x + (bw - tw) / 2, 16), l, font=f, fill=(14, 14, 18, 255) if (on or done) else (255, 255, 255, 230))
    return np.array(im)

def build(spec, out):
    adir = spec['assets']; acc = tuple(spec.get('accent', [255, 96, 82]))
    # ---------- voice timeline ----------
    segs = []; t = 0.0; vo = []
    for sg in spec['segs']:
        pre = sg.get('pre', 0.0); parts = []; chunks_a = [np.zeros(int(pre * SR), np.float32)]; cur = pre
        for v, txt in sg['lines']:
            a = load_line(v, txt, sg.get('speed', 1.0))
            parts.append((txt, t + cur, len(a) / SR)); chunks_a.append(a); cur += len(a) / SR
            g = sg.get('gap', 0.14); chunks_a.append(np.zeros(int(g * SR), np.float32)); cur += g
        chunks_a.append(np.zeros(int(sg.get('pad', 0.12) * SR), np.float32))
        a = np.concatenate(chunks_a); dur = len(a) / SR
        segs.append(dict(sg, t0=t, dur=dur, parts=parts)); vo.append(a); t += dur
    total = t; vo = np.concatenate(vo); n = len(vo)
    # ---------- captions (chunk + active word) ----------
    caps = []
    for s in segs:
        if s.get('nocap'): continue
        for txt, st, d in s['parts']:
            wt = word_times(txt, d)
            for c, a, b in chunks(wt, maxw=3, maxc=18):
                ws = c.upper().split(); cw = [w for w in wt if a - 1e-6 <= w[1] < b - 1e-6][:len(ws)]
                caps.append((st + a, st + b, ws, [st + w[1] for w in cw]))
    # ---------- shots ----------
    cache = {}
    def base_of(src, crop):
        k = (src, tuple(crop) if crop else None)
        if k not in cache:
            p = os.path.join(adir, src)
            if p.endswith('.mp4'):
                cap = cv2.VideoCapture(p); fr = []
                while True:
                    ok, f = cap.read()
                    if not ok: break
                    fr.append(cover(f, crop))
                cache[k] = ('v', fr, cap.get(cv2.CAP_PROP_FPS) or 24)
            else: cache[k] = ('i', cover(cv2.imread(p), crop), None)
        return cache[k]
    timeline = []  # (t0, t1, shot, seg)
    for si, s in enumerate(segs):
        shots = s.get('shots') or [dict(src=s['src'], crop=s.get('crop'), move=s.get('move'))]
        wsum = sum(x.get('w', 1) for x in shots); tt = s['t0']
        for sh in shots:
            d = s['dur'] * sh.get('w', 1) / wsum; timeline.append((tt, tt + d, sh, si)); tt += d
    cuts = [x[0] for x in timeline[1:]]
    # ---------- precomputed looks ----------
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = np.clip(1.1 - 0.42 * r ** 2, 0.5, 1.0).astype(np.float32)[:, :, None]
    rng = np.random.default_rng(7)
    grains = [cv2.resize((rng.standard_normal((H // 3, W // 3)) * 4).astype(np.float32), (W, H))[:, :, None] for _ in range(6)]
    tmpv = out + '.v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
    ovl = {}
    def shot_frame(k, tt):
        t0, t1, sh, si = timeline[k]; s = segs[si]
        kind, b, sfps = base_of(sh['src'], sh.get('crop'))
        p = min(1, max(0, (tt - t0) / max(1e-3, t1 - t0)))
        mv = sh.get('move') or [1.0, 1.08, .5, .5, .5, .5]
        dx = dy = 0.0; sk = s.get('shake', 0)
        if sk:
            decay = math.exp(-3 * (tt - s['t0'])) * 0.7 + 0.3
            dx = sk * decay * math.sin(tt * 47.0); dy = sk * decay * math.cos(tt * 39.0)
        base = b[min(len(b) - 1, int((tt - t0) * sfps))] if kind == 'v' else b
        return move(base, p, mv, dx, dy)
    nfr = int(math.ceil(total * FPS)); XF = 3
    for fi in range(nfr):
        tt = fi / FPS
        k = max(j for j in range(len(timeline)) if timeline[j][0] <= tt + 1e-6)
        fr = shot_frame(k, tt)
        into = (tt - timeline[k][0]) * FPS
        if k > 0 and into < XF: fr = cv2.addWeighted(shot_frame(k - 1, tt), 1 - into / XF, fr, into / XF, 0)
        si = timeline[k][3]; s = segs[si]; lt = tt - s['t0']
        flick = 1.0 + 0.025 * math.sin(tt * 6.1) + 0.015 * math.sin(tt * 13.7)
        f32 = fr.astype(np.float32) * vig * flick + grains[fi % 6]
        if s.get('flash') and lt < 0.22:
            a = (1 - lt / 0.22) * 0.55; f32 = f32 * (1 - a) + np.array(s['flash'][::-1], np.float32) * a
        fr = np.clip(f32, 0, 255).astype(np.uint8)
        if s.get('title'):  # first-second title card: list of [text, highlight_word_index or -1]
            for li, (txt, hw) in enumerate(s['title']):
                key = ('ttl', txt, hw)
                if key not in ovl:
                    ws = txt.split(); sz = 118
                    while True:
                        im_ = text_img(ws, ImageFont.truetype(ANTON, sz), hw if hw >= 0 else None, acc, stroke=10)
                        if im_.shape[1] <= 1020 or sz <= 70: break
                        sz -= 6
                    ovl[key] = im_
                blend(fr, ovl[key], W / 2, s.get('title_y', 300) + li * 135, 1.0 + 0.12 * max(0, 1 - lt / 0.15))
        if s.get('big'):
            key = ('big', s['big'])
            if key not in ovl: ovl[key] = text_img([s['big']], ImageFont.truetype(ANTON, 300), stroke=10)
            blend(fr, ovl[key], W / 2, 780, 1.0 + 0.3 * max(0, 1 - lt / 0.22), min(1, lt / 0.12))
        if s.get('label'):
            key = ('lab', s['label'])
            if key not in ovl: ovl[key] = pill(s['label'], acc)
            blend(fr, ovl[key], W / 2, 420, 1.0 + 0.3 * max(0, 1 - lt / 0.18), min(1, lt / 0.1))
        if 'step' in s and spec.get('tracker'):
            key = ('trk', s['step'])
            if key not in ovl: ovl[key] = tracker_img(spec['tracker'], s['step'], acc)
            blend(fr, ovl[key], W / 2, 250)
        for a0, b0, ws, wst in caps:
            if a0 <= tt < b0 + 0.03:
                hi = max([i for i, x in enumerate(wst) if x <= tt + 0.02] or [0])
                key = ('cap', ' '.join(ws), hi)
                if key not in ovl:
                    sz = 88
                    while True:
                        im_ = text_img(ws, fnt(sz), hi, acc)
                        if im_.shape[1] <= 1000 or sz <= 56: break
                        sz -= 4
                    ovl[key] = im_
                blend(fr, ovl[key], W / 2, 1400, 1.0 + 0.07 * max(0, 1 - (tt - a0) / 0.1)); break
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    # ---------- sound design ----------
    fx = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    def put(sig, at):
        st = int(at * SR)
        if st < 0: sig = sig[-st:]; st = 0
        e = min(n, st + len(sig)); fx[st:e] += sig[:e - st]
    if spec.get('ambience', True):  # quiet room tone so the scene feels like a real kitchen
        bn = np.cumsum(rng.standard_normal(n).astype(np.float32)); bn -= np.convolve(bn, np.ones(4000) / 4000, 'same')
        fx += (bn / (np.abs(bn).max() + 1e-6) * 0.012).astype(np.float32)
    for c in cuts:  # soft whoosh on every cut
        L = int(0.36 * SR); nz = np.convolve(rng.standard_normal(L).astype(np.float32), np.ones(36) / 36, 'same')
        put(nz * np.exp(-np.linspace(-2.2, 2.2, L) ** 2) * 0.045, c - 0.18)
    for s in segs:
        if s.get('riser'):  # soft rising air into a reveal
            L = int(1.2 * SR); tt_ = np.linspace(0, 1, L)
            nz = rng.standard_normal(L).astype(np.float32); k = int(60 - 50 * 0)
            lo = np.convolve(nz, np.ones(24) / 24, 'same'); sig = (lo * tt_ ** 2.2) * 0.06
            sig += 0.02 * np.sin(2 * np.pi * (180 + 260 * tt_ ** 2) * np.cumsum(np.ones(L)) / SR) * tt_ ** 2
            sig[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR)); put(sig.astype(np.float32), s['t0'] - 1.2)
        if s.get('shake'):  # soft low thud (felt, not loud)
            L = int(0.35 * SR); tt_ = np.arange(L) / SR
            put((np.sin(2 * np.pi * 58 * tt_) * np.exp(-tt_ * 11) * 0.12).astype(np.float32), s['t0'])
    # music gain envelope per segment (silence beats), two-track arc
    env = np.ones(n, np.float32); sw = None
    for i, s in enumerate(segs):
        a, b = int(s['t0'] * SR), int((s['t0'] + s['dur']) * SR); env[a:b] = s.get('mus', 1.0)
        if spec.get('switch') == i: sw = s['t0']
    env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same').astype(np.float32)
    def bed(name, length):
        p = os.path.join(A2, 'music', name + '.mp3'); tmp = out + f'.{name}.wav'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '-1', '-i', p, '-t', f'{length:.2f}', '-ac', '1', '-ar', str(SR), tmp], check=True)
        m, _ = sf.read(tmp, dtype='float32'); os.remove(tmp); m = np.pad(m, (0, max(0, n - len(m))))[:n]
        return m / (np.abs(m).max() + 1e-6)
    mus = bed(spec.get('music', 'gnoss4'), total)
    if spec.get('music2') and sw is not None:
        m2 = bed(spec['music2'], total); xf = np.clip((np.arange(n) / SR - sw) / 0.6, 0, 1).astype(np.float32)
        m2s = np.zeros(n, np.float32); off = int(sw * SR); m2s[off:] = m2[:n - off]
        mus = mus * (1 - xf) + m2s * xf
    mus = mus * env * 0.30
    sf.write(out + '.vo.wav', vo, SR); sf.write(out + '.fx.wav', fx, SR); sf.write(out + '.mu.wav', mus, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmpv, '-i', out + '.vo.wav', '-i', out + '.fx.wav', '-i', out + '.mu.wav',
        '-filter_complex',
        '[1:a]aresample=48000,acompressor=threshold=0.1:ratio=3:attack=5:release=120,aecho=0.85:0.4:35|60:0.10|0.06,asplit[v1][v2];'
        '[3:a]aresample=48000[m];[m][v1]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400[md];'
        '[2:a]aresample=48000[f];[v2][md][f]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.2f}', '-movflags', '+faststart', out], check=True)
    for f in (tmpv, out + '.vo.wav', out + '.fx.wav', out + '.mu.wav'): os.remove(f)
    print('done', round(total, 1), 'shots', len(timeline))

if __name__ == '__main__':
    build(json.load(open(sys.argv[1])), sys.argv[2])
