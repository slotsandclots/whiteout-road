# the six people, the radio and the wreck's bits; then the player's body as FBX for Blender
import sys,traceback,os,unreal
R='F:/Whiteout Road/tools/'; sys.path.insert(0,R+'characters')
def run(f,args,tag):
    sys.argv=[f]+args
    try: exec(compile(open(f,encoding='utf-8').read(),f,'exec'),{'__name__':'__main__','__file__':f}); unreal.log('ALL %s finished'%tag)
    except Exception: unreal.log_error('ALL %s FAILED %s'%(tag,traceback.format_exc()))
run(R+'characters/import_player.py',[],'player')
run(R+'rooms/import_room.py',['intro_snow'],'intro_snow')
