"""Trousers that have stood in water: darker and smoother up to an uneven line. ME['wet'] is its height in metres. Run after pants_build.py; run pants_build.py again first when it is changed"""
from parts import *
from lib import ME
if 'wet' not in ME: raise SystemExit
Z=np.load(WORK+'part_pants.npz'); F=[tuple(dict.fromkeys(f)) for f in Z['F'].tolist()]; f=TEX+'T_%s_Pants_%%s.png'%WHO.title(); D_=np.array(Image.open(f%'D')).astype(float)/255; R=np.array(Image.open(f%'ORM')).astype(float)/255; SZ=D_.shape[0]; assert len(Z['uv'])==sum(map(len,F))
(p,),m,_=raster(Z['uv'],F,[Z['P']],SZ); e=ME['wet']+.018*noise(SZ,60,3)+.006*noise(SZ,14,4)+.02*np.sin(p[...,0]*31+p[...,1]*23); k=1/(1+np.exp((p[...,2]-e)/.006)); D_*=(1-.40*k)[...,None]*(1-.10*k[...,None]*np.array([.4,.1,0])); tide=np.exp(-((p[...,2]-e-.045)/.012)**2); D_+=.008*tide[...,None]; R[...,1]-=.20*k
Image.fromarray((np.clip(D_,0,1)*255).astype(np.uint8)).save(f%'D'); Image.fromarray((np.clip(R,0,1)*255).astype(np.uint8)).save(f%'ORM'); print('wet share',round(float(k[m].mean()),2))
