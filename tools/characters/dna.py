"""Reads the face rig (DNA) stored in a MetaHuman head mesh and works out what its muscles do to the bones, as RigLogic does in the engine."""
import struct,numpy as np
class R:
    def __init__(s,b,p): s.b,s.p=b,p
    def u16(s): s.p+=2; return struct.unpack_from('>H',s.b,s.p-2)[0]
    def u32(s): s.p+=4; return struct.unpack_from('>I',s.b,s.p-4)[0]
    def arr(s,t):
        n=s.u32(); w=np.dtype(t).itemsize; a=np.frombuffer(s.b,t,n,s.p); s.p+=n*w; return a.astype('i4' if 'u' in t else 'f8')
    def st(s): n=s.u32(); assert n<5000,n; s.p+=n; return s.b[s.p-n:s.p].decode('latin1')
    def strs(s): return [s.st() for _ in range(s.u32())]
    def mat(s): return [s.arr('>u2') for _ in range(s.u32())]
class Dna:
    def __init__(s,path,at=0):
        b=open(path,'rb').read(); i=b.find(b'DNA\0\2',at)
        s.at=i; r=R(b,i+3); s.ver=(r.u16(),r.u16()); sec=[r.u32() for _ in range(8)]; s.sec=sec
        r.p=i+sec[1]
        for _ in range(4): r.arr('>u2'); r.mat()
        s.gui,s.raw,s.joint,s.bs,s.maps,s.mesh=[r.strs() for _ in range(6)]; r.arr('>u2'); r.arr('>u2'); s.parent=r.arr('>u2')
        s.T=np.c_[r.arr('>f4'),r.arr('>f4'),r.arr('>f4')]; s.R=np.c_[r.arr('>f4'),r.arr('>f4'),r.arr('>f4')]
        r.p=i+sec[3]; s.npsd=r.u16(); s.cond=[r.arr('>u2'),r.arr('>u2')]+[r.arr('>f4') for _ in range(4)]; s.psd=(r.arr('>u2'),r.arr('>u2'),r.arr('>f4'))
        r.p=i+sec[4]; s.rows,s.cols=r.u16(),r.u16(); s.groups=[]
        for _ in range(r.u32()): s.groups.append((r.arr('>u2'),r.arr('>u2'),r.arr('>u2'),r.arr('>f4'),r.arr('>u2')))
    def deltas(s,ctrl):
        """ctrl: {'jawOpen':.5,...} -> joints x 9 (cm, degrees, scale)"""
        n=len(s.raw); v=np.zeros(n+s.npsd); ix={k.split('.')[-1]:i for i,k in enumerate(s.raw)}
        for k,x in ctrl.items(): v[ix[k]]=np.clip(x,0,1)
        p=np.ones(n+s.npsd); hit=np.zeros(n+s.npsd,bool)
        for a,c,w in zip(*s.psd): p[a]*=v[c]*w; hit[a]=True
        v[hit]=np.clip(p[hit],0,1); out=np.zeros(s.rows)
        for l,i,o,val,j in s.groups: out[o[:l[0]]]+=val.reshape(len(o),len(i))[:l[0]]@v[i]
        return out.reshape(-1,9)
