"""AI-scene story renderer (Dec 20, 2026): the "Mind Mechanics" look.
AI keyframes (Fish / vidIQ) + AI clips -> 1080x1920 video with eased camera moves, word-timed captions,
label pops, multi-voice Kokoro narration, ducked piano bed, soft whooshes on cuts, loudnorm -14.

usage: A2=... MODELS=... python3 engine/make_story.py spec.json out.mp4
spec: {"assets": dir, "music": "gnoss4", "accent": [255,90,78],
       "segs": [{"src": "s1.jpg" | "clip1.mp4", "lines": [["am_michael","text"], ...],
                 "move": [s0, s1, fx0, fy0, fx1, fy1], "crop": [x0,y0,x1,y1] (0-1, optional),
                 "label": "DENY" (optional), "big": "DARVO" (optional), "pad": 0.25}]}
"""
import os, sys, json, re, subprocess, math
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from make_short import tts, word_times, chunks, SR, A2, keywords

W, H, FPS = 1080, 1920, 30
FONT_B = os.path.join(A2, 'font', 'MontserratBlack.ttf')
def fnt(sz, path=None):
    for p in [path, FONT_B, os.path.join(A2, 'font', 'MontserratBlack.ttf')]:
        if p and os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
ANTON = os.path.join(A2, 'font', 'Anton.ttf')

def ease(t): return t * t * (3 - 2 * t)

def cover(img, crop=None):
    h, w = img.shape[:2]
    if crop:
        x0, y0, x1, y1 = crop; img = img[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]; h, w = img.shape[:2]
    s = max(W / w, H / h)
    img = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_LANCZOS4)
    y = (img.shape[0] - H) // 2; x = (img.shape[1] - W) // 2
    return img[y:y + H, x:x + W]

def move(base, p, mv):
    s0, s1, fx0, fy0, fx1, fy1 = mv; e = ease(p)
    s = s0 + (s1 - s0) * e; fx = fx0 + (fx1 - fx0) * e; fy = fy0 + (fy1 - fy0) * e
    cx, cy = fx * W, fy * H
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rgba_text(lines, font, fill, accent=None, keys=(), stroke=8, shadow=True, pad=30):
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    lh = font.size + 12
    ws = [tmp.textlength(l, font=font) for l in lines]
    im = Image.new('RGBA', (int(max(ws)) + pad * 2, lh * len(lines) + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = pad + (max(ws) - ws[i]) / 2; y = pad + i * lh
        for wd in l.split(' '):
            col = accent if accent and re.sub(r'[^a-z0-9]', '', wd.lower()) in keys else fill
            d.text((x, y), wd, font=font, fill=col, stroke_width=stroke, stroke_fill=(10, 10, 14, 255))
            x += tmp.textlength(wd + ' ', font=font)
    return np.array(im)

def blend(frame, ov, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        ov = cv2.resize(ov, (max(1, int(ov.shape[1] * scale)), max(1, int(ov.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = ov.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    o = ov[ya - y0:yb - y0, xa - x0:xb - x0]
    a = (o[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = (roi * (1 - a) + o[:, :, :3][:, :, ::-1].astype(np.float32) * a).astype(np.uint8)

def grade(frame, vig):
    return (frame.astype(np.float32) * vig).astype(np.uint8)

def build(spec, out):
    adir = spec['assets']; acc = tuple(spec.get('accent', [255, 90, 78]))
    # ---- audio: per segment voice lines ----
    segs = []; t = 0.0; vo = []
    for sg in spec['segs']:
        parts = []; seg_audio = []
        for v, txt in sg['lines']:
            if v.startswith('file:'):  # pre-rendered line (e.g. Chatterbox), resampled to SR
                a, sr0 = sf.read(v[5:], dtype='float32')
                if a.ndim > 1: a = a.mean(1)
                if sr0 != SR: a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr0), endpoint=False), np.arange(len(a)), a).astype(np.float32)
                idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 2400]
                a = a / (np.abs(a).max() + 1e-6) * 0.9
            else:
                a = tts(txt, v, sg.get('speed', 1.0))
            gap = np.zeros(int(0.12 * SR), np.float32)
            parts.append((txt, t + sum(len(x) for x in seg_audio) / SR, len(a) / SR))
            seg_audio += [a, gap]
        a = np.concatenate(seg_audio) if seg_audio else np.zeros(int(SR), np.float32)
        a = np.concatenate([a, np.zeros(int(sg.get('pad', 0.18) * SR), np.float32)])
        dur = len(a) / SR
        segs.append(dict(sg, t0=t, dur=dur, parts=parts)); vo.append(a); t += dur
    total = t; vo = np.concatenate(vo)
    # ---- captions ----
    caps = []
    keys = set(k.lower() for k in spec.get('keys', []))
    for s in segs:
        for txt, st, d in s['parts']:
            for c, a, b in chunks(word_times(txt, d), maxw=3, maxc=18):
                caps.append((st + a, st + b, c.upper()))
    cap_cache = {}
    # ---- visuals ----
    vig = np.ones((H, W, 1), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig[:, :, 0] = np.clip(1.08 - 0.38 * r ** 2, 0.55, 1.0)
    bases = []
    for s in segs:
        src = os.path.join(adir, s['src'])
        if src.endswith('.mp4'):
            cap = cv2.VideoCapture(src); fr = []
            while True:
                ok, f = cap.read()
                if not ok: break
                fr.append(cover(f, s.get('crop')))
            bases.append(('v', fr, cap.get(cv2.CAP_PROP_FPS) or 24))
        else:
            bases.append(('i', cover(cv2.imread(src), s.get('crop')), None))
    tmpv = out + '.v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
    nfr = int(math.ceil(total * FPS)); XF = 5
    def seg_frame(i, tt):
        s = segs[i]; kind, b, sfps = bases[i]; p = min(1, max(0, (tt - s['t0']) / s['dur']))
        mv = s.get('move', [1.0, 1.08, .5, .5, .5, .5])
        if kind == 'v':
            fi = min(len(b) - 1, int((tt - s['t0']) * sfps)); base = b[fi]
        else: base = b
        return move(base, p, mv)
    for n in range(nfr):
        tt = n / FPS
        i = max(k for k in range(len(segs)) if segs[k]['t0'] <= tt + 1e-6)
        fr = seg_frame(i, tt)
        # short crossfade into this segment
        into = (tt - segs[i]['t0']) * FPS
        if i > 0 and into < XF:
            prev = seg_frame(i - 1, tt); a = into / XF
            fr = cv2.addWeighted(prev, 1 - a, fr, a, 0)
        fr = grade(fr, vig)
        s = segs[i]; lt = tt - s['t0']
        if s.get('big'):
            key = ('big', s['big'])
            if key not in cap_cache: cap_cache[key] = rgba_text([s['big']], ImageFont.truetype(ANTON, 300), (245, 240, 232, 255), stroke=10)
            sc = 1.0 + 0.25 * max(0, 1 - lt / 0.25); blend(fr, cap_cache[key], W / 2, 760, sc, min(1, lt / 0.15))
        if s.get('label'):
            key = ('lab', s['label'])
            if key not in cap_cache:
                f = fnt(64); tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1))); tw = tmp.textlength(s['label'], font=f)
                im = Image.new('RGBA', (int(tw) + 70, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                d.rounded_rectangle([0, 0, im.width - 1, 109], 22, fill=acc + (240,))
                d.text((35, 14), s['label'], font=f, fill=(16, 16, 20, 255)); cap_cache[key] = np.array(im)
            sc = 1.0 + 0.3 * max(0, 1 - lt / 0.2); blend(fr, cap_cache[key], W / 2, 330, sc, min(1, lt / 0.1))
        for a0, b0, c in caps:
            if a0 <= tt < b0 + 0.02:
                key = ('cap', c)
                if key not in cap_cache:
                    cap_cache[key] = rgba_text([c], fnt(84), (255, 255, 255, 255), acc + (255,), keys, stroke=9)
                pop = 1.0 + 0.08 * max(0, 1 - (tt - a0) / 0.12)
                blend(fr, cap_cache[key], W / 2, 1390, pop); break
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    # ---- sound: whooshes at cuts, music bed ducked under voice ----
    n = len(vo); fx = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    for s in segs[1:]:
        st = int(s['t0'] * SR) - int(0.18 * SR); L = int(0.42 * SR)
        if st < 0 or st + L > n: continue
        noise = rng.standard_normal(L).astype(np.float32)
        k = np.exp(-np.linspace(-2.2, 2.2, L) ** 2)  # swell
        sm = np.convolve(noise, np.ones(40) / 40, 'same') * k * 0.05
        fx[st:st + L] += sm
    sf.write(out + '.vo.wav', vo, SR); sf.write(out + '.fx.wav', fx, SR)
    mus = os.path.join(A2, 'music', spec.get('music', 'gnoss4') + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmpv, '-i', out + '.vo.wav', '-i', out + '.fx.wav', '-stream_loop', '-1', '-i', mus,
        '-filter_complex',
        '[1:a]aresample=48000,acompressor=threshold=0.1:ratio=3:attack=5:release=120,asplit[v1][v2];'
        '[3:a]aresample=48000,volume=0.30[m];[m][v1]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400[md];'
        '[2:a]aresample=48000[fx];[v2][md][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.2f}', '-movflags', '+faststart', out], check=True)
    for f in (tmpv, out + '.vo.wav', out + '.fx.wav'): os.remove(f)
    print('done', round(total, 1))

if __name__ == '__main__':
    build(json.load(open(sys.argv[1])), sys.argv[2])
