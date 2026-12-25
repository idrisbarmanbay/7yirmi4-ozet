import json, html
from ortak import CSS_TABAN, header, OYUNLAR
ikon = {
"adam-asmaca":'<path d="M20 180h100M50 180V15h90M50 45l30-30M140 15v23"/><circle cx="140" cy="54" r="16"/><path d="M140 70v48M140 82l-22 22M140 82l22 22M140 118l-18 32M140 118l18 32"/>',
"kelime-bulmaca":'<rect x="15" y="60" width="30" height="30" rx="5"/><rect x="50" y="60" width="30" height="30" rx="5" fill="#fff"/><rect x="85" y="60" width="30" height="30" rx="5"/><rect x="120" y="60" width="30" height="30" rx="5" fill="#fff"/><rect x="155" y="60" width="30" height="30" rx="5"/><rect x="15" y="100" width="30" height="30" rx="5"/><rect x="50" y="100" width="30" height="30" rx="5"/><rect x="85" y="100" width="30" height="30" rx="5" fill="#fff"/><rect x="120" y="100" width="30" height="30" rx="5"/><rect x="155" y="100" width="30" height="30" rx="5"/>',
"karisik-harf":'<rect x="20" y="70" width="40" height="46" rx="8" transform="rotate(-10 40 93)"/><rect x="70" y="64" width="40" height="46" rx="8" transform="rotate(8 90 87)"/><rect x="120" y="72" width="40" height="46" rx="8" transform="rotate(-6 140 95)"/><path d="M40 150c30 20 90 20 120 0" /><path d="M150 140l10 10-14 4"/>',
"genel-kultur-yarismasi":'<circle cx="100" cy="85" r="55"/><path d="M80 70a20 20 0 1 1 28 18c-6 3-8 7-8 14M100 122v4"/>',
"haftanin-haber-quizi":'<rect x="30" y="35" width="140" height="110" rx="10"/><path d="M50 60h100M50 82h60M50 102h60M50 122h100"/><rect x="122" y="78" width="28" height="30" rx="3"/>',
"dogru-mu-yanlis-mi":'<circle cx="62" cy="90" r="40"/><path d="M45 90l12 12 22-24"/><circle cx="140" cy="90" r="40"/><path d="M125 75l30 30M155 75l-30 30"/>',
"hangisi-once-oldu":'<path d="M20 90h160"/><circle cx="55" cy="90" r="12" fill="#fff"/><circle cx="145" cy="90" r="12"/><path d="M55 70V45M145 110v25"/><path d="M90 55l20 0-6-6M110 55l-6 6"/>',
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
kart = "".join(f'''<a class="oy" href="/oyunlar/{s}/"><div class="resim"><svg viewBox="0 0 200 190" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{ikon[s]}</svg></div><div class="yazi"><h2>{html.escape(n)}</h2><p>{html.escape(d)}</p><span>Hemen oyna</span></div></a>''' for s,n,d in OYUNLAR)
ld={"@context":"https://schema.org","@type":"CollectionPage","name":"7yirmi4 Oyunlar","url":"https://7yirmi4.com/oyunlar/","hasPart":[{"@type":"VideoGame","name":n,"url":f"https://7yirmi4.com/oyunlar/{s}/"} for s,n,_ in OYUNLAR]}
sss=[("Oyunlar ücretsiz mi?","Evet, tüm oyunlar ücretsizdir; üyelik ya da indirme gerekmez."),("Telefonda oynanır mı?","Evet, tüm oyunlar telefon, tablet ve bilgisayar tarayıcısında çalışır."),("Skorumu paylaşabilir miyim?","Her oyunda Instagram hikayesine uygun bir sonuç görseli oluşturulur; WhatsApp, X, Facebook ve Telegram'da da paylaşabilirsin.")]
ldf={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in sss]}
s=f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Online Oyunlar – Ücretsiz Kelime, Zeka ve Bilgi Oyunları | 7yirmi4</title>
<meta name="description" content="7yirmi4 Oyunlar: sudoku, adam asmaca, 5 harfli kelime bulmaca, Bir Kelime Bir İşlem, kelime avı, mini bulmaca, 2048, mayın tarlası, futbolcu tahmin, bayrak-başkent, genel kültür yarışması ve daha fazlası. Ücretsiz, üyeliksiz, sınırsız.">
<meta name="keywords" content="online oyunlar, ücretsiz oyunlar, kelime oyunları, zeka oyunları, bilgi yarışması, sudoku, adam asmaca, wordle türkçe, bir kelime bir işlem, kelime avı, 2048, mayın tarlası">
<link rel="canonical" href="https://7yirmi4.com/oyunlar/"><meta name="robots" content="index,follow">
<meta property="og:title" content="7yirmi4 Oyunlar"><meta property="og:description" content="Ücretsiz Türkçe kelime ve bilgi oyunları."><meta property="og:url" content="https://7yirmi4.com/oyunlar/"><meta property="og:image" content="https://7yirmi4.com/favicon-192.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any"><meta name="theme-color" content="#d4121e">
<style>{CSS_TABAN}
.hub{{max-width:1120px;margin:0 auto;padding:18px 16px 40px}}
.hub h1{{font-size:30px;margin:0 0 4px;letter-spacing:-.5px}}.hub>p{{color:var(--soluk);margin:0 0 18px}}
.liste{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}}
.oy{{display:block;background:var(--kart);border:1px solid var(--cizgi);border-radius:16px;overflow:hidden;transition:transform .15s,border-color .15s}}
.oy:hover{{transform:translateY(-2px);border-color:var(--vurgu)}}
.oy .resim{{background:linear-gradient(135deg,#e01b28,#8f0a13);height:140px;display:grid;place-items:center}}.oy .resim svg{{height:104px}}
.oy .yazi{{padding:12px 14px 14px}}.oy h2{{margin:0 0 4px;font-size:19px}}.oy p{{margin:0 0 10px;color:var(--soluk);font-size:14px;min-height:42px}}
.oy span{{display:inline-block;background:var(--vurgu);color:#fff;font-weight:700;font-size:14px;padding:7px 16px;border-radius:999px}}
.metin{{max-width:760px;line-height:1.65;margin-top:30px}}.metin h2{{font-size:20px;margin:22px 0 6px}}.metin h3{{font-size:17px;margin:14px 0 4px}}
</style></head><body>
{header()}
<main class="hub">
  <h1>Oyunlar</h1>
  <p>Ücretsiz, üyeliksiz, tarayıcıda oynanan Türkçe kelime ve bilgi oyunları. Telefon ve bilgisayarda çalışır.</p>
  <div class="liste">{kart}</div>
  <section class="metin">
    <h2>Ücretsiz online kelime ve bilgi oyunları</h2>
    <p>7yirmi4 Oyunlar'da Türkçe alfabenin tüm harfleriyle oynanan kelime oyunları ve genel kültürünü test eden bilgi yarışmaları bir arada. <strong>Online adam asmaca oyna</strong>, Wordle benzeri <strong>5 harfli kelime bulmaca</strong> ile kelimeyi 6 denemede bul, <strong>karışık harf</strong> oyununda anagram çöz. Bilgini ölçmek için süreli <strong>genel kültür yarışması</strong>, her hafta yenilenen <strong>haftanın haber quizi</strong>, hızlı <strong>doğru mu yanlış mı</strong> turları ve tarih bilgini sınayan <strong>hangisi önce oldu</strong> oyunu seni bekliyor.</p>
    <p>Zeka oyunlarını sevenler için <strong>sudoku</strong>, <strong>2048</strong>, <strong>mayın tarlası</strong>, <strong>hafıza kartları</strong> ve <strong>sayı bulmaca</strong>; kelime meraklıları için <strong>Bir Kelime Bir İşlem</strong>, <strong>kelime avı</strong>, <strong>mini bulmaca</strong>, <strong>kelime zinciri</strong>, <strong>eş ve zıt anlamlı kelimeler</strong> ile <strong>atasözü ve deyim tamamlama</strong> var. Bilgi oyunlarında <strong>Bu Kim?</strong>, <strong>bayrak ve başkent</strong>, <strong>plaka kodu</strong>, <strong>futbolcu tahmin</strong>, <strong>hangisi daha büyük</strong> ve gündemden <strong>manşet tamamla</strong> seni bekliyor.</p>
    <p>Oyunların çoğunda kolay, orta ve zor seviyeler bulunur; oyunlar sınırsızdır ve skorun, en iyi serin tarayıcında saklanır. Sonucunu Instagram hikayende ya da WhatsApp'ta paylaşıp arkadaşlarınla yarışabilirsin.</p>
    <h2>Sık sorulan sorular</h2>
    {"".join(f"<h3>{q}</h3><p>{a}</p>" for q,a in sss)}
  </section>
</main>
<footer><div class="sar">© 7yirmi4 · <a href="/">Ana sayfa</a> · <a href="/?k=analiz">Analiz</a></div></footer>
<script type="application/ld+json">{json.dumps([ld,ldf],ensure_ascii=False)}</script>
</body></html>'''
open('cikti/oyunlar/index.html','w',encoding='utf-8').write(s); print(len(s))
# adam asmaca: diğer oyunlar bağlantıları + tam menü
a=open('cikti/oyunlar/adam-asmaca/index.html',encoding='utf-8').read()
if 'class="diger"' not in a:
    diger="".join(f'<a href="/oyunlar/{s}/">{n}</a>' for s,n,_ in OYUNLAR if s!="adam-asmaca")
    a=a.replace('</article>\n<footer>',f'  <h2>Diğer oyunlar</h2>\n  <div class="diger" style="display:flex;flex-wrap:wrap;gap:8px">{diger}</div>\n</article>\n<style>.diger a{{padding:7px 14px;border:1px solid var(--cizgi);border-radius:999px;background:var(--kart);font-weight:600;font-size:14px}}.diger a:hover{{border-color:var(--vurgu);color:var(--vurgu)}}</style>\n<footer>',1)
import re
a=re.sub(r'<header>.*?</header>',header(),a,count=1,flags=re.S)
open('cikti/oyunlar/adam-asmaca/index.html','w',encoding='utf-8').write(a); print('diger' in a)
