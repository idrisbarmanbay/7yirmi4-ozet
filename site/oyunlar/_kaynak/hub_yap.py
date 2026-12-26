import json, html
from ortak import CSS_TABAN, header, OYUNLAR
ikon = {
"blok-bulmaca":'<rect x="30" y="30" width="44" height="44" rx="6" fill="#fff"/><rect x="78" y="30" width="44" height="44" rx="6" fill="#fff"/><rect x="78" y="78" width="44" height="44" rx="6"/><rect x="126" y="78" width="44" height="44" rx="6"/><rect x="30" y="126" width="44" height="44" rx="6"/><rect x="78" y="126" width="44" height="44" rx="6" fill="#fff"/>',
"mahjong":'<rect x="40" y="50" width="60" height="80" rx="8"/><rect x="100" y="50" width="60" height="80" rx="8" fill="#fff"/><rect x="70" y="30" width="60" height="80" rx="8"/><text x="100" y="86" font-size="40" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">中</text>',
"solitaire":'<rect x="35" y="40" width="70" height="100" rx="8" transform="rotate(-10 70 90)"/><rect x="95" y="40" width="70" height="100" rx="8" fill="#fff"/><text x="130" y="106" font-size="46" fill="#d4121e" stroke="none" text-anchor="middle">♥</text>',
"baglantilar":'<rect x="30" y="30" width="62" height="28" rx="6" fill="#fff"/><rect x="108" y="30" width="62" height="28" rx="6"/><rect x="30" y="76" width="62" height="28" rx="6"/><rect x="108" y="76" width="62" height="28" rx="6" fill="#fff"/><rect x="30" y="122" width="140" height="34" rx="8" fill="#fff"/>',
"yilan-oyunu":'<path d="M40 150h50V100h60V50H60" stroke-width="16"/><circle cx="150" cy="150" r="10" fill="#fff"/>',
"dama":'<rect x="30" y="20" width="140" height="140" rx="6"/><path d="M30 55h140M30 90h140M30 125h140M65 20v140M100 20v140M135 20v140"/><circle cx="82" cy="107" r="13" fill="#fff"/><circle cx="118" cy="72" r="13"/>',
"xox-oyunu":'<path d="M77 20v150M123 20v150M30 67h140M30 113h140"/><path d="M40 30l25 25M65 30l-25 25"/><circle cx="146" cy="136" r="14"/><path d="M86 76l28 28M114 76l-28 28"/>',
"adam-asmaca":'<path d="M20 180h100M50 180V15h90M50 45l30-30M140 15v23"/><circle cx="140" cy="54" r="16"/><path d="M140 70v48M140 82l-22 22M140 82l22 22M140 118l-18 32M140 118l18 32"/>',
"kelime-bulmaca":'<rect x="15" y="60" width="30" height="30" rx="5"/><rect x="50" y="60" width="30" height="30" rx="5" fill="#fff"/><rect x="85" y="60" width="30" height="30" rx="5"/><rect x="120" y="60" width="30" height="30" rx="5" fill="#fff"/><rect x="155" y="60" width="30" height="30" rx="5"/><rect x="15" y="100" width="30" height="30" rx="5"/><rect x="50" y="100" width="30" height="30" rx="5"/><rect x="85" y="100" width="30" height="30" rx="5" fill="#fff"/><rect x="120" y="100" width="30" height="30" rx="5"/><rect x="155" y="100" width="30" height="30" rx="5"/>',
"karisik-harf":'<rect x="20" y="70" width="40" height="46" rx="8" transform="rotate(-10 40 93)"/><rect x="70" y="64" width="40" height="46" rx="8" transform="rotate(8 90 87)"/><rect x="120" y="72" width="40" height="46" rx="8" transform="rotate(-6 140 95)"/><path d="M40 150c30 20 90 20 120 0" /><path d="M150 140l10 10-14 4"/>',
"genel-kultur-yarismasi":'<circle cx="100" cy="85" r="55"/><path d="M80 70a20 20 0 1 1 28 18c-6 3-8 7-8 14M100 122v4"/>',
"haftanin-haber-quizi":'<rect x="30" y="35" width="140" height="110" rx="10"/><path d="M50 60h100M50 82h60M50 102h60M50 122h100"/><rect x="122" y="78" width="28" height="30" rx="3"/>',
"dogru-mu-yanlis-mi":'<circle cx="62" cy="90" r="40"/><path d="M45 90l12 12 22-24"/><circle cx="140" cy="90" r="40"/><path d="M125 75l30 30M155 75l-30 30"/>',
"hangisi-once-oldu":'<path d="M20 90h160"/><circle cx="55" cy="90" r="12" fill="#fff"/><circle cx="145" cy="90" r="12"/><path d="M55 70V45M145 110v25"/><path d="M90 55l20 0-6-6M110 55l-6 6"/>',
"balon-patlatma":'<circle cx="70" cy="80" r="34" fill="#fff"/><circle cx="130" cy="80" r="34"/><circle cx="100" cy="132" r="34" fill="#fff"/>',
"sos-oyunu":'<text x="100" y="118" font-size="64" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">SOS</text><path d="M28 98h144"/>',
"sudoku":'<rect x="30" y="20" width="140" height="140" rx="8"/><path d="M76 20v140M124 20v140M30 66h140M30 114h140"/><text x="53" y="58" font-size="34" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">5</text><text x="148" y="152" font-size="34" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">9</text>',
"2048-oyunu":'<rect x="30" y="20" width="140" height="140" rx="12"/><text x="100" y="108" font-size="50" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">2048</text>',
"mayin-tarlasi":'<circle cx="100" cy="95" r="40" fill="#fff"/><path d="M100 35v20M100 135v20M40 95h20M140 95h20M58 53l14 14M128 123l14 14M58 137l14-14M128 67l14-14"/>',
"hafiza-oyunu":'<rect x="30" y="40" width="60" height="85" rx="10"/><rect x="110" y="40" width="60" height="85" rx="10" fill="#fff"/><text x="140" y="96" font-size="34" stroke="none" text-anchor="middle">★</text>',
"sayi-bulmaca":'<text x="100" y="95" font-size="54" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">4271</text><text x="100" y="150" font-size="34" fill="#fff" stroke="none" font-weight="800" text-anchor="middle">+1 −2</text>',
"kelime-avi":'<circle cx="85" cy="80" r="40"/><path d="M114 109l40 40"/><text x="85" y="94" font-size="38" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">A</text>',
"bir-kelime-bir-islem":'<rect x="20" y="50" width="45" height="45" rx="8"/><rect x="77" y="50" width="45" height="45" rx="8"/><rect x="134" y="50" width="45" height="45" rx="8"/><text x="100" y="150" font-size="36" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">+ − × ÷</text>',
"mini-bulmaca":'<rect x="40" y="30" width="40" height="40"/><rect x="80" y="30" width="40" height="40"/><rect x="120" y="30" width="40" height="40"/><rect x="80" y="70" width="40" height="40"/><rect x="80" y="110" width="40" height="40"/>',
"kelime-zinciri":'<rect x="20" y="70" width="70" height="40" rx="20"/><rect x="70" y="70" width="70" height="40" rx="20"/><rect x="120" y="70" width="60" height="40" rx="20"/>',
"es-zit-anlamli":'<text x="100" y="80" font-size="36" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">AK = BEYAZ</text><text x="100" y="140" font-size="36" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">AZ ≠ ÇOK</text>',
"atasozu-deyim":'<path d="M40 40h120v100H90l-30 25v-25H40z"/><path d="M62 75h76M62 105h50"/>',
"bu-kim":'<circle cx="100" cy="70" r="32"/><path d="M45 160c5-35 30-50 55-50s50 15 55 50"/><text x="100" y="82" font-size="36" fill="#fff" stroke="none" font-weight="900" text-anchor="middle">?</text>',
"bayrak-baskent":'<path d="M50 30v140"/><path d="M50 35h100l-20 30 20 30H50" fill="#fff"/>',
"plaka-il-bulmaca":'<rect x="20" y="65" width="160" height="55" rx="8" fill="#fff"/><text x="100" y="108" font-size="36" fill="#d4121e" stroke="none" font-weight="900" text-anchor="middle">34 TR</text>',
"futbolcu-tahmin":'<circle cx="100" cy="95" r="55"/><path d="M100 60l25 18-10 30H85L75 78z" fill="#fff"/>',
"hangisi-daha-buyuk":'<rect x="40" y="100" width="45" height="60"/><rect x="115" y="40" width="45" height="120" fill="#fff"/><path d="M62 85V60M52 70l10-10 10 10"/>',
"manset-tamamla":'<rect x="30" y="35" width="140" height="110" rx="10"/><path d="M50 65h100M50 95h30M120 95h30M50 120h100"/><path d="M88 103h24" stroke-dasharray="6 5"/>',
}
exec(open("hub_govde.py",encoding="utf-8").read())
open('cikti/oyunlar/index.html','w',encoding='utf-8').write(s); print(len(s))
# adam asmaca: diğer oyunlar bağlantıları + tam menü
a=open('cikti/oyunlar/adam-asmaca/index.html',encoding='utf-8').read()
if 'class="diger"' not in a:
    diger="".join(f'<a href="/oyunlar/{s}/">{n}</a>' for s,n,_ in OYUNLAR if s!="adam-asmaca")
    a=a.replace('</article>\n<footer>',f'  <h2>Diğer oyunlar</h2>\n  <div class="diger" style="display:flex;flex-wrap:wrap;gap:8px">{diger}</div>\n</article>\n<style>.diger a{{padding:7px 14px;border:1px solid var(--cizgi);border-radius:999px;background:var(--kart);font-weight:600;font-size:14px}}.diger a:hover{{border-color:var(--vurgu);color:var(--vurgu)}}</style>\n<footer>',1)
import re
a=re.sub(r'<header>.*?</header>',header(),a,count=1,flags=re.S)
if "Oyunda reklam var mı?" not in a:
    a=re.sub(r'(<meta name="description" content=")([^"]*)(")', lambda m: m.group(1)+m.group(2).rstrip()+" Reklamsız."+m.group(3), a, count=1)
    a=re.sub(r'("@type":\s*"FAQPage",\s*"mainEntity":\s*\[)', lambda m: m.group(1)+'{"@type":"Question","name":"Oyunda reklam var mı?","acceptedAnswer":{"@type":"Answer","text":"Hayır. 7yirmi4 oyunları reklamsızdır; oyun sırasında reklam, açılır pencere ya da video reklam çıkmaz."}},', a, count=1)
    a=a.replace('  <h2>Diğer oyunlar</h2>','  <h3>Oyunda reklam var mı?</h3><p>Hayır. 7yirmi4 oyunları reklamsızdır; oyun sırasında reklam, açılır pencere ya da video reklam çıkmaz. Ücretsiz ve üyeliksiz oynarsın.</p>\n  <h2>Diğer oyunlar</h2>',1)
open('cikti/oyunlar/adam-asmaca/index.html','w',encoding='utf-8').write(a); print('diger' in a)
