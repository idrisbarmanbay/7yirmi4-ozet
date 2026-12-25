import json,re
H={};k=None
for l in open('kelimeler.txt',encoding='utf-8'):
    l=l.strip()
    if l.startswith('#'): k=l[1:]; H[k]=[]
    elif '|' in l: w,i=l.split('|',1); H[k].append([w,i])
# Genel Kültür başa
H={'Genel Kültür':H.pop('Genel Kültür'),**H}
n=sum(len(v) for v in H.values())
s=open('sablon.html',encoding='utf-8').read()
faq=re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>',s.split('Sık sorulan sorular')[1])
strip=lambda t:re.sub('<[^>]+>','',t)
ld=[{"@context":"https://schema.org","@type":["VideoGame","WebApplication"],"name":"7yirmi4 Adam Asmaca","alternateName":["Adam Asmaca Oyunu","Online Adam Asmaca"],"url":"https://7yirmi4.com/oyunlar/adam-asmaca/","description":"Kolay, orta ve zor seviyeli, genel kültür ağırlıklı, sınırsız Türkçe online adam asmaca oyunu.","inLanguage":"tr","genre":["Kelime oyunu","Bilgi yarışması"],"gamePlatform":"Web tarayıcı","applicationCategory":"GameApplication","operatingSystem":"Tümü","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"TRY"},"publisher":{"@type":"Organization","name":"7yirmi4","url":"https://7yirmi4.com/"}},
 {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"7yirmi4","item":"https://7yirmi4.com/"},{"@type":"ListItem","position":2,"name":"Oyunlar","item":"https://7yirmi4.com/oyunlar/"},{"@type":"ListItem","position":3,"name":"Adam Asmaca","item":"https://7yirmi4.com/oyunlar/adam-asmaca/"}]},
 {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in faq]}]
s=s.replace('__LDJSON__',json.dumps(ld,ensure_ascii=False).replace('</','<\\/'))
s=s.replace('__KELIMELER__',json.dumps(H,ensure_ascii=False,separators=(',',':')))
s=s.replace('yüzlerce Türkçe kelime',f'{n} Türkçe kelime',1)
import os; os.makedirs('cikti/oyunlar/adam-asmaca',exist_ok=True)
open('cikti/oyunlar/adam-asmaca/index.html','w',encoding='utf-8').write(s)
print(n, len(s), list(H)[:3], len(faq))
