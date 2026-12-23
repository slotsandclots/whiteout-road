"""What Google's sound tagger (YAMNet) hears. ear.py file.wav ..."""
import sys, json, re, numpy as np, subprocess
from ai_edge_litert.interpreter import Interpreter
it=Interpreter('/home/claude/ear/y/yamnet.tflite',num_threads=4); it.allocate_tensors(); I=it.get_input_details()[0]; O=it.get_output_details()
src=open('/home/claude/ear/node_modules/@audio/neural-tag/classes.js').read()
names=json.load(open('/home/claude/ear/names.json'))
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32)
def scores(x):
    n=15600; x=np.concatenate([x,np.zeros(max(0,n-len(x)),np.float32)]); r=[]
    for i in range(0,len(x)-n+1,7800):
        it.set_tensor(I['index'],x[i:i+n].reshape(I['shape']).astype(np.float32)); it.invoke(); r.append(it.get_tensor(O[0]['index']).ravel().copy())
    return np.array(r)
if __name__=='__main__':
    for p in sys.argv[1:]:
        x=load(p); x=x/max(1e-6,abs(x).max())*.7; s=scores(x); m=s.mean(0) if len(x)>16000*10 else s[:, :].max(0)*(np.arange(521)!=494); k=np.argsort(-m)[:6]
        print(f"{p.split('/')[-1]:18s}", ', '.join(f'{names[j]} {m[j]:.2f}' for j in k))
