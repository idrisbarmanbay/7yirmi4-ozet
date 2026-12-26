GRUP = [
 ("zeka", "Zeka ve bulmaca oyunları", "Sayılarla, mantıkla ve hafızayla oynanan klasik zeka oyunları. Beynini çalıştır, rekorunu kır.",
  ["2048-oyunu","blok-bulmaca","mahjong","solitaire","balon-patlatma","yilan-oyunu","sudoku","mayin-tarlasi","hafiza-oyunu","sayi-bulmaca"]),
 ("strateji", "İki kişilik ve strateji oyunları", "Bilgisayara karşı ya da aynı cihazda arkadaşınla oynayabileceğin klasik masa ve kâğıt kalem oyunları.",
  ["dama","xox-oyunu","sos-oyunu"]),
 ("kelime", "Kelime oyunları", "Türkçe alfabenin tüm harfleriyle oynanan kelime oyunları: tahmin et, türet, bul, tamamla.",
  ["adam-asmaca","kelime-bulmaca","baglantilar","bir-kelime-bir-islem","kelime-avi","mini-bulmaca","karisik-harf","kelime-zinciri","es-zit-anlamli","atasozu-deyim"]),
 ("bilgi", "Bilgi ve genel kültür oyunları", "Tarih, coğrafya, bilim ve sanattan sorularla genel kültürünü test et.",
  ["genel-kultur-yarismasi","bu-kim","bayrak-baskent","plaka-il-bulmaca","dogru-mu-yanlis-mi","hangisi-once-oldu","hangisi-daha-buyuk"]),
 ("gundem", "Gündem ve spor oyunları", "Haftanın haberleri ve güncel futbol kadrolarıyla düzenli yenilenen oyunlar.",
  ["haftanin-haber-quizi","manset-tamamla","futbolcu-tahmin"]),
]
AD = {s: (n, d) for s, n, d in OYUNLAR}
SIRA = sum([g[3] for g in GRUP], [])
assert sorted(SIRA) == sorted(AD), set(AD) ^ set(SIRA)
def kartH(s):
    n, d = AD[s]
    ek = {"kelime-bulmaca":"wordle","2048-oyunu":"sayi birlestirme","mayin-tarlasi":"minesweeper","hafiza-oyunu":"eslestirme memory kart","bir-kelime-bir-islem":"islem sayi","mini-bulmaca":"cengel","futbolcu-tahmin":"futbol galatasaray fenerbahce besiktas trabzonspor","bayrak-baskent":"ulke cografya","plaka-il-bulmaca":"il sehir cografya","atasozu-deyim":"atasozleri deyimler","es-zit-anlamli":"esanlamli zitanlamli","haftanin-haber-quizi":"haber gundem","manset-tamamla":"haber gundem","genel-kultur-yarismasi":"quiz bilgi","bu-kim":"unlu","sudoku":"rakam","balon-patlatma":"bubble shooter balon renk","sos-oyunu":"sos iki kisilik 2 kisilik kagit kalem","blok-bulmaca":"block blast block puzzle tetris blok","mahjong":"mahjong solitaire tas eslestirme","solitaire":"klondike iskambil kart sabir","baglantilar":"connections kelime gruplama","yilan-oyunu":"snake nokia yilan solucan","dama":"turk damasi iki kisilik 2 kisilik","xox-oyunu":"tic tac toe iki kisilik 2 kisilik x o x"}.get(s, "")
    return ('<a class="oy" data-ara="' + html.escape(n + " " + d + " " + ek + " " + s.replace("-", " ")) + '" href="/oyunlar/' + s + '/"><div class="resim"><svg viewBox="0 0 200 190" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + ikon[s] + '</svg></div><div class="yazi"><h3>' + html.escape(n) + '</h3><p>' + html.escape(d) + '</p><span>Hemen oyna</span></div></a>')
bolumler = "".join('<section class="grup" id="%s"><h2>%s</h2><p class="gacik">%s</p><div class="liste">%s</div></section>' % (k, b, a, "".join(kartH(x) for x in l)) for k, b, a, l in GRUP)
cipler = "".join('<a href="#%s">%s</a>' % (k, b) for k, b, _, _ in GRUP)
toplam = len(OYUNLAR)
sss = [("7yirmi4 oyunları ücretsiz mi?", "Evet. Tüm oyunlar tamamen ücretsizdir; üyelik, indirme ya da uygulama kurulumu gerekmez."),
 ("Oyunlarda reklam var mı?", "Hayır. 7yirmi4 oyunları reklamsızdır; oyun sırasında reklam, açılır pencere ya da video reklam çıkmaz."),
 ("Oyunlar telefonda oynanır mı?", "Evet. Oyunlar telefon, tablet ve bilgisayarda tarayıcıdan çalışır. Kelime oyunlarında ekranda Türkçe Q klavye bulunur; 2048 ve Mayın Tarlası gibi oyunlar dokunmatik ekrana göre tasarlanmıştır."),
 ("Günlük oyun sınırı var mı?", "Hayır. Wordle gibi günde tek oyunla sınırlı değildir; tüm oyunlar sınırsızdır, bir tur bitince hemen yenisine geçebilirsin."),
 ("Hangi oyunlar Türkçe harfleri destekliyor?", "Adam Asmaca, 5 Harfli Kelime Bulmaca, Mini Bulmaca, Kelime Avı, Karışık Harf, Bir Kelime Bir İşlem ve Kelime Zinciri Ç, Ğ, I, İ, Ö, Ş, Ü harflerinin tamamını destekler."),
 ("Skorum ve rekorlarım kaydediliyor mu?", "En iyi serin, rekor sürelerin ve istatistiklerin kendi tarayıcında saklanır; hesap açman gerekmez."),
 ("Sonucumu nasıl paylaşırım?", "Her oyunda Paylaş düğmesi Instagram hikayesine uygun dikey bir görsel oluşturur. Görseli hikayende paylaşabilir ya da WhatsApp, X, Facebook ve Telegram'a gönderebilirsin."),
 ("Oyunlar ne sıklıkla güncelleniyor?", "Haftanın Haber Quizi her hafta, Manşet Tamamla Günün Özeti yayımlandıkça, Futbolcu Tahmin kadroları transferlerle birlikte güncellenir. Diğer oyunlarda soru ve kelime havuzları düzenli olarak genişletilir."),
 ("Çocuklar oynayabilir mi?", "Evet. Hafıza Kartları, 2048, Kelime Avı, Adam Asmaca ve Eş ve Zıt Anlamlı Kelimeler gibi oyunlar her yaşa uygundur.")]
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "7yirmi4 Oyunlar – Ücretsiz Online Oyunlar", "url": "https://7yirmi4.com/oyunlar/", "inLanguage": "tr",
      "description": f"{toplam} ücretsiz ve reklamsız online kelime, zeka ve bilgi oyunu.", "isPartOf": {"@type": "WebSite", "name": "7yirmi4", "url": "https://7yirmi4.com/"},
      "potentialAction": {"@type": "SearchAction", "target": "https://7yirmi4.com/oyunlar/?ara={search_term_string}", "query-input": "required name=search_term_string"},
      "mainEntity": {"@type": "ItemList", "numberOfItems": toplam, "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"https://7yirmi4.com/oyunlar/{x}/", "name": AD[x][0]} for i, x in enumerate(SIRA)]}}
ldb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "7yirmi4", "item": "https://7yirmi4.com/"}, {"@type": "ListItem", "position": 2, "name": "Oyunlar", "item": "https://7yirmi4.com/oyunlar/"}]}
ldf = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in sss]}
L = lambda s: f'<a href="/oyunlar/{s}/">{AD[s][0]}</a>'
SSS_H = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in sss)
LDJ = json.dumps([ld, ldb, ldf], ensure_ascii=False)
s = f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ücretsiz ve Reklamsız Online Oyunlar – {toplam} Kelime, Zeka ve Bilgi Oyunu | 7yirmi4</title>
<meta name="description" content="Reklamsız, üyeliksiz ve ücretsiz {toplam} online oyun: 2048, blok bulmaca, mahjong, solitaire, dama, yılan oyunu, Türkçe Connections, sudoku, adam asmaca, 5 harfli kelime bulmaca (Türkçe Wordle), Bir Kelime Bir İşlem, kelime avı, mini bulmaca, mayın tarlası, futbolcu tahmin, bayrak-başkent ve genel kültür yarışması. Telefonda da oyna.">
<meta name="keywords" content="ücretsiz online oyunlar, reklamsız oyunlar, reklamsız online oyun, online oyun oyna, kelime oyunları, zeka oyunları, bilgi yarışması, türkçe kelime oyunları, beyin oyunları, bulmaca oyunları, 2048, blok bulmaca, block blast, mahjong, solitaire, dama, türk daması, yılan oyunu, snake, xox, tic tac toe, connections türkçe, iki kişilik oyunlar, sudoku, adam asmaca, wordle türkçe, bir kelime bir işlem, kelime avı, mayın tarlası, genel kültür yarışması">
<link rel="canonical" href="https://7yirmi4.com/oyunlar/"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="7yirmi4"><meta property="og:locale" content="tr_TR">
<meta property="og:title" content="7yirmi4 Oyunlar – {toplam} ücretsiz ve reklamsız online oyun"><meta property="og:description" content="2048, blok bulmaca, mahjong, solitaire, dama, sudoku, adam asmaca, Türkçe Wordle, Bir Kelime Bir İşlem ve daha fazlası. Üyeliksiz, sınırsız, telefonda da çalışır."><meta property="og:url" content="https://7yirmi4.com/oyunlar/"><meta property="og:image" content="https://7yirmi4.com/favicon-192.png">
<meta name="twitter:card" content="summary"><meta name="twitter:title" content="7yirmi4 Oyunlar – {toplam} ücretsiz online oyun">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any"><meta name="theme-color" content="#d4121e">
<style>{CSS_TABAN}
.hub{{max-width:1120px;margin:0 auto;padding:18px 16px 40px}}
.hub h1{{font-size:30px;margin:0 0 4px;letter-spacing:-.5px}}.hub .giris{{color:var(--soluk);margin:0 0 12px;max-width:760px}}
.arama{{position:relative;max-width:520px;margin:0 0 12px}}.arama input{{width:100%;font-size:16px;padding:12px 96px 12px 42px;border:2px solid var(--cizgi);border-radius:999px;background:var(--kart) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' fill='none' stroke='%23636875' stroke-width='2.4' stroke-linecap='round'%3E%3Ccircle cx='8' cy='8' r='6'/%3E%3Cpath d='m13 13 4 4'/%3E%3C/svg%3E") no-repeat 16px center;color:var(--yazi)}}.arama input:focus{{outline:none;border-color:var(--vurgu)}}.arama span{{position:absolute;right:46px;pointer-events:none;top:50%;transform:translateY(-50%);font-size:13px;color:var(--soluk)}}
.cip{{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 18px}}.cip a{{padding:7px 14px;border:1px solid var(--cizgi);background:var(--kart);border-radius:999px;font-weight:700;font-size:14px}}.cip a:hover{{border-color:var(--vurgu);color:var(--vurgu)}}
.grup{{margin:0 0 30px;scroll-margin-top:10px}}.grup>h2{{font-size:23px;margin:0 0 2px}}.gacik{{color:var(--soluk);margin:0 0 12px;font-size:15px}}
.liste{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}}
.oy{{display:block;background:var(--kart);border:1px solid var(--cizgi);border-radius:16px;overflow:hidden;transition:transform .15s,border-color .15s}}
.oy:hover{{transform:translateY(-2px);border-color:var(--vurgu)}}
.oy .resim{{background:linear-gradient(135deg,#e01b28,#8f0a13);height:140px;display:grid;place-items:center}}.oy .resim svg{{height:104px}}
.oy .yazi{{padding:12px 14px 14px}}.oy h3{{margin:0 0 4px;font-size:19px}}.oy p{{margin:0 0 10px;color:var(--soluk);font-size:14px;min-height:42px}}
.oy span{{display:inline-block;background:var(--vurgu);color:#fff;font-weight:700;font-size:14px;padding:7px 16px;border-radius:999px}}
.metin{{max-width:780px;line-height:1.7;margin-top:10px}}.metin h2{{font-size:21px;margin:26px 0 6px}}.metin h3{{font-size:17px;margin:16px 0 4px}}
.metin a{{color:var(--vurgu);font-weight:600}}.metin ul{{padding-left:20px}}
</style></head><body>
{header()}
<main class="hub">
  <p style="font-size:13px;color:var(--soluk);margin:0 0 6px"><a href="/">7yirmi4</a> › Oyunlar</p>
  <h1>Ücretsiz ve Reklamsız Online Oyunlar</h1>
  <p class="giris">{toplam} ücretsiz, <strong>reklamsız</strong>, üyeliksiz ve sınırsız oyun: kelime oyunları, zeka oyunları, bilgi yarışmaları ve gündem oyunları. Hepsi tarayıcıda açılır; telefon, tablet ve bilgisayarda oynanır.</p>
  <div class="arama"><input id="oyunAra" type="search" placeholder="Oyun ara… (ör. sudoku, kelime, futbol)" aria-label="Oyun ara" autocomplete="off"><span id="araSonuc"></span></div>
  <div class="cip">{cipler}</div>
  <p id="sonucYok" hidden style="color:var(--soluk);font-weight:600">Aradığın oyun bulunamadı. Başka bir kelime dene.</p>
  {bolumler}
  <article class="metin">
    <h2>7yirmi4 Oyunlar: indirmeden, üye olmadan oyna</h2>
    <p>7yirmi4 Oyunlar, haber okurken kısa bir mola vermek ya da beynini çalıştırmak isteyenler için hazırlanmış ücretsiz bir <strong>online oyun</strong> köşesidir. Uygulama indirmen, hesap açman ya da bir şey ödemen gerekmez; oyuna tıkla ve hemen başla. Oyunlar tamamen <strong>reklamsızdır</strong>: oyun sırasında reklam, açılır pencere ya da video reklam çıkmaz, dikkatin dağılmaz. Tüm oyunlar Türkçe hazırlanmıştır ve Ç, Ğ, İ, Ö, Ş, Ü dahil Türk alfabesinin bütün harflerini destekler.</p>
    <h2>Zeka ve bulmaca oyunları</h2>
    <p>Klasiklerin ve en çok oynanan tarayıcı oyunlarının hepsi burada. {L("2048-oyunu")} ile kareleri kaydırıp aynı sayıları birleştir, Block Blast tarzı {L("blok-bulmaca")} ile satır ve sütunları patlat, {L("mahjong")} ile katmanlı taşları eşleştir, Windows klasiği {L("solitaire")} ile kartları as'tan papaza diz, {L("balon-patlatma")} ile aynı renkten balonları patlat, Nokia efsanesi {L("yilan-oyunu")} ile elmaları topla, {L("sudoku")} ile her seferinde yeniden üretilen tek çözümlü bulmacaları çöz. {L("mayin-tarlasi")} mantık yürütmeyi, {L("hafiza-oyunu")} kısa süreli belleği, {L("sayi-bulmaca")} ise artı-eksi ipuçlarıyla tahmin becerisini geliştirir. Bu oyunlar dikkat, problem çözme ve odaklanma için iyi bir <strong>beyin egzersizi</strong>dir.</p>
    <h2>İki kişilik ve strateji oyunları</h2>
    <p>Arkadaşınla aynı telefonda ya da bilgisayara karşı oynayabileceğin klasikler: kahvehanelerin vazgeçilmezi {L("dama")} (Türk daması; zorunlu alma ve dama kurallarıyla), herkesin çocukken oynadığı {L("xox-oyunu")} (tic tac toe) ve okul sıralarının oyunu {L("sos-oyunu")}. Bilgisayar rakibin acemi, usta ve uzman seviyeleri var.</p>
    <h2>Türkçe kelime oyunları</h2>
    <p>Wordle'ın Türkçe ve sınırsız sürümü {L("kelime-bulmaca")}, NYT Connections'ın Türkçe karşılığı {L("baglantilar")}, klasik {L("adam-asmaca")}, televizyonun efsane yarışmasından {L("bir-kelime-bir-islem")}, harf tablosunda gizli kelimeleri aradığın {L("kelime-avi")}, ipuçlarıyla çözülen {L("mini-bulmaca")} (çengel bulmaca), anagram oyunu {L("karisik-harf")} ve bilgisayara karşı oynanan {L("kelime-zinciri")} bunlardan bazıları. Okul ve LGS tekrarı için {L("es-zit-anlamli")} ile {L("atasozu-deyim")} oyunları da Türkçe kelime bilgisini eğlenceli biçimde pekiştirir.</p>
    <h2>Bilgi yarışmaları ve genel kültür oyunları</h2>
    <p>{L("genel-kultur-yarismasi")} süreli dört şıklı sorularla tarih, coğrafya, bilim ve edebiyatı kapsar. {L("bu-kim")} ipuçlarından ünlüyü bulmanı, {L("bayrak-baskent")} dünya ülkelerinin bayrak ve başkentlerini, {L("plaka-il-bulmaca")} ise 81 ilin plaka kodlarını ve bölgelerini sorar. {L("dogru-mu-yanlis-mi")} yaygın yanlış bilinenleri düzeltir, {L("hangisi-once-oldu")} tarih bilgini, {L("hangisi-daha-buyuk")} ise ülke yüzölçümleri, dağ yükseklikleri ve nehir uzunlukları üzerinden tahmin gücünü sınar.</p>
    <h2>Gündem ve spor oyunları</h2>
    <p>7yirmi4'ün haber içeriğiyle beslenen oyunlar düzenli olarak yenilenir. {L("haftanin-haber-quizi")} her hafta Günün Özeti'nden derlenen 12 soruyla gündemi ne kadar takip ettiğini ölçer; {L("manset-tamamla")} gerçek haber cümlelerindeki eksik kelimeyi sorar. Futbolseverler için {L("futbolcu-tahmin")} Galatasaray, Fenerbahçe, Beşiktaş ve Trabzonspor'un güncel kadrolarıyla ve efsane futbolcularla oynanır.</p>
    <h2>Seviyeler, rekorlar ve paylaşım</h2>
    <ul><li><strong>Kolay, orta ve zor seviyeler:</strong> Oyunların çoğunda zorluk seviyesi seçebilirsin; süre, kelime uzunluğu ya da alan büyüklüğü seviyeye göre değişir.</li><li><strong>Sınırsız oyun:</strong> Günde tek oyun sınırı yoktur; bir tur bittiğinde yenisi hemen başlar.</li><li><strong>Rekorlar:</strong> En iyi serin, en kısa süren ve istatistiklerin tarayıcında saklanır.</li><li><strong>Hikayede paylaş:</strong> Sonucunu Instagram hikayesine uygun görselle ya da WhatsApp, X, Facebook ve Telegram üzerinden arkadaşlarınla paylaş.</li></ul>
    <h2>Sık sorulan sorular</h2>
    {SSS_H}
  </article>
</main>
<footer><div class="sar">© 7yirmi4 · <a href="/">Ana sayfa</a> · <a href="/?k=ozet">Günün Özeti</a> · <a href="/?k=analiz">Analiz</a> · <a href="/?k=maclar">Maç Saatleri</a></div></footer>
<script>
(function(){{ const g=document.getElementById("oyunAra"), say=document.getElementById("araSonuc"), yok=document.getElementById("sonucYok"), cip=document.querySelector(".cip");
  const norm=t=>t.toLocaleLowerCase("tr-TR").normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/ı/g,"i");
  const kartlar=[...document.querySelectorAll("a.oy")].map(a=>[a,norm(a.dataset.ara)]);
  function filtre(){{ const q=norm(g.value.trim()); let n=0;
    kartlar.forEach(([a,t])=>{{ const ok=!q||q.split(/\s+/).every(w=>t.includes(w)); a.style.display=ok?"":"none"; if(ok) n++; }});
    document.querySelectorAll(".grup").forEach(s=>{{ s.style.display=[...s.querySelectorAll("a.oy")].some(a=>a.style.display!=="none")?"":"none"; }});
    say.textContent=q?n+" oyun":""; yok.hidden=n>0; cip.style.display=q?"none":""; }}
  g.addEventListener("input",filtre);
  const p=new URLSearchParams(location.search).get("ara"); if(p){{ g.value=p; filtre(); }}
}})();
</script>
<script type="application/ld+json">{LDJ}</script>
</body></html>"""
