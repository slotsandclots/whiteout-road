import json,collections
R='/home/claude/whiteout-road/data/'
def load(f): return json.load(open(R+f),object_pairs_hook=collections.OrderedDict)
raw=open(R+'events_more.json').read(); print(repr(raw[:60]))
ev=load('events_more.json')
ev=[e for e in ev if not e['id'].startswith('g_')]
def out(text,see,fx,w=1,cine='scene',**k): return dict(text=text,see=see,fx=fx,w=w,cine=cine,**k)
def res(r,n): return dict(op='res',res=r,n=n)
def mor(n): return dict(op='morale',n=n)
IN=lambda extra='You stopped for {left}.':[dict(op='join',who='left'),dict(op='mark',id='guestIn',text=extra),dict(op='came',id='guestIn',text='{left} rode with you after that.')]
LEFT=lambda t,m='guestLeft':[dict(op='leave',who='left'),dict(op='mark',id=m,text=t)]
HALF=dict(op='loseHalf',res=['food','water'])
FULL=lambda free,full:[{'if':{'freeSeat':True},'text':free},{'if':{'freeSeat':False},'text':full}]
CREW=lambda free,alone:[{'if':{'minCompanions':1},'text':free},{'if':{'maxCompanions':0},'text':alone}]
def guest(id,title,text,see,take,squeeze,others,room='Half the food and half the water.'):
    cs=[dict(id='take',label=take[0],hint=take[1],requires=dict(freeSeat=True),outcomes=take[2]),
        dict(id='squeeze',label='Throw out supplies until there is room',hint=room,requires=dict(freeSeat=False),hideIfLocked=True,
             outcomes=[out(squeeze[0],squeeze[1],[dict(op='loseHalf',res=['food','water'])]+IN('You threw out half of what you had to make room for {left}.')+squeeze[2])])]
    ev.append(dict([('id','g_'+id),('deck','road'),('title',title),('stage','roadside'),('if',dict(guest=id)),('meets','guest'),('weight',1),('actor',None),('text',text),('see',see),('choices',cs+others)]))

guest('priya','The pole',[
 '@other|random There\'s somebody walking in front of us. She\'s sticking a pole in the road.',
 '@alone Is that a person? What\'s she doing with that pole?',
 '@priya Seven. Eight. Stop! Stop the car!',
 '@you I nearly hit you!',
 '@priya You nearly went off the edge. I\'m Priya, I\'m patrol. The road\'s over here. It\'s under me.'],
 'A woman in a patrol jacket walks ahead of the headlights, pushing a long pole into the snow at every step. The road markers stop here.',
 ('Tell her to get in','She knows snow. One more person eats and drinks.',[out([
  '@you Can you do that from in here?',
  '@priya I can tell you when to be scared. Go left. More left.',
  '@other|random|you Where did you walk from?',
  '@priya A lodge. I closed the slope above it, and somebody took my rope down.',
  '@you How many people?',
  '@priya I\'m still counting. Left.'],'She gets in with the pole across her knees and her face close to the windshield.',IN()+[mor(1)])]),
 (['@you The boxes are going out. Get in.','@priya That\'s your water.','@you Then find us a short way.','@priya There\'s short, and there\'s road. Pick.'],'Boxes in the snow. She climbs in where they were, and the pole goes in after her.',[]),
 [dict(id='follow',label='Follow her, one step at a time',hint='Slow, and slow takes gas. She stays behind.',requires=dict(res=dict(fuel=1)),outcomes=[out([
   '@priya There. You\'ve got a rail on both sides from here. That\'s road.',
   {'if':{'freeSeat':True},'text':['@you Aren\'t you getting in?','@priya You didn\'t ask. No, go. I\'ve got to do the next bit anyway.']},
   {'if':{'freeSeat':False},'text':['@you I don\'t have a seat. I\'m sorry.','@priya I can count. Go. I\'ve got to do the next bit anyway.']}],'The headlights crawl along behind her until a guard rail comes up out of the snow. She waves the car past.',
   [res('fuel',-1),mor(-1)]+LEFT('{left} found you the road. You drove on without her.','guestPriya'))]),
  dict(id='round',label='Drive around her',hint='You can\'t see the edge. Half the time you will find it, and damage the car.',outcomes=[
   out(['@you Hold on. I think there\'s room on the left.','@us There. See? Road.','@alone There. That\'s road.','@priya Nine. Ten.'],'The car goes by her with a hand\'s width to spare. She does not look up from the pole.',[mor(-1)]+LEFT('You drove around {left} in the snow.'),cine='vignette'),
   out(['@you Hold on. I think there\'s room on the...','@priya I said! I said that\'s not road!','@you It\'s only the wheel. It\'s up. It\'s up.'],'The left side drops. Something under the car hits rock before the tires find a grip again.',[dict(op='car',n=-1),mor(-1)]+LEFT('You drove around {left} in the snow.'))])])

guest('gus','A fire in the snowcat',[
 '@other|random There\'s a fire in that snowcat. Inside the cab.',
 '@alone That snowcat\'s on fire. No. Somebody\'s lit a fire in it.',
 '@gus It\'s only the seat! Gus Lindqvist. I\'m quite all right!',
 '@you You\'re soaked through.',
 '@gus Yes, well. It was a boiler room, and then it was a lake. You\'ve a knock in that engine, did you know?'],
 'A snowcat stands across half the road with its tracks frozen in. An old man stands at the open door of the cab, holding his hands to a small, neat fire of foam and springs.',
 ('Get him out of there','He is 62 and wet to the waist, so he comes in sick and will need medicine. He can fix an engine.',[out([
  '@you Come on. Leave the fire.',
  '@gus I\'ll just put it out. You should never leave one going. There. Would you pop the hood for me?',
  '@other|random|you You can\'t feel your fingers.',
  '@gus They know the way.'],'He stamps out the fire before he will leave it. Then he bends over the engine with both sleeves dripping.',IN()+[dict(op='car',n=1),dict(op='hurt',who='left',kind='sick')])]),
 (['@you Half of this can stay here. Get in.','@gus Oh, now, I don\'t need all that room. I\'ll fold up.','@you Get in, before I start reading the labels.'],'Cans and jugs stand in a row beside the snowcat. He climbs in with his knees up and his hands under his arms.',[dict(op='hurt',who='left',kind='sick')]),
 [dict(id='trade',label='Give him food, and ask about the knock',hint='Two food. He fixes the car, and stays here.',requires=dict(res=dict(food=2)),outcomes=[out([
   '@gus It\'s your fan belt. It was your fan belt. Now it\'s two feet of hose and a hinge.',
   '@you There\'s soup in the bag. The lid\'s tight, you\'ll have to...',
   '@gus Go on, go on. I\'ve got the other seat yet.'],'He shuts the hood with his elbow. The bag of tins stands on the snowcat\'s track, where he can see it.',[res('food',-2),dict(op='car',n=1)]+LEFT('{left} fixed your car. You left him two cans and drove on.','guestGus'))]),
  dict(id='pass',label='Wave, and drive on',outcomes=[out([
   '@you He says he\'s all right.',
   '@other|random He\'s burning the seats.',
   '@gus Mind that knock!'],'He holds up one hand in the window, with the fire behind it.',[mor(-1)]+LEFT('{left} said he was all right. You drove on.'),cine='vignette')])],room='Half the food and half the water. He comes in sick, and will need medicine.')

guest('holt','Hold for the convoy',[
 '@holt Halt! Engine off! Is it just you? Is it just the one car?',
 '@us It\'s just us.', '@alone It\'s just me.',
 '@holt Corporal Holt. I thought you were them. They\'ll be back for the barrier. It\'s signed for.',
 '@other|random How long has he been standing there?',
 '@alone How long have you been standing here?',
 '@holt Since they stepped over me.'],
 'A soldier stands at a striped barrier with nothing on either side of it. The barrier would be easy to drive around.',
 ('Tell him to get in','He knows engines. If there is shooting, he may run.',[out([
  '@you Nobody\'s coming back. Get in the car.',
  '@holt I can\'t leave the barrier.',
  '@you Then bring it.',
  '@holt No. No, it\'s fine there. It\'s... Can I sit by a door?'],'He lifts the barrier for the car, walks through after it, and lowers it again behind him.',IN()+[mor(1)])]),
 (['@you I\'m making room. Take that end.','@holt You\'re throwing out food for me?','@you Is there something wrong with you?','@holt No, sir. Ma\'am. No.'],'He carries the boxes out himself and stacks them square, beside the barrier.',[dict(op='bond',who='left',n=1)]),
 [dict(id='relieve',label='Tell him he is relieved',hint=FULL('He comes with you.','He comes with you. Half the food and half the water go out to make room.'),requires=dict(skill='negotiator'),outcomes=[dict([('if',{'freeSeat':True})],**out([
   '@actor|you Corporal. How long have you been on your own?',
   '@holt I stopped looking at the watch.',
   '@actor|you You held it, Holt. You\'re relieved. Fall out.',
   '@holt Is that... Can you do that?',
   '@actor|you I just did.'],'He looks at the barrier for a while. Then he takes off his helmet and leaves it hanging on the end.',IN('You told {left} he was relieved.')+[dict(op='bond',who='left',n=2)])),
   dict([('if',{'freeSeat':False})],**out([
   '@actor|you Corporal. How long have you been on your own?',
   '@holt I stopped looking at the watch.',
   '@actor|you You held it, Holt. You\'re relieved. Fall out, and help us with these boxes.',
   '@holt Is that... Can you do that?',
   '@actor|you I just did.'],'He stacks the boxes square beside the barrier. Then he takes off his helmet and leaves it hanging on the end.',[HALF]+IN('You told {left} he was relieved, and threw out half of what you had.')+[dict(op='bond',who='left',n=2)]))]),
  dict(id='fuel',label='Ask what the army left behind',hint='Gas for the car, and he goes on standing here.',outcomes=[out([
   '@holt There\'s a can under the tarp. It\'s signed for.',
   '@you I\'ll sign for it.',
   '@holt If you pass them. If you see trucks. Would you say I\'m still at the barrier?'],'A green can comes out from under a tarp. You write a name in a wet notebook, under a lot of empty lines.',[res('fuel',2),mor(-1)]+LEFT('You signed for the gas, and left {left} at the barrier.','guestHolt'))]),
  dict(id='pass',label='Drive around the barrier',outcomes=[out([
   '@holt Wait. Is that your engine? Are you leaving?',
   '@you I have to go. I\'m sorry.',
   '@holt Carry on, then. That\'s all right. Carry on.'],'The car goes around the end of the barrier. In the mirror he is putting it straight.',[mor(-1)]+LEFT('You drove around {left} and the barrier.'),cine='vignette')])])

guest('lucille','Anything left in there',[
 '@other|random Somebody\'s in that car. No, she\'s in the next one. She\'s doing all of them.',
 '@alone There\'s somebody going through those cars. One after the other.',
 '@lucille That one\'s empty. That one\'s empty. Yours is running, so I guess you\'re still using it.',
 '@you Whose are these?',
 '@lucille Not mine. I\'m Lucille, I just do the glove boxes.'],
 'Eleven cars stand along the shoulder, nose to tail, snowed in up to the door handles. A woman with a crowbar and a flashlight is working her way down the line.',
 ('Ask her to come along','She finds things. She also has pills, and counts them.',[out([
  '@you There\'s a seat. What\'s in the bag?',
  '@lucille Peaches. Batteries. Somebody\'s good gloves. And those are mine, those stay in my pocket.',
  '@other|random|you What are they?',
  '@lucille They\'re for my back.'],'She drops a sack of cans on the floor of the car and sits with her boots on it.',IN()+[res('food',2),dict(op='item',item='flashlight')] )]),
 (['@you Give me a hand. This has to go.','@lucille You\'re going to leave that? In the road? Good cans?','@you It\'s that or you.','@lucille I\'d have left me.'],'She cannot help looking back at the boxes until they are out of sight.',[]),
 [dict(id='trade',label='Trade her water for food',hint='Two water for three food.',requires=dict(res=dict(water=2)),outcomes=[out([
   '@lucille Two jugs. Okay. That\'s corn, that\'s corn, and that one lost its label.',
   '@you Where will you sleep?',
   '@lucille I\'ve got eleven cars.'],'The cans change hands through the window. She puts the water in the nearest trunk and shuts it with care.',[res('water',-2),res('food',3)]+LEFT('You traded with {left}, and left her with the cars.','guestLucille'),cine='vignette')]),
  dict(id='pass',label='Keep moving',outcomes=[out([
   '@lucille Wait. Whoa, wait, which way are you going?',
   '@you To the coast.',
   '@lucille Huh. That\'s where they were all going.'],'She stands in the road with the flashlight pointed at the ground. All eleven cars face the same way as yours.',[mor(-1)]+LEFT('You left {left} with the empty cars.'),cine='vignette')])])

guest('sam','You\'re passing me now',[
 '@sam This is Sam Whitlock. And if you\'re on the county road tonight, you\'ll pass me in about a minute. I\'m in the white van. I\'d love it if you didn\'t.',
 '@other|random That was the radio. The radio just said that.',
 '@alone Did the radio just say that?',
 '@you There\'s a white van.',
 '@sam That was you. You went by. That\'s all right. People do.'],
 'A white van with a mast on its roof sits in a turnout. One small light is on inside. The voice comes from the car radio.',
 ('Back up, and open the van','Very sick, and due on a dialysis machine. He will need medicine. People open doors for that voice.',[out([
  '@sam Oh. Oh, hello. I\'m on the air. Say hello.',
  '@you Hello.',
  '@sam That\'s the first one tonight. You\'ll have to lift me. It\'s my ankles.',
  '@other|random|you Who were you talking to?',
  '@sam You, it turns out.'],'Headphones, a blanket, a thermos lid with ice in it. The van\'s light goes out behind you and the car radio goes quiet.',IN('You heard {left} on the radio, and backed up.')+[mor(2),dict(op='hurt',who='left',kind='sick')])]),
 (['@you Hold the door. I\'m making room.','@sam Is that your water? Don\'t do that. I\'m not allowed much water.','@you Then you\'ll be cheap to feed.'],'The jugs go out into the turnout one by one. The voice counts them, softly, out of habit.',[dict(op='hurt',who='left',kind='sick'),mor(1)]),
 [dict(id='med',label='Leave medicine in the van',hint='One medicine. You will have company on the radio for a while.',requires=dict(res=dict(med=1)),outcomes=[out([
   '@sam Somebody stopped just now. I won\'t say who. I\'d like to play them something.',
   '@other|random It\'s for us.',
   '@you Turn it up.'],'The mast light blinks in the mirror. A slow record plays, and lasts nearly to the next town.',[res('med',-1),mor(2)]+LEFT('You left {left} medicine, and listened until it faded.','guestSam'))]),
  dict(id='pass',label='Keep driving, and leave it on',outcomes=[out([
   '@sam It\'s ten past nine. This is Sam Whitlock.',
   '@other|random It was ten past nine before.',
   '@you Leave it on.'],'The voice goes on reading the weather until the hills take it.',[mor(-1)]+LEFT('You heard {left} on the radio, and drove by.'),cine='vignette')])],room='Half the food and half the water. He comes in sick, and will need medicine.')

guest('agnes','The number nine',[
 '@agnes Is this the number nine?',
 '@you Ma\'am, there aren\'t any buses.',
 '@agnes There\'s a timetable, dear. Agnes Bello, for the coast. I\'ve been very patient.',
 '@other|random Is it me, or does she clink?',
 '@alone What have you got in there? It clinks.',
 '@agnes That\'s only my handbag.'],
 'An old woman sits upright in a bus shelter with a large handbag on her knees. The snow has drifted up to the seat on either side of her.',
 ('Tell her this is the number nine','She was a pharmacist for 44 years. She is lying about the bag.',[out([
  '@you This is the number nine.',
  '@agnes You\'re late.',
  '@you It\'s the snow.',
  '@agnes It\'s always the snow. Here. You look like a person with a headache.'],'She pays her fare. It is a full bottle, with somebody else\'s name on the label.',IN('You told {left} you were the number nine bus.')+[res('med',1)])]),
 (['@you One minute, ma\'am. I\'m just making room.','@agnes You don\'t throw food off a bus.','@you It\'s a very full bus.','@agnes Then you\'ll want something for your head.'],'She waits while the boxes go into the drift, holding out a bottle of pills where a ticket would be.',[res('med',1)]),
 [dict(id='bag',label='Take the bag',hint=CREW('It is medicine. Everybody will watch you do it.','It is medicine. She will watch you do it.'),outcomes=[out([
   '@agnes That\'s private. That\'s private, that\'s not even mine!',
   '@other|random Give it back to her.',
   '@you There\'s morphine in here. There\'s enough for a ward.',
   '@agnes I was putting it straight. I was going to put it all straight.'],'The strap breaks. She keeps hold of the piece that is left, and goes on sitting there with it.',[res('med',3),mor(-2),dict(op='bond',who='all',n=-1)]+LEFT('You took the bag from {left}, and left her in the shelter.','guestAgnes'))]),
  dict(id='pass',label='Say it isn\'t, and drive on',outcomes=[out([
   '@you No, ma\'am. This isn\'t the number nine.',
   '@agnes Then I\'ll wait. There\'ll be one behind you. There generally is.',
   '@other|random There\'s nothing behind us.'],'She leans out a little, to see past the car.',[mor(-1)]+LEFT('{left} asked if you were the bus. You said no.'),cine='vignette')])],room='Half the food and half the water. She has something in that bag.')

guest('joss','My brother\'s right behind me',[
 '@joss Hi! Hey! It\'s fine, I\'m not alone. My brother\'s right behind me.',
 '@you I don\'t see anybody.',
 '@joss My sister. She\'s slow. She\'s got the map.',
 '@other|random There\'s one set of footprints.',
 '@alone There\'s only one set of footprints.',
 '@joss So you\'ve got room, is what I\'m hearing. I\'m Joss. That part\'s true.'],
 'A young person in a borrowed coat walks backward along the road with a thumb out. One line of footprints leads away behind them.',
 ('Say yes, brother or no brother','You know nothing true about this one. Good at finding things.',[out([
  '@you Get in. Both of you.',
  '@joss Ha. Okay. So it\'s just me.',
  '@you I know.',
  '@joss I brought sandwiches. They\'re not mine. It\'s a long story, and I haven\'t made it up yet.'],'The coat has a hospital laundry mark on the collar. The pockets are full of vending machine food.',IN()+[res('food',2)])]),
 (['@you I\'d have to throw things out.','@joss You\'d do that? For me and my sister?','@you For you.','@joss Yeah. Okay. For me.'],'The boxes go out onto the road. The talking stops, for the first time, until they are all out.',[dict(op='bond',who='left',n=1)]),
 [dict(id='truth',label='One true thing first, then you can get in',hint=FULL('You may just get another story, and nobody gets in.','You may just get another story. If it is true, half the food and half the water go out to make room.'),outcomes=[
   dict([('if',{'freeSeat':True})],**out(['@joss I walked across a lake. There was a truck on it with the lights on. Then there wasn\'t.','@you Get in.','@joss That one\'s true.','@you I know. Get in.'],'It comes out quickly, and there is no joke at the end of it.',IN('You asked {left} for one true thing, and got it.')+[dict(op='bond',who='left',n=2)],w=2)),
   dict([('if',{'freeSeat':False})],**out(['@joss I walked across a lake. There was a truck on it with the lights on. Then there wasn\'t.','@you Hold these. I\'m making room.','@joss That one\'s true.','@you I know. That\'s why I\'m making room.'],'It comes out quickly, and there is no joke at the end of it. The boxes go out onto the road.',[HALF]+IN('You asked {left} for one true thing, got it, and threw out half of what you had.')+[dict(op='bond',who='left',n=2)],w=2)),
   out(['@joss One true thing. I\'m allergic to bees.','@you Try again.','@joss You know what? I\'ll wait for my brother.'],'The smile stays on. The thumb goes out again, at a road with nothing on it.',[mor(-1)]+LEFT('You asked {left} for one true thing, and drove on without it.','guestJoss'))]),
  dict(id='pass',label='Say you hope they catch up, and go',outcomes=[out([
   '@you I hope they catch up with you.',
   '@joss Who? Oh. Yeah! Any minute!',
   '@other|random There\'s two of them now. No. No, it\'s just the one.'],'A wave in the mirror. The road behind is hard to see.',[mor(-1)]+LEFT('{left} said there was a brother coming. You drove on.'),cine='vignette')])])

guest('tove','Forty-one trucks',[
 '@tove You rotten, useless, stinking... Don\'t just sit there with your lights in my eyes!',
 '@you Are you hurt?',
 '@tove I\'m Tove Halvorsen, and I\'m embarrassed! Forty trucks I\'ve pulled out of holes! Forty! And this one\'s mine!',
 '@other|random It\'s half under the ice.',
 '@alone It\'s half under the ice.',
 '@tove I can see that. That tire of yours is soft.'],
 'A tow truck hangs nose down in a flooded ditch, with ice closing around the hood. A woman stands behind it, kicking the tailgate.',
 ('Tell her to forget the truck and get in','She fixes cars. She also starts fights.',[out([
  '@you It\'s gone. Get in.',
  '@tove Don\'t you tell me it\'s gone. It was a good truck. Shove over, I want to look at that tire.',
  '@other|random|you You\'re bleeding.',
  '@tove Not much. Not as much as the truck.'],'She takes one wrench off the truck, throws the rest at it, and gets down on her knees beside your wheel.',IN()+[dict(op='car',n=1)])]),
 (['@you Stop kicking it and help me clear a seat.','@tove That\'s good water.','@you So was yours.','@tove Ha! You can drive.'],'She slings the jugs into the ditch after the truck, harder than she needs to.',[]),
 [dict(id='pull',label='Hook up, and pull her truck out',hint='One gas. About one time in three the chain snaps, and hurts somebody.',requires=dict(res=dict(fuel=1)),outcomes=[
   out(['@tove Slow! Slow! Now! Now, now, now, keep going!','@you It\'s coming!','@tove Forty-one! That\'s forty-one! Hold your can out, I\'ll fill it.'],'The truck comes up out of the ice, streaming. She fills your cans from its tank and drives off the other way with one headlight.',[res('fuel',3),mor(2),dict(op='mark',id='truckOut',text='You pulled {left}\'s tow truck out of the ice.'),dict(op='came',id='truckOut',text='She drove off the other way with one headlight.')],w=2),
   out(['@tove Stop! Stop, it\'s going, get down!','@actor|you My arm. It got my arm.','@tove Get in the car and go. Go on, get that wrapped. I\'m not leaving it.'],'The chain parts with a sound like a shot. The loose end comes back over the hood.',[res('fuel',-1),dict(op='hurt',who='actor',kind='injured')]+LEFT('You tried to pull {left}\'s truck out. The chain snapped.','guestTove'),w=1)]),
  dict(id='pass',label='Leave her to it',outcomes=[out([
   '@you I can\'t stop here.',
   '@tove Did I ask? Did I ask you to? Watch that tire!',
   '@other|random She\'s still yelling at it.'],'You can hear her for longer than you can see her.',[mor(-1)]+LEFT('You left {left} yelling at her truck.'),cine='vignette')])])

guest('emil','Thirty-one',[
 '@emil One moment. One moment, please. I\'m on thirty-one.',
 '@you Thirty-one what?',
 '@emil People. Father Emil, how do you do. There were forty in the pews when the roof came in, and I can get as far as thirty-one. Would you like some cake?',
 '@other|random He\'s got a cake. He\'s got a whole cake out here.',
 '@alone You\'ve got a cake out here.',
 '@emil It was for after.'],
 'A priest sits on the step of a roadside chapel no bigger than a closet, with a plate on his knees. He is counting on his fingers.',
 ('Ask him to count in the car','He was a medic. When he is frightened, he eats.',[out([
  '@you You can count in the car.',
  '@emil Would there be somebody to check me? I lose my place at the Miltons.',
  '@other|random|you I\'ll check you.',
  '@emil Then hold the plate. No, hold it lower. I can see it there.'],'He leaves the chapel door open and the lamp burning. The plate rides on somebody\'s lap.',IN()+[res('food',1),mor(1)])]),
 (['@you I\'m making room. Give me a minute.','@emil You\'re throwing away bread.','@you It\'s only cans, Father.','@emil Yes. I know what it is.'],'He says something short and quiet over the boxes before he gets in.',[]),
 [dict(id='count',label='Sit down and help him count',hint=CREW('It takes time and warmth. Everybody will be tired.','It takes time and warmth. You will be tired.'),outcomes=[out([
   '@you Who was by the door?',
   '@emil Oh. Oh, the Haskell girls. That\'s three. Thirty-four.',
   '@you And behind them?',
   '@emil Go on. I have it now, I think. I\'ll stay until I have them all. Take the cake. Please take it.'],'It is a long time before he gets to thirty-eight. He is still on the step when the car pulls out, with his fingers moving.',[res('food',2),mor(2),dict(op='tired',who='everyone')]+LEFT('You helped {left} count as far as thirty-eight.','guestEmil'))]),
  dict(id='pass',label='Leave him counting',outcomes=[out([
   '@you Father, I have to go.',
   '@emil Of course. Of course. How many are you?',
   '@you Why?',
   '@emil So I can put you after them.'],'He holds up a finger for the car as it goes by.',[mor(-1)]+LEFT('{left} asked how many you were. You drove on.'),cine='vignette')])])

cfg=load('config.json')
ids=[i['id'] for i in cfg['items']]; print(ids)
for e in ev:
    if e['id']=='g_lucille':
        s=json.dumps(e)
        if 'flashlight' not in ids:
            for c in e['choices']:
                for o in c['outcomes']: o['fx']=[f for f in o['fx'] if f.get('op')!='item']
P=lambda id,f,line,**k:dict(id=id,**{'from':f},ledgerLeft=line,**k)
g=collections.OrderedDict(weight=8,over=0.25,people=[
 P('priya','avalanche','Left on the road, day {day}. Last seen probing the snow.'),
 P('gus','avalanche','Left at a snowcat, day {day}. In wet clothes.',recalls=["@gus The knocking. Three, then a rest, then three.","@you Who was knocking?","@gus I was. Then I stopped, and it went on."]),
 P('holt','checkpoint','Left at a barrier, day {day}.'),
 P('lucille','checkpoint','Left with eleven empty cars, day {day}.'),
 P('sam','hospital','Left in a van, day {day}. Due on dialysis.'),
 P('agnes','hospital','Left at a bus stop, day {day}.'),
 P('joss','iceroad','Left on the road, day {day}. Alone.',recalls=["@joss The water. Then the ice, and I'm lying on it. There's a bit missing in the middle.","@you What bit?","@joss If I knew that, it wouldn't be missing."]),
 P('tove','iceroad','Left at her truck, day {day}.'),
 P('emil','funeral','Left at a chapel, day {day}.')])
n=collections.OrderedDict()
for k,v in cfg.items():
    if k in('guest',): continue
    n[k]=v
    if k=='side': n['guest']=g
for a in n['alike']:
    if a['id']=='head counts' and 'g_emil' not in a['events']: a['events'].append('g_emil')
n['alike']=[a for a in n['alike'] if a['id']!='a ride for somebody']+[dict(id='a ride for somebody',most=1,events=['r_hitch']+['g_'+p['id'] for p in g['people']])]
json.dump(ev,open('/tmp/rl/ev.json','w'),ensure_ascii=False); json.dump(n,open('/tmp/rl/cfg.json','w'),ensure_ascii=False)
