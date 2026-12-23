L=unreal.AnimationLibrary; src=unreal.load_asset('/Game/MetaHumanTest/Talk/AS_Toby_Line'); an=unreal.load_asset('/Game/MetaHumanTest/Talk/AS_Toby_Film'); C='CTRL_expressions_'; FT=unreal.RawCurveTrackTypes.RCT_FLOAT
T=[i/24 for i in range(193)]
have=set(str(k) for k in L.get_animation_curve_names(src,FT))
def orig(k):
    if C+k not in have: return [0.0]*193
    t,v=L.get_float_keys(src,C+k); t=list(t); v=list(v)
    if not v: return [0.0]*193
    o=[]; j=0
    for x in T:
        while j<len(t)-1 and t[j+1]<=x: j+=1
        o.append(v[j] if j==len(t)-1 or x<=t[j] else v[j]+(v[j+1]-v[j])*(x-t[j])/(t[j+1]-t[j]))
    return o
def put(k,v):
    if L.does_curve_exist(an,C+k,FT): L.remove_curve(an,C+k)
    L.add_curve(an,C+k,FT); L.add_float_curve_keys(an,C+k,T,[max(0,min(1,x)) for x in v])
def bump(x,c,w): return math.exp(-((x-c)/w)**2)
blink=[max(max(0,min(1,min((x-t)/.06,(t+.20-x)/.10))) if t<x<t+.20 else 0 for t in(.55,3.05,6.98)) for x in T]
fear=[min(1,.62+.38*bump(x,1.6,.4)+.2*bump(x,3.4,.3)+.38*bump(x,4.6,.6)+.38*bump(x,6.0,.7)+.05*math.sin(x*23)) for x in T]
def talk(x): return max(0,min(1,min((x-1.02)/.15,(2.98-x)/.18)),min(1,min((x-3.92)/.18,(6.95-x)/.2)))
say=[talk(x) for x in T]; miss=[]
def chk(k):
    if C+k not in have: miss.append(k)
    return k
def both(k): return [(p+q)/2 for p,q in zip(orig(k+'L'),orig(k+'R'))]
for s in 'LR':
    put(chk('browRaiseIn'+s),fear); put(chk('browLateral'+s),[.8*f for f in fear])
    put(chk('browRaiseOuter'+s),[.35*o+.12*f for o,f in zip(both('browRaiseOuter'),fear)])
    put(chk('eyeWiden'+s),[.8*f*(1-b) for f,b in zip(fear,blink)])
    put(chk('eyeSquintInner'+s),[.2*f*(1-b) for f,b in zip(fear,blink)])
    put(chk('eyeBlink'+s),blink)
    put(chk('mouthStretch'+s),[(o+.22*f)*(.35+.65*g) for o,f,g in zip(both('mouthStretch'),fear,say)])
    put(chk('mouthCornerDepress'+s),[o+.22*f for o,f in zip(both('mouthCornerDepress'),fear)])
    put(chk('mouthCornerPull'+s),[.4*o*g for o,g in zip(both('mouthCornerPull'),say)])
    put(chk('mouthLowerLipDepress'+s),[.75*o*g for o,g in zip(both('mouthLowerLipDepress'),say)])
    put(chk('mouthUpperLipRaise'+s),[(o+.06)*g for o,g in zip(both('mouthUpperLipRaise'),say)])
    put(chk('noseNostrilDilate'+s),[max(o,.6*bump(x,1.0,.15)+.6*bump(x,3.9,.15)+.35*f) for o,f,x in zip(both('noseNostrilDilate'),fear,T)])
put('jawOpen',[min(.8,o*1.2)*g+.07*bump(x,1.0,.12)+.08*bump(x,3.9,.12) for o,x,g in zip(orig('jawOpen'),T,say)])
sv=unreal.EditorAssetLibrary.save_loaded_asset(an); a,f,r,j,n=await studio.finished()
unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings')).set_editor_property('bThrottleCPUWhenNotForeground',False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_set_viewport_realtime(True); await asyncio.sleep(.5); f=studio.face(a); studio.animate(f,an); builtins.W2=dict(a=a,f=f,root=r,j=j,an=an)
for t in (.1,.68,1.6,3.5,4.6,6.13): f.set_position(t,False); await asyncio.sleep(.35); await studio.click(r,'c%02d'%(t*10),640,640,yaws=((74,'x'),),n=2,dist=112,fov=18)
str(('saved',sv,'not on this face:',sorted(set(miss)),'sideways',[k for k in have if 'mouthLeft' in k or 'mouthRight' in k or 'jawLeft' in k]))
