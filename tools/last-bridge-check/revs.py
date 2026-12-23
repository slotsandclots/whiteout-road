import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
L=[l.split() for l in '''opening_paramedic x_narrows - 0 paramedicHelped walt,mara,dale dale
opening_flare x_narrows - 0 flareHelped dale dale
opening_wronged_family x_narrows - 0 familyWronged walt,mara,dale dale
opening_wronged_woman x_narrows - 0 hostWronged walt,mara,dale,irene,toby dale
pin_is_back x_narrows_hold - 0 hostWronged walt,mara,dale dale
thank_0 x_narrows thank 0 paramedicHelped walt,mara,dale dale
thank_2 x_narrows thank 2 hamHelped walt,mara,dale dale
thank_3_snowplow x_narrows thank 3 flareHelped walt,mara,dale dale snowplow
together_0 x_narrows together 0 townHelped walt,mara,dale dale
together_1 x_narrows together 1 vetHelped walt,mara,dale dale
together_2_adult x_narrows together 2 townHelped walt,mara,dale dale
together_2_child x_narrows together 2 hunterHelped walt,toby,dale toby
together_4 x_narrows together 4 townHelped walt,mara,dale dale
leap_0 x_narrows leap 0 flareHelped walt,mara,dale dale
leap_1 x_narrows leap 1 hostHelped walt,mara,dale dale
leap_2 x_narrows leap 2 hunterHelped walt,mara,dale dale
leap_4 x_narrows leap 4 womanHelped walt,mara,dale dale
own_0 x_narrows own 0 hostWronged walt,mara,dale dale
force_0 x_narrows force 0 flareWronged walt,mara,dale dale
force_1 x_narrows force 1 hostWronged walt,mara,dale dale
stay_with_0 x_narrows stay_with 0 flareWronged walt,mara,dale dale
jam_0 x_narrows jam 0 womanWronged walt,mara,dale dale
jam_1 x_narrows jam 1 flareWronged walt,mara,dale dale
jam_3 x_narrows jam 3 hostWronged walt,mara,dale dale
offer_0 x_narrows offer 0 - walt,mara,dale dale
offer_1 x_narrows offer 1 - walt,mara,dale dale
offer_3 x_narrows offer 3 - walt,mara,dale dale
hold_offer_4 x_narrows_hold offer 4 hostWronged walt,mara,dale dale
order_0 x_narrows order 0 - walt,mara,dale dale
order_1 x_narrows order 1 - walt,mara,dale dale
order_1_snowplow x_narrows order 1 - walt,mara,dale dale snowplow
order_3 x_narrows order 3 - walt,mara,dale dale
stay_0 x_narrows stay 0 - walt,mara,dale dale
stay_1 x_narrows stay 1 - walt,mara,dale dale
stay_2 x_narrows stay 2 - walt,mara,dale dale
stay_3 x_narrows stay 3 - walt,mara,dale dale
jump_0 x_narrows jump 0 - walt,mara,dale dale
jump_0_snowplow x_narrows jump 0 - walt,mara,dale dale snowplow
jump_2 x_narrows jump 2 - walt,mara,dale dale'''.split('\n')]
def go(a):
    n,e,c,t,m,p,ac,*car=a
    subprocess.run(['python3','mo_shot.py',e,c,t,'n3','/tmp/rev/%s.png'%n,'390','5','real',*(car or ['minivan'])],env=dict(os.environ,MARK='' if m=='-' else m,PARTY=p,ACTOR=ac),capture_output=True)
    from PIL import Image; Image.open('/tmp/rev/%s.png'%n).save('/tmp/rev/%s.jpg'%n,quality=88); os.remove('/tmp/rev/%s.png'%n)
w=sys.argv[1:]
with ThreadPoolExecutor(4) as X: list(X.map(go,[a for a in L if not w or a[0] in w]))
