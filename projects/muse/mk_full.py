#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""This film's page, from the measured take. DO NOT HAND-EDIT film.html."""
import json, os, re, wave
import numpy as np

P = "/tmp/mgr/projects/muse"
cuts = json.load(open(P + "/cut_table.json", encoding="utf-8"))
END = cuts["film_end"]

HL = {1:"ذكاء اصطناعي",2:"مهمة",3:"في الخلفية",4:"وفي نفس الوقت",5:"ده بالظبط",6:"موديل صوتي جديد",
 7:"١٧ ديسمبر",8:"موديل صوتي جديد",9:"للمحادثات الفورية",10:"مختلف عن الموديلات",11:"بيسمعك ويرد عليك",
 12:"يربط نفسه بوكيل",13:"موجود عندك بالفعل",14:"من غير ما تغير",16:"لو أنت مبرمج",17:"مشكلة في الكود",
 18:"يسلّم المهمة",19:"وكيل البرمجة",20:"يبدأ يشتغل",21:"تقدم المهمة",22:"يوقفها",23:"تكمل المحادثة",
 24:"أكتر من ٢٠٠ صوت",25:"أكتر من ٧٠ لغة",26:"بتضمن ١١",27:"تغير اللغة",28:"شخصية المساعد",29:"طريقة كلامه",
 31:"قبل ما يرد",32:"تقلل المقاطعات",33:"للمطورين",34:"Meta Model API",35:"مساعدين صوتيين",36:"خدمة عملاء",
 37:"وكلاء برمجة",38:"موديل تاني",39:"التفكير",40:"المهام المعقدة",41:"٢ سنت",42:"تكلفة التفكير",
 43:"الأدوات الإضافية",44:"خد بالك",45:"مش ضمن اللغات الـ١١",46:"لحد دلوقتي",47:"والسؤال هنا",
 49:"في الخلفية",50:"البديل الطبيعي"}

GROUPS = [("hook",[1,2,3,4,5,6]),("model",[7,8,9,10]),("link",[11,12,13,14]),("split",[16,17,18,19,20,21,22,23]),
          ("voice",[24,25,26,27,28,29,31,32]),("api",[33,34,35,36,37]),("reason",[38,39,40]),
          ("price",[41,42,43]),("limits",[44,45,46]),("close",[47,49,50])]
T0={b["beat"]:b["t0"] for b in cuts["beats"]}; T1={b["beat"]:b["t1"] for b in cuts["beats"]}
REND={}; SPAN={}
for name,shots in GROUPS:
    for n in shots:
        REND[n]=name; SPAN[n]=(T0[shots[0]],T1[shots[-1]])

beats=[]
for b in cuts["beats"]:
    n=b["beat"]
    beats.append({"t0":b["t0"],"t1":b["t1"],"g0":SPAN[n][0],"g1":SPAN[n][1],"line":b["line"],"shot":n,
                  "r":REND[n],"hl":[HL[n]],"cap":b["text"]})

# the voice's own envelope, ten samples a second: the wave on screen is the take, not a shape
w=wave.open(P+"/take.wav"); sr=w.getframerate(); raw=w.readframes(w.getnframes()); w.close()
a=np.frombuffer(raw,dtype=np.int16).astype("float32")/32768.0
hop=int(sr/10); env=[]
for k in range(0,len(a)-hop,hop):
    seg=a[k:k+hop]; env.append(round(float(np.sqrt((seg*seg).mean())),4))
m=max(env) or 1.0
env=[round(min(1.0,v/m),3) for v in env]

src=open(P+"/film.src.html",encoding="utf-8").read()
html=(src.replace("__BEATS__",json.dumps(beats,ensure_ascii=False))
        .replace("__T__",str(END))
        .replace("__WAVE__",json.dumps(env)))
open(P+"/film.html","w",encoding="utf-8").write(html)

# every string that can appear on screen
ARUN=re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F0-9.\-]*")
frag=set()
for b in beats:
    for t in [b["hl"][0],b["cap"]]:
        for m in ARUN.findall(t):
            m=" ".join(m.split()).strip(" .-")
            if len(m)>1: frag.add(m)
ui={"@mesh3arf.official","Muse Realtime Voice","Meta Model API","AR","reasoning","١٧ ديسمبر","٢ سنت / دقيقة",
    "٢٠٠+","٧٠+","١١","200","1000","٠٫٠٠","١١ دراسة","٠"}
strings=sorted({b["hl"][0] for b in beats}|{b["cap"] for b in beats}|frag|ui)
json.dump(strings,open(P+"/content/strings.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)

json.dump({"shots":[{"t0":b["t0"],"t1":b["t1"],"sentence":b["cap"],"headline":b["hl"][0]} for b in beats]},
          open(P+"/gates/declaration.json","w",encoding="utf-8"),indent=1)
os.makedirs(P+"/build",exist_ok=True)
json.dump({"total":END,"starts":[b["t0"] for b in beats],"durs":[round(b["t1"]-b["t0"],3) for b in beats],"lead":[]},
          open(P+"/build/timeline.json","w",encoding="utf-8"),indent=1)
print("film.html written: %d beats, %.2f s, %d env samples, %d strings"%(len(beats),END,len(env),len(strings)))
