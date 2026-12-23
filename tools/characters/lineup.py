"""one person standing, always from the same camera, so that heights compare"""
import os
from toby import *
import toby
toby.NAMES[:]=['jacket','jackettrim','pants','boots','hat','pack','belt']; k=.88 if WHO=='toby' else 1
reset()
if WHO=='walt': assemble(np.load(WORK+'jacket_sim.npz')['arms'],['jacket','jackettrim','hat','boots','pants','belt'])
else: assemble_toby(pose(POSES['arms']))
studio(); shot(OUT+'line.jpg',(0,0,.90/k),4.0/k,14,2,60,(420,1000),16)
