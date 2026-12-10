"""Generate a stereo score and synchronize each uploaded recording with its scene."""
import subprocess
import wave
from pathlib import Path
import numpy as np
from scipy import signal
from story import START, TIMELINE, DURATION

RATE = 44100
SOURCE = Path(__file__).resolve().parent / "assets/audio"

def envelope(n, attack, release):
    samples = np.arange(n)
    return np.minimum(1, np.minimum(samples/(attack*RATE), samples[::-1]/(release*RATE)))

def render_audio(output):
    music = np.zeros((DURATION*RATE, 2), dtype="float32")
    effects = np.zeros_like(music)
    gain = np.ones(len(music), dtype="float32")
    rng = np.random.default_rng(21)

    def add(bus, start, sound, pan=.5):
        i = round(start*RATE)
        count = min(len(sound), len(bus)-i)
        if count <= 0:
            return
        block = sound[:count]
        if block.ndim == 1:
            block = block[:,None]*np.sqrt([1-pan,pan])
        bus[i:i+count] += block

    def note(bus, start, pitch, duration, volume, voice="piano", pan=.5):
        t=np.arange(round(duration*RATE))/RATE
        phase=t*2*np.pi*440*2**((pitch-69)/12)
        decay={"piano":2.45,"bass":3,"pluck":7.8,"key":12,"chime":5}[voice]
        sound=np.sin(phase)+(.5 if voice=="bass" else .24)*np.sin(2*phase)+.11*np.sin(3.002*phase)
        if voice=="pluck":
            sound=np.sin(phase+.95*np.exp(-8*t)*np.sin(2*phase))+.18*np.sin(2*phase)
        add(bus,start,volume*sound*np.exp(-decay*t)*envelope(len(t),.009,.05),pan)

    def drum(start,kind,volume):
        duration={"kick":.22,"snare":.15,"hat":.07}[kind]
        t=np.arange(int(RATE*duration))/RATE
        if kind=="kick":
            sound=np.sin(2*np.pi*(44*t+2.5*(1-np.exp(-40*t))))*np.exp(-18*t)
        else:
            band=(1000,7500) if kind=="snare" else (6000,13000)
            noise=signal.sosfilt(signal.butter(2,band,fs=RATE,btype="bandpass",output="sos"),rng.normal(size=len(t)))
            sound=noise*np.exp(-(36 if kind=="snare" else 82)*t)
        add(music,start,volume*sound*envelope(len(t),.002,.014),.66 if kind=="hat" else .48)

    chords=[(50,[53,57,60,64]),(43,[55,59,62,65]),(48,[55,59,60,64]),(41,[53,57,60,64])]
    for bar,start in enumerate(np.arange(0,START["rush"]-1,3.2)):
        root,chord=chords[bar%4]
        note(music,start,root-12,2.7,.16,"piano",.43)
        for j,k in enumerate([0,1,2,3,2]):
            note(music,start+.48*j,chord[k],1.45,.115,"piano",.34+.07*j)
    beat=60/128
    for bar,start in enumerate(np.arange(START["rush"],START["ash_result"],4*beat)):
        root,chord=chords[bar%4]
        for j in [0,2]+([2.75] if bar%2 else []):
            drum(start+j*beat,"kick",.32 if j%1==0 else .16)
        for j in [1,3]:
            drum(start+j*beat,"snare",.21)
        for j in range(8):
            drum(start+j*beat/2,"hat",.11 if j%2 else .078)
        for off,step,duration in [(0,0,.7),(.75,12,.28),(1.5,7,.4),(2,0,.58),(2.75,12,.33),(3.5,10,.4)]:
            note(music,start+off*beat,root+step,duration*beat,.24,"bass")
        for off in [.5,1.5,2.5,3.25]:
            for j,n in enumerate(chord):
                note(music,start+off*beat+.007*j,n,.21,.064,"key",.3+.105*j)
        for j,k in enumerate([0,2,3] if bar%2 else [2,1,0]):
            note(music,start+(.75+1.2*j)*beat,chord[k]+12,.33,.095,"pluck",.61)
    for j,start in enumerate(np.arange(START["ash_result"],DURATION,2.5)):
        root,chord=chords[(j+2)%4]
        for k,n in enumerate(chord):
            note(music,start+.08*k,n,1.7,.12,"piano",.32+.13*k)
        note(music,start,root-12,1.65,.17,"bass")

    # Scene, offset from scene start, clip, offset in clip, duration, level, peak, channels, ducking.
    cues=[
        ("lobby",0,"lobby1",0,5,-36,.09,2,0),("rush",0,"lobby2",0,4,-36,.09,2,0),
        ("nico",.32,"hair",0,2.47,-25,.72,1,9),("nico",2.82,"nico",11.97,3.83,-21.5,.6,1,9),
        ("reply",.15,"nico",1.5,4.3,-21,.6,1,9),("nico_result",.78,"nico",8.4,2.8,-21,.6,1,9),
        ("ash",.14,"ash",.01,3.35,-19.5,.6,1,9),("episode",.10,"hiccups",0,3.735,-24,.68,1,15),
        ("episode",3.87,"ash",4.87,1.93,-19,.6,1,9),("ash_result",.58,"ash",6.88,.94,-19.5,.6,1,9)]
    for scene,offset,clip,src,duration,level,peak,channels,duck in cues:
        start=START[scene]+offset
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(src),"-i",str(SOURCE/(clip+".flac")),
            "-t",str(duration),"-ar",str(RATE),"-ac",str(channels),"-f","f32le","-"])
        sound=np.frombuffer(raw,"<f4").reshape(-1,channels).copy()
        sound*=min(10**(level/20)/(np.sqrt(np.mean(sound**2))+1e-9),peak/(abs(sound).max()+1e-9))
        sound*=envelope(len(sound),.027 if channels==1 else .25,.1 if channels==1 else .4)[:,None]
        add(effects,start,sound)
        if duck:
            a=max(0,round((start-.09)*RATE))
            b=min(len(gain),round((start+duration+.31)*RATE))
            gain[a:b]=np.minimum(gain[a:b],1-(1-10**(-duck/20))*envelope(b-a,.12,.25))
    for scene,duration in TIMELINE:
        if scene not in ("title","ash_result","report"):
            note(effects,START[scene]+duration-.55,77,.085,.115,"key")
    for start in [START["nico_result"]+2,START["rush"]+1,START["ai"]+1,START["episode"]+1]:
        note(effects,start,74,.2,.084,"chime",.7)
        note(effects,start+.1,79,.18,.068,"chime",.7)
    for start in [START["nico_result"],START["ash_result"]]:
        for j,n in enumerate([65,69,72]):
            note(effects,start+j*.13,n,.48,.135,"chime")
    for j,n in enumerate([74,69]):
        note(effects,START["ash_result"]+.18+j*.34,n,.8,.13,"chime")
    mix=(music*gain[:,None]+effects)*envelope(len(music),.17,.9)[:,None]
    mix*=min(1,.89/np.max(np.abs(mix)))
    with wave.open(str(output),"wb") as stream:
        stream.setparams((2,2,RATE,0,"NONE","not compressed"))
        stream.writeframes((mix*32767).astype("<i2").tobytes())
