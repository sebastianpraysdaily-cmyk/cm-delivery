"""Daily formula update. Reads tags.csv + metrics.csv, writes formula.md.
Method (see METHOD.md): score each video vs. the account's own baseline, then
estimate each creative attribute's effect with shrinkage (small samples pulled
toward the average), and pick tomorrow's attributes: exploit the best, test one.
"""
import csv, math, statistics as st, collections, datetime as dt
MIN_AGE_H = 36            # only judge videos at least this old
K = 3                     # shrinkage strength (pseudo-videos at the average)
DIMS = ['topic', 'item_style', 'hook_style', 'slot_ct', 'len_bucket']

tags = {r['ep']: r for r in csv.DictReader(open('tags.csv'))}
latest = {}
for m in csv.DictReader(open('metrics.csv')):
    k = (m['ep'], m['platform'])
    if k not in latest or m['collected_utc'] > latest[k]['collected_utc']:
        latest[k] = m

def age_h(ep, at):
    p = dt.datetime.fromisoformat(tags[ep]['posted_utc'].replace('Z', '+00:00'))
    a = dt.datetime.fromisoformat(at.replace('Z', '+00:00'))
    return (a - p).total_seconds() / 3600

def f(x):
    try: return float(x)
    except: return None

# per-platform z-scores of log(views) and like-rate
scores = collections.defaultdict(dict)
for plat in ('ig', 'tt', 'yt'):
    rs = [m for (e, p), m in latest.items() if p == plat and e in tags and age_h(e, m['collected_utc']) >= MIN_AGE_H and f(m['views'])]
    if len(rs) < 3: continue
    lv = [math.log1p(f(m['views'])) for m in rs]
    lr = [(f(m['likes']) or 0) / max(f(m['views']), 1) for m in rs if f(m['likes']) is not None]
    mu, sd = st.mean(lv), (st.pstdev(lv) or 1)
    lmu, lsd = (st.mean(lr), st.pstdev(lr) or 1) if len(lr) >= 3 else (0, 1)
    for m in rs:
        z = (math.log1p(f(m['views'])) - mu) / sd
        if f(m['likes']) is not None and len(lr) >= 3:
            z = 0.6 * z + 0.4 * (((f(m['likes']) or 0) / max(f(m['views']), 1) - lmu) / lsd)
        scores[m['ep']][plat] = z
# combined score per video: Instagram weighted most (richest data), then TikTok, then YouTube
W = {'ig': 0.5, 'tt': 0.3, 'yt': 0.2}
video = {}
for ep, d in scores.items():
    tw = sum(W[p] for p in d); video[ep] = sum(W[p] * v for p, v in d.items()) / tw

def bucket(r):
    L = float(r['length_s']); return '<57s' if L < 57 else ('57-62s' if L <= 62 else '>62s')
for r in tags.values(): r['len_bucket'] = bucket(r)

out = ['# Formula (auto-updated by analyze.py)', '',
       f'Videos scored: {len(video)} (only those {MIN_AGE_H}h+ old). Score = how far a video beat the account average (0 = average).', '']
out += ['## Video scores', '| Video | Score |', '|---|---|']
for ep, s in sorted(video.items(), key=lambda x: -x[1]): out.append(f"| {tags[ep]['title']} | {s:+.2f} |")
best, explore = {}, []
for dim in DIMS:
    g = collections.defaultdict(list)
    for ep, s in video.items(): g[tags[ep][dim]].append(s)
    out += ['', f'## {dim}', '| Value | Videos | Effect (shrunk) |', '|---|---|---|']
    eff = {v: (sum(x) / (len(x) + K), len(x)) for v, x in g.items()}   # shrink toward 0 (= average)
    for v, (e, n) in sorted(eff.items(), key=lambda x: -x[1][0]): out.append(f'| {v} | {n} | {e:+.2f} |')
    if eff:
        best[dim] = max(eff, key=lambda v: eff[v][0])
        explore.append((min(n for _, n in eff.values()), dim))
out += ['', '## Next batch', '- **Exploit (video 1):** ' + ', '.join(f'{d}={v}' for d, v in best.items()),
        '- **Test (video 2):** same as video 1 but change ONE attribute: the least-tested dimension is `' + (sorted(explore)[0][1] if explore else '?') + '`.',
        '- Never retest a value that scored below -0.5 with 3+ videos (holiday, etc.).']
open('formula.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
