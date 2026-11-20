import json
# (start, end, text) speech chunks from silencedetect; words spread by length inside each chunk
CH=[(0.05,0.69,"कभी सोचा है?"),(1.585,4.04,"बिस्किट में ये छोटे-छोटे छेद क्यों होते हैं?"),(4.196,5.35,"ये सिर्फ़ डिज़ाइन नहीं है!"),
(6.174,7.67,"जब आटा ओवन में जाता है,"),(8.09,10.35,"तो उसके अंदर की नमी, भाप बन जाती है।"),
(10.596,13.32,"अगर भाप को बाहर निकलने का रास्ता न मिले,"),(13.607,15.73,"तो बिस्किट गुब्बारे की तरह फूल जाएगा,"),(15.938,16.82,"और टूट जाएगा।"),
(18.314,20.03,"इसलिए बेक करने से पहले ही,"),(20.307,21.92,"मशीन आटे में ये छेद कर देती है।"),
(22.119,24.2,"भाप इन्हीं छेदों से बाहर निकल जाती है,"),(24.3,26.04,"और बिस्किट रहता है एकदम सपाट,"),(26.35,26.74,"कुरकुरा,"),(27.12,28.04,"और बराबर पका हुआ।"),
(29.435,30.56,"इन छेदों को कहते हैं,"),(30.745,31.83,"डॉकिंग होल्स!"),
(33.207,34.62,"अगली बार चाय में बिस्किट डुबाओ,"),(34.936,35.85,"तो ये बात याद रखना।"),
(36.662,38.07,"ऐसी और छुपी वजहों के लिए,"),(38.237,38.75,"फॉलो करो,"),(39.081,39.6,"कभी सोचा!")]
words=[]
for a,b,txt in CH:
    ws=txt.split(); tot=sum(len(w)+1 for w in ws); t=a
    for w in ws:
        words.append([w,round(t,3)]); t+=(b-a)*(len(w)+1)/tot
def W(i): return words[i][1]
# text groups: chunk indexes + styling. big = word index within group (serif big), acc = coral accent, punch = scale-in impact
G=[([0],{"big":[1],"acc":1,"punch":[]}),([1],{"big":[4],"acc":4}),([2],{"big":[2,3],"acc":3,"punch":[3]}),
([3],{"big":[2]}),([4],{"big":[5],"acc":5}),([5],{"big":[7]}),([6],{"big":[5],"acc":5}),([7],{"big":[1],"acc":1,"punch":[1]}),
([8],{"big":[2]}),([9],{"big":[0],"acc":4}),([10],{"big":[4]}),([11],{"big":[4],"acc":4}),([12,13],{"big":[0,3],"acc":0}),
([14],{"big":[1]}),([15],{"big":[0,1],"acc":0,"punch":[0,1]}),([16],{"big":[2],"acc":2}),([17],{"big":[3]}),
([18],{"big":[2]}),([19,20],{"big":[2,3],"acc":2,"punch":[2,3]})]
idx=0; starts=[]
for a,b,txt in CH: starts.append(idx); idx+=len(txt.split())
groups=[]
for chs,st in G:
    ws=[]
    for c in chs: ws+=words[starts[c]:starts[c]+len(CH[c][2].split())]
    groups.append({"words":[[w,t,("i" if j in st.get("big",[]) else "s")+(" c" if st.get("acc")==j else "")+(" p" if j in st.get("punch",[]) else "")] for j,(w,t) in enumerate(ws)]})
for i,g in enumerate(groups):
    g["out"]=groups[i+1]["words"][0][1]-0.15 if i+1<len(groups) else 41
json.dump({"dur":40.6,"groups":groups},open("plan.json","w"),ensure_ascii=False,indent=0)
for g in groups: print(g["words"][0][1], " ".join(w[0] for w in g["words"]))
