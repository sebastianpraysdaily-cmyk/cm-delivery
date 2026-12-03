import json,random,os
d=json.load(open('eps/episodes.json'))
def ep(eid,hook,tag,music,h1,h2,items,mid,end):
    segs=[dict(id='h1',text=h1),dict(id='h2',text=h2)]
    for i,(name,gender,line,what,fix) in enumerate(items,1):
        n=['one','two','three','four','five'][i-1]
        segs.append(dict(id=f't{i}',text=f"Number {n}. {name.capitalize() if not name[0].isupper() else name}.",title=name.upper()))
        segs.append(dict(id=f'v{i}',text=line,voice2=True,label=name.upper()+':',gender=gender))
        segs.append(dict(id=f'a{i}',text=what))
        segs.append(dict(id=f'b{i}',text=fix))
        if i==2: segs.append(dict(id='m1',text=mid))
    segs.append(dict(id='e1',text=end,end=True))
    d[eid]=dict(hook=hook,tag=tag,music=music,end=[],soft=True,segs=segs)



ep('ep76',["EVERY PHRASE","LIARS USE","EXPLAINED"],"DARK PSYCHOLOGY","gnoss7",
 "Every liar has a tell. Usually it's one of these five sentences.","And number five is the one you've heard this week.",
 [("to be honest with you","M","To be honest with you, I wasn't even there.","Truthful people rarely announce they're being honest. The label is doing the work the facts can't.","Ignore the label. Listen to what comes right after it."),
  ("I swear on my life","F","I swear on my life, that's what happened.","When a story can't stand on its own, it borrows weight from an oath.","Check the story, not the swear."),
  ("let me tell you exactly","M","Okay. Let me tell you exactly what happened.","Rehearsed stories come out in perfect order. Real memories jump around.","Ask them to tell it starting from the end. Rehearsed versions fall apart."),
  ("why are you asking","F","Why are you even asking me that?","A question back buys them time to build an answer.","Wait. Repeat your question once, calmly."),
  ("I would never","M","I would never do something like that.","They defend their character, not the event.","Ask about what happened, not who they are.")],
 "But number three is how investigators catch people.","Watch what they do, not what they say. Because")
ep('ep77',["EVERY","MANIPULATOR PHRASE","EXPLAINED"],"DARK PSYCHOLOGY","gnoss2",
 "Every manipulator has a favorite move. These are the five sentences they use most.","And number five only shows up when you try to leave.",
 [("nobody else would","M","Nobody else would put up with you.","It's not an insult. It's a fence, built so you stop looking for the exit.","Plenty of people would. That's exactly why they say it."),
  ("big deal out of nothing","F","You're making a big deal out of nothing.","Your concern gets shrunk until you feel silly for having it.","If it matters to you, it's not nothing."),
  ("you owe me","M","After everything, you owe me this.","Every favor turns into debt you never agreed to.","A gift with a bill attached was never a gift."),
  ("only trying to help","F","I was only trying to help.","Any pushback now makes you look ungrateful.","You can thank the intention and still reject the action."),
  ("you'll regret this","M","Fine. Go. But you'll regret this.","Fear is the last tool, saved for when the others stop working.","A real goodbye doesn't come with a threat.")],
 "But number three is the one that sounds the most reasonable.","Spot the move, and it stops working. Because")
ep('ep78',["EVERY LIE","CHEATERS TELL","EXPLAINED"],"DARK PSYCHOLOGY","gymno3",
 "Every cheater tells the same five lies. Most people believe number one.","And number five is the one that hurts the most.",
 [("she's just a friend","M","Relax. She's just a friend.","Usually true for real friends. The tell is when they get defensive the moment you ask.","Real friendships survive a simple question."),
  ("my phone died","F","Sorry, my phone died all night.","A dead phone explains every missing hour at once.","Notice how often it dies, and when."),
  ("working late","M","I'm working late again tonight.","Work is the perfect alibi, because you can't check it.","Watch the pattern, not the single night."),
  ("you're being paranoid","F","You're being paranoid. Seriously.","Your instincts get relabeled as a problem with you.","Paranoia has no evidence. Gut feelings usually do."),
  ("it meant nothing","M","It meant nothing. I swear.","If it meant nothing, it shouldn't have been worth the risk.","What it meant to them matters less than what it cost you.")],
 "But number three is the one people believe the longest.","Trust what keeps happening, not what keeps getting explained. Because")
json.dump(d,open('eps/episodes.json','w'),indent=1)
# shots
pools={'ep76':['iago','judas','cheat','ensor','aic_mask','fortune','conjurer','vermeer_letter','aic_letter','narcissus','cain','aic_redon_eye','aic_mirror','goya_sleep'],
'ep77':['aic_chess','knight','iago','aic_head2','jealousy','laocoon','melencolia','school_athens','aic_crowd','aic_cards','aic_shadow','conjurer','cardsharps','saturn'],
'ep78':['vermeer_letter','aic_letter','narcissus','aic_mirror','jealousy','aic_window','hammershoi2','fortune','aic_munch','aic_mask','cheat','judas','aic_candle','iago']}
films=[f[:-4] for f in os.listdir('a2/broll')]
mv=['in','pan_l','pan_r','up','down','in']
pools.pop('_old',None)
for e,pool in [(k,v) for k,v in pools.items() if k in ('ep76','ep77','ep78')]:
    R=random.Random(e); sh={}; segs=d[e]['segs']; p=pool[:]; R.shuffle(p); pi=0
    def img():
        global pi
        x=p[pi%len(p)]; pi+=1; return [x,round(R.uniform(.42,.58),2),round(R.uniform(.38,.5),2),round(R.uniform(.6,.85),2),R.choice(mv)]
    fl=films[:]; R.shuffle(fl); fi=0
    for s in segs:
        k=s['id']
        if k=='e1': sh[k]=sh['h1'][:1]
        elif k.startswith('v'): sh[k]=[['film:'+fl[fi]]]; fi+=1
        elif k.startswith('t') or k=='m1': sh[k]=[img()]
        else: sh[k]=[img(),img()] if len(s['text'])>60 else [img()]
    json.dump(sh,open(f'eps/shots_{e}.json','w'))
print('ok')
