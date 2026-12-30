"""Original 15 s track at 128 BPM (32 beats), synthesized from scratch. Usage: python3 music.py out.wav"""
import sys, wave
import numpy as np
SR=44100; B=60/128; N=int(SR*15.0); rng=np.random.default_rng(7)
mix=np.zeros(N)
def add(sig,t,g=1.0):
    i=int(t*SR); n=min(len(sig),N-i)
    if n>0: mix[i:i+n]+=sig[:n]*g
def tt(d): return np.arange(int(d*SR))/SR
def kick():
    t=tt(.4); f=48+120*np.exp(-t*32); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8))
def noise(d): return rng.uniform(-1,1,int(d*SR))
def clap():
    t=tt(.22); n=noise(.22); n=n-np.convolve(n,np.ones(9)/9,'same')
    e=np.exp(-t*24)+.6*np.exp(-np.abs(t-.012)*220); return n*e
def hat(d=.05):
    n=noise(d); n=np.diff(n,prepend=0); return n*np.exp(-tt(d)*90)
def bass(f,d):
    t=tt(d); e=np.minimum(1,t*200)*np.exp(-t*2.2)*np.minimum(1,(d-t)*60)
    return np.tanh(2.5*np.sin(2*np.pi*f*t))*e
def tone(f,d,a=.01,dec=3):
    t=tt(d); e=np.minimum(1,t/a)*np.exp(-t*dec)*np.minimum(1,(d-t)*20)
    return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.003*t)+.2*np.sin(2*np.pi*f*.997*t))*e
chords=[[220,261.63,329.63],[174.61,220,261.63],[196,246.94,293.66],[164.81,207.65,246.94]]
roots=[55,43.65,49,41.2]
# intro: pad and key clicks while the request is typed
for f in chords[0]: add(tone(f,8*B,a=1.2,dec=.25),0,.07)
for k in range(16): add(hat(.025),.25+k*.155+rng.uniform(-.015,.015),.35)
add(tone(880,.5,dec=8),6*B,.18); add(tone(1320,.6,dec=7),6.5*B,.14)
r=noise(2*B); r=np.diff(r,prepend=0)*np.linspace(0,1,len(r))**3; add(r,6*B,.45)
# drop: beats 8..28
for b in range(8,28):
    bar=(b-8)//4%4
    add(kick(),b*B,.85)
    if b%2==1: add(clap(),b*B,.4)
    for s in range(4): add(hat(),(b+s/4)*B,.22 if s==2 else .11)
    add(bass(roots[bar],B*.9),(b+.5 if b%4 else b)*B,.34)
    ch=chords[bar]
    for s,i in enumerate([0,2,1,2]): add(tone(ch[i]*4,.25,dec=14),(b+s/4)*B,.06)
    if (b-8)%4==0:
        for f in ch: add(tone(f*2,4*B,a=.03,dec=.7),b*B,.06)
for b in (8,12,20,28): add(kick(),b*B,.9); add(noise(.9)*np.exp(-tt(.9)*6),b*B,.14)
for f in chords[0]: add(tone(f*2,4*B,dec=1.1),28*B,.12)
add(bass(55,4*B),28*B,.4)
for s,f in enumerate([880,1046.5,1318.5,1760]): add(tone(f,.8,dec=5),(28+s*.5)*B,.09)
mix=np.tanh(mix*1.1); mix*=.79/np.abs(mix).max()
mix[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
