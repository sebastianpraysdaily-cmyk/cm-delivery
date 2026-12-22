T=[
("AUTHORITY","They borrow a name you trust.",
 ["\"This is the IRS. This is your final notice.\"","\"I'm calling from Microsoft about your computer.\"","\"I know you better than you know yourself.\""],
 "They lean on a title instead of proof. Real authority doesn't mind you checking.",
 ["\"I'll call you back on the number printed on my card.\"","\"Then you won't mind me checking for myself.\""]),
("URGENCY","The clock is the argument.",
 ["\"You need to return this call immediately.\"","\"Do it in the next hour or it's gone.\"","\"If you loved me you wouldn't need to think about it.\""],
 "The deadline exists so you skip the thinking. Pressure is information.",
 ["\"If it's real, it'll still be real after I check.\"","\"I don't decide things on a timer.\""]),
("FEAR","Scared people don't ask questions.",
 ["\"There's a warrant out for your arrest.\"","\"Your account has been compromised.\"","\"You'll regret this for the rest of your life.\""],
 "The threat is bigger than the situation, and it shows up out of nowhere.",
 ["\"I don't make decisions scared. I'll get back to you.\"","\"I'm hanging up and calling the real office.\""]),
("SECRECY","They need you alone.",
 ["\"Don't tell anyone about this call.\"","\"Stay on the line, don't hang up.\"","\"Your friends don't understand us.\""],
 "Anyone who wants you cut off from the people who would stop you.",
 ["\"I run everything past someone I trust.\"","\"If I can't tell my family, the answer is no.\""]),
("CONTROL","They take the wheel, one small step at a time.",
 ["\"Press the Windows key and the letter R.\"","\"Go buy gift cards and read me the numbers.\"","\"Just give me your passwords, it's easier.\""],
 "Small, harmless-sounding steps that add up to access, money or passwords.",
 ["\"Nobody gets into my computer from a call I didn't make.\"","\"I don't share passwords. That's not personal, it's a rule.\""]),
("CONFUSION","Jargon so you stop asking.",
 ["\"It's your computer backbone, the administrative security services...\"","\"It's a routing verification on the federal system.\"","Arguments that circle until you forget the point."],
 "If you can't explain it back in one sentence, you are being steered.",
 ["\"Explain it so a kid would get it. In writing.\"","\"Let's go back to what I actually asked.\""]),
("GUILT","They make 'no' feel cruel.",
 ["\"Grandma, it's me. I'm in trouble, please don't tell Mom.\"","\"After everything I've done for you?\"","\"I guess I'll just deal with it alone.\""],
 "Your kindness is being used as the lever. Love doesn't come with an invoice.",
 ["\"I can care about you and still say no.\"","\"What's our family safe word?\""]),
("THE FLIP (DARVO)","You ask a question. Suddenly you're on trial.",
 ["\"So now I'm the bad guy?\"","\"I can't believe you'd accuse me of that.\"","\"You're always so dramatic.\""],
 "Deny, attack, then play the victim. You end up apologizing for noticing.",
 ["\"I'm not apologizing for asking a question.\"","\"We can talk about my tone after we answer the question.\""]),
]
css="""
@page{size:Letter;margin:0}
*{box-sizing:border-box}body{margin:0;font-family:'Inter',sans-serif;color:#1b1f24}
.pg{width:8.5in;height:11in;padding:.7in .75in;position:relative;page-break-after:always;overflow:hidden}
.dark{background:#071018;color:#eef3f7}
h1{font-family:'Anton',sans-serif;font-weight:400;letter-spacing:.5px;margin:0}
.kick{font-size:11pt;letter-spacing:3px;text-transform:uppercase;color:#46d6ff;font-weight:700}
.big{font-size:64pt;line-height:1;margin:.25in 0}
.sub{font-size:17pt;line-height:1.35;color:#c8d4dc;max-width:6in}
.ring{position:absolute;right:-1.2in;top:3.2in;width:5in;height:5in;border-radius:50%;border:2px solid #46d6ff33;box-shadow:0 0 0 30px #46d6ff0d,0 0 0 70px #46d6ff08}
.foot{position:absolute;bottom:.55in;left:.75in;right:.75in;font-size:9pt;color:#8a97a3;display:flex;justify-content:space-between}
.num{font-family:'Anton';font-size:14pt;color:#e0303f;letter-spacing:2px}
.tname{font-size:46pt;margin:.05in 0 .05in}
.tline{font-size:15pt;color:#5b6770;margin-bottom:.35in}
.lab{font-size:9.5pt;letter-spacing:2.5px;text-transform:uppercase;font-weight:800;color:#e0303f;margin:.28in 0 .1in}
.q{font-size:13.5pt;padding:.12in .18in;border-left:3px solid #e0303f;background:#f6f3f3;margin:.08in 0;font-style:italic}
.tell{font-size:14pt;line-height:1.45}
.say{font-size:14.5pt;padding:.14in .2in;border-radius:10px;background:#071018;color:#fff;margin:.1in 0;font-weight:600}
.say:before{content:'SAY: ';color:#46d6ff;font-weight:800;font-size:10pt;letter-spacing:2px}
p,li{font-size:12.5pt;line-height:1.55}
.card{border:2px dashed #9aa6af;border-radius:14px;padding:.3in;margin:.2in 0}
.cardd{background:#071018;color:#fff;border:none}
.rule{font-family:'Anton';font-size:30pt;letter-spacing:1px}
.line{border-bottom:1.5px solid #9aa6af;height:.42in;margin:.05in 0}
"""
pages=[]
pages.append("""<div class="pg dark"><div class="ring"></div><div class="kick">007socials · Field Guide</div>
<h1 class="big">THE<br>MANIPULATION<br>X-RAY</h1><div class="sub">The 8 tactics scammers and manipulators use. What they sound like, the tell, and exactly what to say back.</div>
<div class="foot"><span>Printable · Keep it by the phone</span><span>Educational guide, not legal or financial advice</span></div></div>""")
pages.append("""<div class="pg"><div class="kick" style="color:#e0303f">How to use this</div><h1 style="font-size:38pt;margin:.15in 0 .25in">Same playbook. Different costume.</h1>
<p>A fake IRS agent on the phone and a partner who flips every argument use the <b>same few moves</b>. Once you can name the move, it loses most of its power.</p>
<p>Each page covers one tactic:</p><ul><li><b>What it sounds like:</b> real-world lines you'll recognize.</li><li><b>The tell:</b> how to spot it in the moment.</li><li><b>Say this:</b> short lines that end the move without a fight.</li></ul>
<p>At the back: the <b>10-second rule</b>, a <b>family safe-word card</b>, a <b>wallet card</b>, and where to report a scam.</p>
<div class="card cardd"><div class="rule">THE ONE RULE</div><p style="color:#c8d4dc;font-size:14pt">If someone needs you to decide <b>right now</b>, <b>alone</b>, and <b>quietly</b>, the answer is no until you've checked.</p></div>
<p style="font-size:10.5pt;color:#6b7680;margin-top:.4in">If you're ever in danger, call 911. This guide is educational and isn't legal, financial or mental-health advice.</p></div>""")
ACTS=["Hang up. Look up the company's real number yourself and call that.", "Say you'll call back. Any real deadline survives a 10-minute check.", 'Hang up and call someone you trust before doing anything.', 'Hang up and tell a family member, out loud, right now.', "Never let a caller you didn't call steer your device, money or passwords.", 'Ask them to put it in writing. Then hang up and verify.', 'Ask for the family safe word. No word, no money.', 'Write down what you asked, word for word. Come back to it later.']
for i,(n,l,qs,tell,says) in enumerate(T,1):
    pages.append(f"""<div class="pg"><div class="num">TACTIC {i:02d} / 08</div><h1 class="tname">{n}</h1><div class="tline">{l}</div>
<div class="lab">What it sounds like</div>{''.join(f'<div class="q">{q}</div>' for q in qs)}
<div class="lab">The tell</div><div class="tell">{tell}</div>
<div class="lab">Say this back</div>{''.join(f'<div class="say">{s}</div>' for s in says)}
<div class="card" style="margin-top:.35in;border-color:#e0303f"><div class="lab" style="margin:0 0 .06in">If it's a call</div><div class="tell">{ACTS[i-1]}</div></div>
<div class="foot"><span>The Manipulation X-Ray</span><span>{i+2}</span></div></div>""")
pages.append("""<div class="pg dark"><div class="kick">Keep this by the phone</div><h1 style="font-size:54pt;margin:.2in 0">THE 10-SECOND RULE</h1>
<div style="font-size:24pt;line-height:1.7;margin-top:.3in"><b style="color:#46d6ff">1. HANG UP.</b> You're allowed to.<br><b style="color:#46d6ff">2. LOOK UP</b> the real number yourself.<br><b style="color:#46d6ff">3. CALL BACK</b> on that number.</div>
<p style="color:#c8d4dc;font-size:15pt;margin-top:.5in">Real banks, agencies and companies are fine with you doing this. Scammers are the only ones who panic when you hang up.</p>
<div class="foot"><span>The Manipulation X-Ray</span><span>11</span></div></div>""")
pages.append("""<div class="pg"><div class="kick" style="color:#e0303f">Family safe word</div><h1 style="font-size:38pt;margin:.1in 0 .15in">Pick one word. Tell no one else.</h1>
<p>If someone calls in a panic sounding like family ("I'm in jail," "I was in an accident," "don't tell Mom"), ask for the safe word. No word, no money.</p>
<div class="card"><b>OUR FAMILY SAFE WORD</b><div class="line"></div><b>Who knows it</b><div class="line"></div><div class="line"></div><b>If someone calls asking for money, I will call back:</b><div class="line"></div></div>
<p style="font-weight:700;margin-top:.3in">Cut-out wallet cards</p>
<div style="display:flex;gap:.25in"><div class="card cardd" style="width:3.4in;padding:.22in"><div class="rule" style="font-size:18pt">HANG UP · LOOK UP · CALL BACK</div><p style="color:#c8d4dc;font-size:11pt;margin:.08in 0 0">No gift cards. No remote access. No secrets. Ask for the safe word.</p></div>
<div class="card cardd" style="width:3.4in;padding:.22in"><div class="rule" style="font-size:18pt">THE 8 MOVES</div><p style="color:#c8d4dc;font-size:11pt;margin:.08in 0 0">Authority · Urgency · Fear · Secrecy · Control · Confusion · Guilt · The Flip</p></div></div>
<div class="foot"><span>The Manipulation X-Ray</span><span>12</span></div></div>""")
pages.append("""<div class="pg"><div class="kick" style="color:#e0303f">If it already happened</div><h1 style="font-size:38pt;margin:.1in 0 .25in">Move fast, and don't feel ashamed.</h1>
<ul><li>Call your bank or card company using the number on your card. Ask them to stop or reverse the payment.</li><li>Change passwords on email and banking, starting with email.</li><li>If someone got remote access to a computer, disconnect it from the internet and have it checked.</li><li>Report it (US): <b>reportfraud.ftc.gov</b> and, for online fraud, <b>ic3.gov</b>.</li><li>Tell family. Scammers count on embarrassment to keep victims quiet and target them again.</li></ul>
<div class="card cardd" style="margin-top:.5in"><p style="color:#fff;font-size:16pt;margin:0"><b>Smart, careful people get scammed every day.</b> These scripts are written by professionals and rehearsed thousands of times. Getting fooled isn't a character flaw. Staying quiet is the only real mistake.</p></div>
<div class="foot"><span>© 2026 007socials · Personal use only · Educational guide, not legal or financial advice</span><span>13</span></div></div>""")
html=f"<html><head><meta charset='utf-8'><style>@font-face{{font-family:Anton;src:url(file:///home/claude/x/a2/font/Anton.ttf)}}{css}</style></head><body>{''.join(pages)}</body></html>"
open('xray_field_guide.html','w').write(html); print(len(pages))
