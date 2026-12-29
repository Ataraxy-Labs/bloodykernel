# runs a script with the rights Docker leaves a container, and no more
import ctypes,os,struct,sys
c=ctypes.CDLL(None); keep=0xa80425fb
for k in range(64): (keep>>k&1) or c.prctl(24,k,0,0,0)
c.capset(struct.pack('II',0x20080522,0),struct.pack('6I',keep,keep,0,0,0,0)); os.execvp('python3',['python3',*sys.argv[1:]])
