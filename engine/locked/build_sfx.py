import subprocess, numpy as np, wave
SR=48000
def dec(p):
    out=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).astype(np.float64)
def peaknorm(x, target_db):
    pk=np.abs(x).max()
    return x*(10**(target_db/20)/pk) if pk>0 else x
def fade(x, fin=0.01, fout=0.05):
    n=len(x); a=int(fin*SR); b=int(fout*SR); y=x.copy()
    if a>0: y[:a]*=np.linspace(0,1,a)
    if b>0: y[-b:]*=np.linspace(1,0,b)
    return y
whoosh=dec('s1489.mp3'); click=dec('s3124.mp3'); tick=dec('s2568.mp3')
e=np.convolve(np.abs(whoosh),np.ones(2400)/2400,'same')
pk=int(np.argmax(e)); st=max(0,pk-int(0.45*SR)); wh=whoosh[st:st+int(1.1*SR)]
wh=peaknorm(fade(wh,0.03,0.35),-23.0)
cl=peaknorm(fade(click,0.004,0.06),-25.0)
tk=peaknorm(fade(tick,0.003,0.04),-24.0)
N=int(36.0*SR); buf=np.zeros(N)
def put(sig,t,gain=1.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i<N: buf[i:j]+=sig[:j-i]*gain
WHOOSH=[4.370,10.160,15.920,19.750,26.370,31.940]
CLICK=[5.767,8.739,12.660,18.003,24.648,27.345,29.639]
TICK=[32.918,33.879,34.900]
for t in WHOOSH: put(wh,t-0.18)
for t in CLICK: put(cl,t-0.02)
for t in TICK: put(tk,t-0.01)
print('sfx peak dBFS', round(20*np.log10(np.abs(buf).max()),2), 'events', len(WHOOSH)+len(CLICK)+len(TICK))
w=wave.open('sfx_track.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(buf,-1,1)*32767).astype(np.int16).tobytes()); w.close()
