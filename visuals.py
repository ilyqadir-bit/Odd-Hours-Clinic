"""Pillow layouts. Positions are in pixels on a 1280 x 720 canvas."""
from functools import lru_cache
from pathlib import Path
from math import ceil
from PIL import Image, ImageDraw, ImageFont, ImageOps
from story import PANELS, START, CONDITIONS, ENTRIES

ROOT = Path(__file__).resolve().parent
ART = ROOT / "assets/art"
PAPER, INK, DARK = "#fff9ec", "#1b3936", "#183633"
GOLD, MINT, GREEN, TAN = "#f2c382", "#aee5c1", "#21624f", "#f1e7cf"
FONTS = {"title":"URWBookman-Demi.otf", "italic":"URWBookman-LightItalic.otf",
         "body":"DejaVuSans.ttf","bold":"DejaVuSansCondensed-Bold.ttf","mono":"DejaVuSansMono.ttf"}

@lru_cache(None)
def font(size, style):
    return ImageFont.truetype(FONTS[style], size)

def label(draw, xy, text, size=22, style="body", color=INK):
    draw.text(xy,text,font=font(size,style),fill=color,anchor="lt")

def paragraph(draw,x,y,text,width=525,size=23,style="body",color=INK):
    line=""
    for word in text.split():
        candidate=(line+" "+word).strip()
        if line and font(size,style).getlength(candidate)>width:
            label(draw,(x,y),line,size,style,color)
            y+=round(size*1.38)
            line=word
        else:
            line=candidate
    label(draw,(x,y),line,size,style,color)

@lru_cache(None)
def backdrop(name, size):
    with Image.open(ART/(name+".jpg")) as image:
        return ImageOps.fit(image,size,method=Image.Resampling.LANCZOS)

@lru_cache(None)
def portrait(name,height):
    with Image.open(ART/(name+".png")) as image:
        return image.resize((round(image.width*height/image.height),height),Image.Resampling.LANCZOS)

def person(canvas,name,x,y,height):
    sprite=portrait(name,height)
    crop=sprite.crop((0,0,sprite.width,min(height,619-y)))
    canvas.paste(crop,(x-crop.width//2,y),crop)

def button(d,x,y,w,title,active=False):
    d.rounded_rectangle((x,y,x+w,y+49),radius=8,fill=GREEN if active else TAN,outline="#bbae95")
    label(d,(x+15,y+12),title,21,"bold",PAPER if active else INK)
    return (x+w-48,y+24)

def guide(d,scene,active):
    d.rounded_rectangle((55,112,1226,581),16,fill="#375744")
    for x,shade in [(73,"#fff8e5"),(638,"#faeed7")]:
        d.rounded_rectangle((x,120,x+563,569),10,fill=shade)
    label(d,(102,145),"ODD HOURS  /  FIELD GUIDE",16,"mono",GREEN)
    label(d,(666,145),"CLINIC EDITION   /   17 CONDITIONS",16,"mono",GREEN)
    if scene.startswith("contents"):
        label(d,(102,184),"Contents",32,"title")
        label(d,(665,184),"Conditions, J–V",32,"title")
        for j,name in enumerate(CONDITIONS):
            x=104 if j<9 else 665
            y=249+(j if j<9 else j-9)*31
            label(d,(x,y),f"{j+1:02}   {name}",19)
        index=button(d,76,603,264,"Symptom index",active and scene=="contents")
        search=button(d,357,603,269,"Search guidebook",active and scene=="contents_ash")
        return index if scene=="contents" else search
    if scene=="symptoms":
        label(d,(102,184),"Symptom index",32,"title")
        for i,name in enumerate(["Cough","Crunchy hair","Glowing bone","Green hair","Hangnails","Hiccups","Red eyes","Zigzags"]):
            label(d,(104,248+36*i),name,21,"bold" if active and i==1 else "body")
        label(d,(665,184),"Observed at the desk",32,"title")
        paragraph(d,665,274,"Nico’s hair crackled when she turned. Both eyes looked red.",460,24,"italic")
        return (402,292)
    if scene.startswith("matches"):
        label(d,(102,184),"Crunchy hair",32,"title")
        label(d,(102,251),"3 entries mention this symptom",19,"italic")
        selected=0 if scene=="matches" else 2
        for i,name in enumerate(["10   John’s Disorder","14   Pablo Disorder","16   Tom’s Disorder"]):
            pos=button(d,103,305+i*66,490,name,active and i==selected)
            if i==selected: target=pos
        label(d,(665,184),"Case notes",32,"title")
        label(d,(665,265),"Crunchy hair / red eyes",24,"italic")
        return target
    if scene=="search":
        label(d,(102,184),"Search by symptom",32,"title")
        label(d,(665,184),"Matching entries",32,"title")
        d.rounded_rectangle((102,259,583,316),8,fill=PAPER,outline=INK)
        paragraph(d,104,353,"Search checks the symptom descriptions in all 17 entries.",435,20,"italic")
        return (1109,330)
    name,symptoms,treatment=ENTRIES[scene]
    label(d,(102,184),"Doctor’s notes",32,"title")
    label(d,(665,184),name,31,"title")
    note="Hiccups, then a sneeze and cough. Eyes look clear." if scene=="lung" else "Hair crackles. Red eyes in her sister’s wedding photos."
    paragraph(d,103,270,note,470,24,"italic")
    label(d,(665,252),"SYMPTOMS",16,"mono",GREEN)
    paragraph(d,665,285,symptoms,475,21)
    label(d,(665,387),"TREATMENT",16,"mono",GREEN)
    paragraph(d,665,420,treatment,480,22,"bold")
    return button(d,103,451,477,"Back to matching entries" if scene=="john" else "Close book & fill out chart",active)

@lru_cache(None)
def layout(scene,active):
    canvas=Image.new("RGB",(1280,720),PAPER)
    target=None
    if scene in ("title","report"):
        canvas=Image.blend(backdrop("lobby",canvas.size),Image.new("RGB",canvas.size,DARK),.8)
        d=ImageDraw.Draw(canvas)
        label(d,(76,135),"ODD HOURS CLINIC   /   SHIFT 03",22,"mono",GOLD)
        label(d,(72,223),"The evening shift" if scene=="title" else "The desk is closed",66,"title",PAPER)
        if scene=="title":
            label(d,(76,355),"Two patients. One desk encyclopedia.",32,"italic",PAPER)
        else:
            label(d,(78,353),"8 patients seen      7 correct treatments      6 waiting",32,"bold",MINT)
            label(d,(78,464),"Nico  +2 care stamps     /     Ash  +3 with the verified AI correction",26,"body",PAPER)
        return canvas,target
    if scene not in PANELS:
        canvas=Image.blend(backdrop("office",canvas.size),Image.new("RGB",canvas.size,DARK),.74)
        return canvas,guide(ImageDraw.Draw(canvas),scene,active)
    lobby=scene in ("lobby","rush")
    canvas.paste(backdrop("lobby" if lobby else "office",(609,530)),(0,89))
    if lobby:
        person(canvas,"blond",87,232,348)
        person(canvas,"visitor",210,274,283)
        person(canvas,"ash",501,222,356)
        if scene=="lobby":person(canvas,"nico",342,164,432)
    else:
        who="ash" if START[scene]>=START["ash"] else "eyes" if scene in ("question","reply","diagnose_nico","treat_nico") else "nico"
        person(canvas,who,311,150,560 if who=="ash" else 435)
    d=ImageDraw.Draw(canvas)
    head,body,opts,choice=PANELS[scene]
    tag="RECEPTION" if lobby else "INTAKE ASSISTANT" if scene=="ai" else "PATIENT  /  "+("ASH" if START[scene]>=START["ash"] else "NICO")
    label(d,(659,128),tag,18,"mono",GREEN)
    label(d,(656,180),head,37,"title")
    paragraph(d,659,251,body,556)
    for i,opt in enumerate(opts):
        pos=button(d,658,393+62*i,566,opt,active and choice==i)
        if i==choice:target=pos
    d.rectangle((0,619,1280,720),fill=DARK)
    if lobby: label(d,(32,652),"RECEPTION   /   ODD HOURS CLINIC",19,"mono",MINT)
    else:
        pos=button(d,451,633,230,"Guidebook",active and choice=="book")
        if choice=="book":target=pos
        if scene.endswith("result"):
            label(d,(801,645),"+3 care stamps" if scene=="ash_result" else "+2 care stamps",24,"bold",GOLD)
    return canvas,target

def frame(scene,time,duration):
    elapsed=time-START[scene]
    remaining=duration-elapsed
    original,target=layout(scene,remaining<.62)
    image=original.copy()
    d=ImageDraw.Draw(image)
    if scene in ("title","report"):return image
    arrivals=[START["nico_result"]+2,START["rush"]+1,START["ai"]+1,START["episode"]+1]
    queue=4+sum(time>=x for x in arrivals)-int(time>=START["nico"])-int(time>=START["ash"])
    seen=6+int(time>=START["nico_result"])+int(time>=START["ash_result"])
    clock=max(0,ceil(START["ash_result"]-time))
    d.rectangle((0,0,1280,87),fill=DARK)
    label(d,(29,24),"Odd Hours Clinic",29,"title",PAPER)
    for x,name,value in [(419,"WAITING",str(queue)),(670,"SEEN",str(seen)),(960,"SHIFT 03 / CLOSES IN",f"{clock//60:02}:{clock%60:02}")]:
        label(d,(x,19),name,15,"mono",MINT)
        label(d,(x,46),value,23,"bold",GOLD)
    d.rectangle((0,82,round(1279*clock/(START["ash_result"]-4)),87),fill=GOLD)
    if scene=="search":
        length=max(0,min(7,int((elapsed-.3)*4.4)))
        label(d,(122,277),"hiccups"[:length],24,"mono")
        if length>=4:button(d,664,305,498,"13    Output Lung Disease",remaining<.62)
    if (scene=="nico" and .35<elapsed<2.8) or (scene=="episode" and .2<elapsed<3.9):
        button(d,28,117,213,"[Hair crackles]" if scene=="nico" else "[Hiccups]")
    if target and remaining<2.1:
        progress=max(0,min(1,(2-remaining)/1.22))
        progress=progress**2*(3-2*progress)
        x=int(target[0]-150*(1-progress))
        y=int(target[1]+34*(1-progress))
        if .48<remaining<.64:d.ellipse((x-17,y-17,x+17,y+17),outline=GOLD,width=3)
        d.polygon([(x,y),(x+1,y+28),(x+9,y+21),(x+17,y+33),(x+23,y+29),(x+15,y+17),(x+27,y+16)],fill=PAPER,outline=INK)
    return image
