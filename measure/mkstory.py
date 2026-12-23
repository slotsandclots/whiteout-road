import json,re
G='/tmp/wr/data/'
def fnv(t):
    h=0x811c9dc5
    for b in t.encode(): h=(h^b)*16777619&0xffffffff
    return f'{h:08x}'
assert fnv('D|Is it always like this up here?')=='f6ada9bc'
aud=json.load(open('auditions.json'))['people'];aud=aud if isinstance(aud,dict) else {p.get('id',p.get('who')):p for p in aud}
hb=aud['harbour']['voice']
VO={
'player':'American man around forty, low and plain, worn out, slightly rough, close to the microphone, nothing theatrical.',
'walt':'Heavy American man of 58 from the Northeast, very gravelly, a smoker\'s voice, hoarse and tired, deep chest voice.',
'mara':'American woman of 34, an emergency nurse, clear and clipped, mid-low pitch, in control.',
'dale':'Big American man of 45, a hunting guide, loud chest voice, blunt, rough edges.',
'irene':'American woman of 67, a diner cook, warm, lived-in, slightly cracked voice.',
'vivian':'American woman of 41, polished, smooth, expensive-sounding low voice.',
'toby':json.load(open('toby.json'))['design']['toby_d2']['voice'],
'radio':'American woman of about 40, an emergency announcer, clear, level, official voice.','harbor_radio':hb}
# start of the line -> (direction, what is really said if it differs, loudness)
D={
"What's that mountain?":("A shy boy on a night bus wipes the window with his sleeve and sees something in the snow. Half to himself.",None,-19),
"Where?":("A big man woken up by a boy's question, not very interested.",None,-19),
"There. Behind the snow.":("The boy points, a bit surer, a bit more uneasy.",None,-19),
"There's no mountain that way":("A hunting guide starts out patient with a kid, then looks for himself and slows down on the last words.","There's no mountain that way, kid. That's... that's the coast.",-18),
"Hold on! Everybody":("A bus driver feels the wheels let go on ice. He screams it over his shoulder. His throat tears, the voice rasps and cracks and he runs out of breath.",None,-13),
"Hey. You, in the belt":("A nurse crawls through a wreck to somebody hanging in a seat belt, out of breath, keeping her voice down. She breathes out before 'Good', then hurries them.","Hey. Hey, you, in the belt. Can you feel your hands? Good. Okay. Then unclip it, and come on.",-17),
"Is that everybody?":("A nurse in the snow looking from face to face, breathing hard, afraid of the answer.",None,-17),
"Everybody who made it.":("A big man who has just been inside and seen the others. Flat, doesn't look at her.",None,-18),
"Where's the lady in the green":("A shy boy, shivering, watching somebody walk away.","Where's... where's the lady in the green coat going?",-17),
"Ma'am? Ma'am!":("A man calling after a woman walking into the trees, first politely, then loud.",None,-15),
"She's in shock.":("A nurse says it to the others, then shouts across the snow.",None,-15),
"She's not even shivering.":("An old woman with chattering teeth notices something wrong. Quiet.",None,-19),
"What's over there?":("A shy boy, small voice, not sure he wants to know.",None,-19),
"Nothing. It's just woods":("A hunting guide answers too fast, then hears himself.","Nothing. It's... it's just woods, all the way to the coast.",-18),
"I don't see anybody. But":("A man looking through a car window, breath steaming, glad about the engine and not about the rest.",None,-17),
"Nobody's coming back for this":("A man with his hand on a car door counts the people behind him and wishes he hadn't.","Nobody's coming back for this. The keys are in it. But... we won't all fit.",-17),
"Then some of us are walking":("A blunt man says what everybody is thinking. No cruelty, just tired.",None,-17),
"The bus is sliding!":("A nurse shouts as metal groans behind her.",None,-14),
"Walt's still in there":("A man already running, shouting over his shoulder.",None,-14),
"She's going! The nose":("A big man bellows from outside a bus that is tipping.",None,-13),
"One more. Quickly!":("A man inside a tipping bus, panting, grabbing things.",None,-15),
"Canned food. Crackers.":("A man rummaging in the dark, out of breath. He stops for a moment at the lunchbox.","Canned food. Crackers. This is... this is a kid's lunchbox. Take it all.",-18),
"I'm going to pull on three":("A man with his arms round a trapped driver, trying to sound calmer than he is.",None,-17),
"Just do it. Do it!":("A trapped man through clenched teeth, a real cry of pain at 'Ah', then sobbing breaths of relief. The thank you is almost gone.","Just do it. Do it! Aah! My legs! Okay. Okay... I'm out. Thank you.",-15),
"Got the first-aid kit":("A man in a hurry who finds one good thing.",None,-17),
"This crate's from":("A man dragging something heavy, short of breath.",None,-17),
"It's coming. Hold the can":("A man sucking gas through a hose, spitting, careful, cold hands.",None,-18),
"Blankets, a jack":("A man throwing things out of a hatch, breathless, a little hope.",None,-17),
"The last ferry will leave Port Ansel at":("A tired announcer reading an evacuation notice for the hundredth time.",None,-17),
"Okay. There's gas on the way":("A man bent over a radio, whispering so he doesn't miss any of it, then turning to the others.",None,-18),
"Leave it! Get out":("A man screaming at people inside a bus as it goes over.",None,-13),
"One at a time. Watch":("A man helping cold people down to a car, tired and careful.",None,-17),
"That's every seat":("A man who has to say it to people's faces. He nearly can't finish.","That's every seat. There's... there's no more room. I'm sorry.",-18),
"This weighs a ton":("A man heaving a case into a trunk, annoyed.",None,-17),
"You won't regret it.":("A smooth woman, relieved and hiding it.",None,-18),
"Do you have any idea what":("A smooth woman whose voice slips, furious and frightened.",None,-16),
"No. What's in it?":("A tired man who has had enough.",None,-17),
"Nothing you'd believe.":("A woman looking at a case in the snow, suddenly quiet.",None,-20),
"That's all of us. Look":("A man at the wheel, relieved, then he sees the woman between the trees.","That's all of us. Look... in the trees. She's still walking.",-19),
"No. Just drive.":("A man alone in a car talking to himself, voice shaking.",None,-19),
"This is Port Ansel. The ferry's":("A harbor man alone in a radio room at night. Kind, very tired. He lowers his voice at the warning, and he knows how it sounds.",None,-17),
"Hey! I'm still in here":("A trapped bus driver shouting through a broken windscreen, pain under it.",None,-14),
"You got me out of there. Let":("A hurt older man who doesn't like asking, looking at his hands.",None,-17),
"You pulled me out of there. What":("A hurt older man who understands too late. Not loud.",None,-18),
"I couldn't let you go over":("A man defending himself and not believing it.",None,-18),
"So you're leaving me here instead":("Bitter, very quiet, breath shaking with cold.",None,-19),
"What did you like about driving":("A man making talk by a fire, honestly curious.",None,-18),
"The last kid. Every day":("An older man warming up as he remembers, a smile in the voice, then done.",None,-18),
"Are they all home?":("A man half asleep on his feet in the snow, slow, far away.",None,-19),
"Not yet. You've still got":("A man talking very gently to a sleepwalker.",None,-19),
"Then what am I doing out here":("He wakes up in the middle of it, confused, then gruff.",None,-17),
"We hear you, Walt!":("A nurse calling to a trapped man, then turning to the people beside her.",None,-15),
"I'm a nurse. If somebody":("A nurse who hates that she has to sell herself for a seat. Steady.",None,-17),
"Then say it. Say you're":("A nurse, cold and hurt, making him look at her.",None,-17),
"I'm leaving you here.":("A man who can barely say it.",None,-19),
"Do you ever get to stop":("A man by a fire, quiet, liking her.",None,-18),
"No. If somebody says":("A nurse laughs a little at herself, tired.",None,-18),
"Where? Who's hurt?":("A sleepwalker who hears one word that matters. Slow, then sharper.",None,-18),
"I am. I need a nurse.":("A man lying to save somebody, close to tears.",None,-18),
"Sit down. Sit down, I'm":("A nurse on habit, warm and quick, then she notices the snow and gets scared.",None,-17),
"We're all hurt. We can't":("A big man in the cold, practical, teeth chattering.",None,-16),
"I know every road between":("A guide stating a fact, too proud to say please.",None,-17),
"You'll be lost by tomorrow":("A big man, angry because he is afraid.",None,-16),
"Maybe.":("A man who isn't sure he is right.",None,-20),
"Why do you still go up":("A man by a fire, careful with the question.",None,-18),
"Because people get lost":("A rough man who doesn't talk about himself. The last sentence costs him something.",None,-18),
"Lost where? Who's lost?":("A sleepwalker in a storm, slow and heavy, still wanting to help.",None,-18),
"You are. Come this way.":("A man with a hand held out in a storm, gently.",None,-18),
"Huh. Those are my tracks":("He looks down and slowly understands. The last sentence is frightened.",None,-18),
"There's food on that bus":("An old cook with a wheeze, thinking ahead while others panic.",None,-17),
"I've got a bad chest":("An old woman being honest when it could cost her the seat. A small cough before she starts the second sentence.",None,-17),
"It's all right, hon.":("An old woman making it easy for him. She means it and she is scared.",None,-18),
"Irene, I'm sorry.":("A man who can't look at her.",None,-19),
"Just go. Before I":("An old woman holding herself together for one more sentence.",None,-19),
"I know.":("A man driving away, almost nothing left of his voice.",None,-21),
"What do you dream about, Irene":("A man on night watch, kindly.",None,-19),
"My stove. Forty years":("An old woman chuckling at herself, a bit hoarse.",None,-18),
"Oh, no. Oh, the stove.":("An old woman in the snow, asleep, upset like a child.",None,-18),
"All of them. Come and look":("A man playing along so she'll follow him.",None,-18),
"Hon, it's the middle of":("She wakes up, cross first, then small and frightened.",None,-18),
"I can go back in and get it":("A shy boy who wants to be useful, too fast, frightened of being told yes.",None,-17),
"Please. I'm fifteen.":("A boy trying hard not to cry in front of strangers.","Please. I'm fifteen. I don't... I don't know how to do this by myself.",-18),
"But there's a seat right there":("A boy who thinks it must be a mistake.",None,-18),
"I know. I'm sorry.":("A man ashamed of himself.",None,-19),
"You're just going to leave":("A boy, voice breaking in the middle, disbelief.",None,-17),
"Shut the door.":("A man who has to be hard or he will change his mind.",None,-18),
"I'm sorry.":("A man alone, whispering at a closed window.",None,-21),
"Who's at home, Toby?":("A man on night watch, kindly.",None,-19),
"My sister. She's eight.":("A shy boy smiling as he talks about her, then homesick.",None,-19),
"Is she still standing up":("A boy asleep on his feet in the snow, slow, no fear.",None,-19),
"She won't sit down until":("A man fighting to keep his voice calm.",None,-18),
"I'm coming. I'm coming.":("A boy waking up in the snow, out of breath, then suddenly cold and scared.",None,-18),
"There's a car down there":("A smooth woman, wary, noticing it before anybody else.",None,-18),
"I talk for a living":("A smooth woman making a deal while she shivers.",None,-17),
"Everybody wants something":("A smooth woman bargaining, the panic just under it.",None,-17),
"There's no room.":("A tired man, final.",None,-18),
"Then you'd better hope":("A smooth woman, icy, quiet.",None,-18),
"Is Vivian your real name":("A man by a fire, only half joking.",None,-18),
"No. I haven't told":("A guarded woman surprised into the truth.",None,-19),
"What's your real name?":("A man in a storm, close, urgent and soft.",None,-18),
"It's Denise. It's Denise.":("A sleepwalker finds her own name. The polish is gone, she sounds younger.",None,-18),
"It's freezing out here, Denise":("A man leading somebody by the hand.",None,-18)}
R=" It is a real moment caught on a microphone, not a performance: uneven, breathing, no announcer clarity."
L=[]
def walk(x,src):
    if isinstance(x,dict):
        for v in x.values(): walk(v,src)
    elif isinstance(x,list):
        for v in x: walk(v,src)
    elif isinstance(x,str) and x.startswith('@') and '{' not in x: L.append((*x[1:].split(' ',1),src))
walk(json.load(open(G+'opening_wreck.json')),'opening_wreck.json')
for c in json.load(open(G+'companions.json')):
    if c['id'] in VO:
        for k in('look','ask','refused','matters'): walk(c.get(k),'companions.json '+c['id']+' '+k)
m=re.search(r'"@harbor_radio (This is Port Ansel\.[^"]*)"',open(G+'config.json').read());L.append(('harbor_radio',m[1],'config.json'))
jobs=[];used=set();seen=set();skip=[]
SAMPLE={"What's that mountain?","There's no mountain that way","Hold on! Everybody","Where's the lady in the green","Just do it. Do it!","That's every seat","It's all right, hon.","Then say it. Say you're","It's Denise. It's Denise.","This is Port Ansel. The ferry's"}
for who,t,src in L:
    who={'you':'player','us':'player','alone':'player'}.get(who,who)
    if who not in VO: skip.append((who,t));continue
    if (who,t) in seen: continue
    seen.add((who,t))
    k=[k for k in D if t.startswith(k)];k=max(k,key=len) if k else None
    assert k,(who,t)
    used.add(k);d,s,db=D[k]
    jobs.append(dict(id=f'{who}_{fnv("D|"+t)}',who=who,voice_text=VO[who],text=s or t,line=t,source=src,direction=d+R,dbfs=db,direct=True,sample=k in SAMPLE))
print('unused',set(D)-used,'skipped',skip,len(jobs),sum(j['sample'] for j in jobs),sum(len(j['text']) for j in jobs))
refs={w:w+'.wav' for w in VO if w!='harbor_radio'};refs['harbor_radio']='harbour.wav'
json.dump(dict(note='The Sleeper story, wip/roguelike-test 4d0c4b3f: the opening, look/ask/refused/matters of the six, the radio warning. Record in full only after the playtester has passed the text. "line" is the text in the game and gives the file name; "text" is what is really said.',refs=refs,jobs=jobs),open('story.json','w'),indent=1,ensure_ascii=False)
