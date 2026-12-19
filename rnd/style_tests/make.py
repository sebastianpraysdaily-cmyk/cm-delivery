# Style-test frames (SVG -> PNG via rsvg-convert). Flat 2D motion-graphics look, 1080x1920.
import subprocess, os
W,H=1080,1920
def fig(x,y,s=1,col='#F2EFE8',tag=None,tagcol='#FF5A4E',mood='flat',arm=None):
    # minimal flat character: round head, rounded body, stub limbs
    g=f'<g transform="translate({x},{y}) scale({s})">'
    g+=f'<rect x="-55" y="40" width="110" height="170" rx="55" fill="{col}"/>'
    g+=f'<circle cx="0" cy="0" r="58" fill="{col}"/>'
    g+=f'<rect x="-48" y="190" width="34" height="110" rx="17" fill="{col}"/><rect x="14" y="190" width="34" height="110" rx="17" fill="{col}"/>'
    if arm=='point': g+=f'<rect x="40" y="70" width="140" height="30" rx="15" fill="{col}" transform="rotate(-15 40 85)"/>'
    elif arm=='up': g+=f'<rect x="-30" y="60" width="30" height="150" rx="15" fill="{col}" transform="rotate(200 -15 70)"/>'
    eyes={'flat':'<circle cx="-18" cy="-5" r="7" fill="#15151A"/><circle cx="18" cy="-5" r="7" fill="#15151A"/>',
          'sad':'<circle cx="-18" cy="0" r="7" fill="#15151A"/><circle cx="18" cy="0" r="7" fill="#15151A"/><path d="M-20 30 Q0 18 20 30" stroke="#15151A" stroke-width="6" fill="none" stroke-linecap="round"/>',
          'smug':'<path d="M-28 -6 h20 M8 -6 h20" stroke="#15151A" stroke-width="7" stroke-linecap="round"/><path d="M-16 26 Q4 36 22 22" stroke="#15151A" stroke-width="6" fill="none" stroke-linecap="round"/>',
          'shock':'<circle cx="-18" cy="-5" r="10" fill="#15151A"/><circle cx="18" cy="-5" r="10" fill="#15151A"/><ellipse cx="0" cy="30" rx="10" ry="14" fill="#15151A"/>'}[mood]
    g+=eyes
    if tag: g+=f'<rect x="-95" y="95" width="190" height="56" rx="10" fill="{tagcol}"/><text x="0" y="135" font-family="Fira Sans" font-weight="900" font-size="34" text-anchor="middle" fill="#15151A">{tag}</text>'
    return g+'</g>'
def cap(y,words,accent,col='#F2EFE8',size=78):
    out='';x0=W/2
    txt=' '.join(w.strip('*') for w in words)
    out+=f'<text xml:space="preserve" x="{x0}" y="{y}" font-family="Fira Sans" font-weight="900" font-size="{size}" text-anchor="middle" fill="{col}">'
    for w in words:
        c=accent if w.startswith('*') else col
        out+=f'<tspan fill="{c}">{w.strip("*")} </tspan>'
    return out+'</text>'
def frame(name,bg,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="{bg}"/>{body}</svg>'
    p=f'style_tests/{name}.svg';open(p,'w').write(svg)
    subprocess.run(['rsvg-convert','-o',f'style_tests/{name}.png',p],check=True)
# ---------- A: MIND MECHANICS (psych) charcoal + one coral accent ----------
BG,AC='#15151A','#FF5A4E'
box=lambda x,y,s,lab:f'<g transform="translate({x},{y}) scale({s})"><rect x="-70" y="-60" width="140" height="120" rx="14" fill="#F4C95D"/><text x="0" y="10" font-family="Fira Sans" font-weight="800" font-size="30" text-anchor="middle" fill="#15151A">{lab}</text></g>'
frame('A1',BG, fig(330,820,1.2,mood='flat')+fig(760,820,1.2,mood='smug')+box(470,860,0.9,'1 issue')
      +cap(1380,['You','brought','up','*one','problem.'],AC)+cap(1480,['You','ended','up','*apologizing.'],AC))
frame('A2',BG, ''.join(f'<text x="{170+i*185}" y="760" font-family="Anton" font-size="260" text-anchor="middle" fill="{AC if i>=2 else "#F2EFE8"}">{c}</text>' for i,c in enumerate('DARVO'))
      +cap(900,['Deny.','Attack.'],AC,size=64)+cap(985,['*Reverse','Victim','&amp;','Offender.'],AC,size=64))
frame('A3',BG, fig(330,820,1.2,mood='sad',tag='OFFENDER')+fig(760,820,1.2,mood='smug',tag='VICTIM',tagcol='#7FD1AE')
      +f'<path d="M420 640 C540 520 600 520 680 640" stroke="{AC}" stroke-width="10" fill="none" stroke-dasharray="24 16"/><path d="M680 640 l-34 -8 l18 -26z" fill="{AC}"/>'
      +cap(1380,['Now','*you’re','the','one'],AC)+cap(1480,['comforting','*them.'],AC))
# ---------- B: MONEY PARABLES (finance) warm paper + teal ----------
BG2,AC2,INK='#F3ECDF','#0E8C7A','#1E1E24'
def bucket(x,y,s,lab,holes=0,water=0.6):
    g=f'<g transform="translate({x},{y}) scale({s})">'
    g+=f'<path d="M-120 -140 L120 -140 L95 140 L-95 140 Z" fill="#DCD3C3" stroke="{INK}" stroke-width="8"/>'
    g+=f'<path d="M{-120+25*(1-water)} {140-280*water} L{120-25*(1-water)} {140-280*water} L95 140 L-95 140 Z" fill="#6FB7E8"/>'
    for i in range(holes):
        hx=-70+i*55; g+=f'<path d="M{hx} 120 q-10 60 -30 120" stroke="#6FB7E8" stroke-width="9" fill="none" stroke-linecap="round"/>'
    g+=f'<text x="0" y="-160" font-family="Fira Sans" font-weight="900" font-size="38" text-anchor="middle" fill="{INK}">{lab}</text></g>'
    return g
def figp(x,y,s,mood): return fig(x,y,s,col=INK,mood=mood).replace('fill="#15151A"','fill="#F3ECDF"').replace('stroke="#15151A"','stroke="#F3ECDF"')
frame('B1',BG2, f'<rect x="470" y="300" width="140" height="60" rx="10" fill="{INK}"/><rect x="525" y="355" width="30" height="120" fill="{INK}"/><text x="540" y="290" font-family="Fira Sans" font-weight="900" font-size="34" text-anchor="middle" fill="{INK}">PAYCHECK</text>'
      +bucket(540,700,1.3,'',holes=3,water=0.35)+figp(260,1000,0.9,'sad')
      +cap(1380,['He','earned','*more','every','year.'],AC2,col=INK)+cap(1480,['Never','had','*money.'],AC2,col=INK))
frame('B2',BG2, ''.join(f'<g transform="translate(540,{560+i*170})"><rect x="-330" y="-60" width="660" height="120" rx="20" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/><text x="-290" y="16" font-family="Fira Sans" font-weight="800" font-size="46" fill="{INK}">{t}</text><text x="290" y="16" font-family="Fira Sans" font-weight="900" font-size="46" text-anchor="end" fill="#D9534F">{v}</text></g>' for i,(t,v) in enumerate([('Streaming x3','−$1.20/day'),('Delivery fees','−$3.50/day'),('“Just this once”','−$2.30/day')]))
      +cap(1300,['The','leak:','*$7','a','day.'],AC2,col=INK))
frame('B3',BG2, bucket(300,800,0.9,'$7/day: spent',holes=3,water=0.1)+f'<rect x="600" y="560" width="380" height="380" rx="30" fill="#6FB7E8" stroke="{INK}" stroke-width="8"/><text x="790" y="770" font-family="Anton" font-size="96" text-anchor="middle" fill="{INK}">$241K</text><text x="790" y="530" font-family="Fira Sans" font-weight="900" font-size="34" text-anchor="middle" fill="{INK}">$7/day invested</text>'
      +cap(1300,['30','years','at','an','*assumed','7%'],AC2,col=INK,size=64)+f'<text x="540" y="1380" font-family="Fira Sans" font-size="34" text-anchor="middle" fill="#6B6560">illustration, not a promise</text>')
# ---------- C: THE DEAL (what-if dilemmas) deep navy + electric yellow ----------
BG3,AC3='#0F1B3D','#FFE14D'
btn=f'<g transform="translate(540,700)"><ellipse cx="0" cy="40" rx="200" ry="70" fill="#7A1020"/><ellipse cx="0" cy="0" rx="200" ry="70" fill="#E8283F"/><text x="0" y="16" font-family="Anton" font-size="64" text-anchor="middle" fill="#FFFFFF">PRESS</text></g>'
frame('C1',BG3, btn+f'<text x="540" y="470" font-family="Anton" font-size="120" text-anchor="middle" fill="{AC3}">+$10,000</text>'
      +cap(1300,['Every','press:','*$10,000.'],AC3)+cap(1400,['But','*someone','forgets','you.'],AC3))
frame('C2',BG3, ''.join(fig(160+i*190,760+(i%2)*40,0.7,col=('#F2EFE8' if i!=2 else '#3A4A7A'),mood='flat') for i in range(5))
      +f'<text x="540" y="430" font-family="Anton" font-size="150" text-anchor="middle" fill="{AC3}">PRESS #37</text>'
      +cap(1300,['Your','*barista.','Your','*boss.'],AC3)+cap(1400,['Then','your','*brother.'],AC3))
frame('C3',BG3, f'<text x="540" y="760" font-family="Anton" font-size="230" text-anchor="middle" fill="#F2EFE8">?</text>'
      +f'<g font-family="Anton" font-size="90" text-anchor="middle"><text x="300" y="1050" fill="{AC3}">0</text><text x="540" y="1050" fill="{AC3}">1</text><text x="780" y="1050" fill="{AC3}">100</text></g>'
      +cap(1300,['How','many','times'],AC3)+cap(1400,['do','*you','press?'],AC3))
