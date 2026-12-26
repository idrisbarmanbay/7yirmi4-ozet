import json, re, html

NAV = [("/", "Tümü"), ("/?k=ozet", "Günün Özeti"), ("/?k=analiz", "Analiz"), ("/oyunlar/", "Oyunlar"),
       ("/?k=maclar", "Maç Saatleri"), ("/?k=rehber", "Rehber"), ("/?k=gundem", "Gündem"), ("/?k=ekonomi", "Ekonomi"),
       ("/?k=dunya", "Dünya"), ("/?k=spor", "Spor"), ("/?k=teknoloji", "Teknoloji"), ("/?k=siyaset", "Siyaset"),
       ("/?k=saglik", "Sağlık"), ("/?k=magazin", "Magazin"), ("/?k=yasam", "Yaşam"), ("/?k=kultur", "Kültür-Sanat")]

OYUNLAR = [
 ("2048-oyunu", "2048", "Kaydır, aynı sayıları birleştir, 2048'e ulaş."),
 ("blok-bulmaca", "Blok Bulmaca", "Blokları 8×8 tahtaya yerleştir, satır ve sütunları patlat; Block Blast tarzı."),
 ("mahjong", "Mahjong", "Aynı resimli serbest taşları eşleştir, katmanlı masayı temizle."),
 ("solitaire", "Solitaire", "Klasik Klondike iskambil oyunu; kartları as'tan papaza diz."),
 ("baglantilar", "Bağlantılar", "16 kelimeyi 4 gizli gruba ayır; Türkçe Connections."),
 ("yilan-oyunu", "Yılan Oyunu", "Klasik Nokia yılanı: elmaları ye, uza, kuyruğuna çarpma."),
 ("dama", "Dama", "Türk daması; bilgisayara karşı ya da iki kişilik."),
 ("xox-oyunu", "XOX", "Tic tac toe; bilgisayara karşı 3 seviye ya da iki kişilik."),
 ("balon-patlatma", "Balon Patlatma", "Aynı renkten üç balonu birleştir, patlat; renkli bubble shooter."),
 ("sos-oyunu", "SOS Oyunu", "S ve O yaz, SOS'u tamamla. Bilgisayara karşı ya da iki kişilik."),
 ("adam-asmaca", "Adam Asmaca", "Kolay, orta ve zor seviye; genel kültür ağırlıklı sınırsız kelime."),
 ("kelime-bulmaca", "5 Harfli Kelime Bulmaca", "6 denemede gizli kelimeyi bul. Yeşil, sarı, gri ipuçlarıyla."),
 ("karisik-harf", "Karışık Harf", "Harfleri karışık kelimeyi süre bitmeden düzelt."),
 ("genel-kultur-yarismasi", "Genel Kültür Yarışması", "Süreli, 4 şıklı sorular; tarih, coğrafya, bilim, edebiyat, spor."),
 ("haftanin-haber-quizi", "Haftanın Haber Quizi", "Bu haftanın gündeminden 12 soru. Haberleri ne kadar takip ettin?"),
 ("dogru-mu-yanlis-mi", "Doğru mu Yanlış mı?", "Bilgi doğru mu yanlış mı? Hızlı karar ver, seriyi uzat."),
 ("hangisi-once-oldu", "Hangisi Önce Oldu?", "İki olaydan hangisinin önce yaşandığını tahmin et."),
 ("sudoku", "Sudoku", "Kolay, orta ve zor sınırsız sudoku. Not alma ve ipucu desteği."),
 ("mayin-tarlasi", "Mayın Tarlası", "Klasik mayın tarlası; bayrak koy, mayınlara basmadan alanı temizle."),
 ("hafiza-oyunu", "Hafıza Kartları", "Kartları çevir, eşleri bul. En az hamlede bitir."),
 ("sayi-bulmaca", "Sayı Bulmaca", "Gizli sayıyı artı ve eksi ipuçlarıyla bul."),
 ("kelime-avi", "Kelime Avı", "Harf tablosunda gizlenen kelimeleri bul."),
 ("bir-kelime-bir-islem", "Bir Kelime Bir İşlem", "Harflerden en uzun kelimeyi kur, sayılarla hedefi tuttur."),
 ("mini-bulmaca", "Mini Bulmaca", "İpuçlarıyla çözülen küçük çengel bulmaca; her seferinde yeni."),
 ("kelime-zinciri", "Kelime Zinciri", "Son harfle başlayan kelimeyi bul, zinciri koparma."),
 ("es-zit-anlamli", "Eş ve Zıt Anlamlı", "Kelimenin eş ya da zıt anlamlısını hızlıca seç."),
 ("atasozu-deyim", "Atasözü ve Deyim Tamamlama", "Eksik kelimeyi bul, atasözünü ve deyimi tamamla."),
 ("bu-kim", "Bu Kim?", "İpuçlarından ünlü kişiyi tahmin et. Az ipucu, çok puan."),
 ("bayrak-baskent", "Bayrak ve Başkent", "Bayraktan ülkeyi, ülkeden başkenti bul."),
 ("plaka-il-bulmaca", "Plaka Kodu: Hangi İl?", "Plaka kodundan ili, ilden plakayı bul; 81 il."),
 ("futbolcu-tahmin", "Futbolcu Tahmin", "Milliyet, takım, mevki, yaş ipuçlarıyla gizli futbolcuyu bul; güncel kadrolar ve efsaneler."),
 ("hangisi-daha-buyuk", "Hangisi Daha Büyük?", "Yüzölçümü, yükseklik, uzunluk: hangisi daha büyük?"),
 ("manset-tamamla", "Manşet Tamamla", "Haftanın gerçek haber başlıklarındaki eksik kelimeyi bul."),
]

CSS_TABAN = r"""
:root{--zemin:#f4f2ee;--kart:#fff;--yazi:#16181d;--soluk:#636875;--cizgi:#e2ded6;--vurgu:#d4121e;--vurgu-yazi:#fff;--yesil:#1f8a4c;--sari:#c99a06}
@media(prefers-color-scheme:dark){:root{--zemin:#0f1114;--kart:#181b20;--yazi:#eceef2;--soluk:#9aa0ad;--cizgi:#282c34;--vurgu:#ff3b47;--yesil:#3fbf74;--sari:#d9ab1f}}
*{box-sizing:border-box}
body{margin:0;background:var(--zemin);color:var(--yazi);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:inherit;text-decoration:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
.sar{max-width:1120px;margin:0 auto;padding:0 16px}
header{background:var(--kart);border-bottom:3px solid var(--vurgu);position:relative;z-index:5}
.ust{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 0}
.logo{font-weight:900;font-size:30px;letter-spacing:-1.5px;line-height:1}
.logo b{background:var(--vurgu);color:var(--vurgu-yazi);padding:2px 8px;border-radius:6px;margin-right:2px}
nav{display:flex;gap:4px;overflow-x:auto;padding-bottom:10px;scrollbar-width:none}
nav a{padding:6px 14px;border-radius:999px;font-weight:600;font-size:14px;white-space:nowrap;color:var(--soluk)}
nav a.secili{background:var(--yazi);color:var(--zemin)}
@media(min-width:760px){nav{flex-wrap:wrap;row-gap:4px}}
@media(max-width:640px){.sar{padding:0 10px}.logo{font-size:26px}}
.oyun{max-width:620px;margin:0 auto;padding:16px 14px 8px}
.yol{font-size:13px;color:var(--soluk);margin:0 0 6px}.yol a:hover{color:var(--vurgu)}
h1{font-size:28px;line-height:1.15;margin:0 0 4px;letter-spacing:-.5px}
.alt{color:var(--soluk);margin:0 0 12px;font-size:15px}
.seviye{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:0 0 10px}
.seviye button{padding:10px 6px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:12px;font-weight:700;font-size:15px;cursor:pointer;line-height:1.2}
.seviye button small{display:block;font-weight:500;font-size:11.5px;color:var(--soluk);margin-top:2px}
.seviye button.secili{background:var(--vurgu);border-color:var(--vurgu);color:#fff}.seviye button.secili small{color:#ffe1e3}
.kategoriler{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.kategoriler button{flex:none;padding:6px 12px;border:1px solid var(--cizgi);background:var(--kart);color:var(--soluk);border-radius:999px;font-size:13px;font-weight:600;cursor:pointer}
.kategoriler button.secili{background:var(--yazi);border-color:var(--yazi);color:var(--zemin)}
.skor{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}
.skor div{background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;padding:6px 4px;text-align:center}
.skor b{display:block;font-size:19px;font-variant-numeric:tabular-nums;line-height:1.2}.skor span{font-size:11.5px;color:var(--soluk)}
.kart{background:var(--kart);border:1px solid var(--cizgi);border-radius:16px;padding:14px}
.kust{display:flex;justify-content:space-between;align-items:center;font-size:13px;color:var(--soluk);gap:8px;margin-bottom:8px}
.etiket{background:var(--vurgu);color:#fff;font-weight:700;font-size:12px;padding:3px 10px;border-radius:999px;text-transform:uppercase;letter-spacing:.3px}
.btn{padding:11px 20px;border-radius:999px;border:1px solid var(--vurgu);background:var(--vurgu);color:#fff;font-weight:700;font-size:15px;cursor:pointer}
.btn.ikincil{background:transparent;color:var(--vurgu)}
.dugmeler{display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
.sonuc{display:none;text-align:center;padding:12px 4px 2px}.sonuc.goster{display:block}
.sonuc h2{margin:0 0 2px;font-size:22px}.sonuc p{margin:0 0 12px;color:var(--soluk)}
.sure{height:6px;background:var(--cizgi);border-radius:9px;overflow:hidden;margin:0 0 12px}
.sure i{display:block;height:100%;background:var(--vurgu);width:100%;transition:width .25s linear}
.secenek{display:grid;gap:8px}
.secenek button{text-align:left;padding:13px 14px;border:1px solid var(--cizgi);background:var(--zemin);color:var(--yazi);border-radius:12px;font-size:16px;font-weight:600;cursor:pointer;line-height:1.3}
.secenek button:hover:not(:disabled){border-color:var(--vurgu)}
.secenek button.dogru{background:var(--yesil);border-color:var(--yesil);color:#fff}
.secenek button.yanlis{background:var(--vurgu);border-color:var(--vurgu);color:#fff}
.secenek button:disabled{cursor:default}
.soru{font-size:20px;font-weight:700;line-height:1.35;margin:4px 0 14px}
.aciklama{display:none;margin:12px 0 0;padding:10px 12px;border-radius:10px;background:var(--zemin);font-size:14.5px;color:var(--yazi)}
.aciklama.goster{display:block}
.aciklama a{color:var(--vurgu);font-weight:600}
.perde{position:fixed;inset:0;background:rgba(0,0,0,.55);display:none;align-items:flex-end;justify-content:center;z-index:20}
.perde.acik{display:flex}
.panel{background:var(--kart);color:var(--yazi);width:100%;max-width:520px;border-radius:18px 18px 0 0;padding:16px 16px 22px;max-height:92vh;overflow:auto}
.panel h3{margin:0 0 10px;font-size:18px;display:flex;justify-content:space-between;align-items:center}
.panel h3 button{border:0;background:none;color:var(--soluk);font-size:26px;line-height:1;cursor:pointer}
.onizleme{display:block;width:44%;max-width:200px;margin:0 auto 12px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,.25)}
.platform{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.platform button,.platform a{display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 4px;border:1px solid var(--cizgi);border-radius:12px;background:var(--zemin);color:var(--yazi);font-size:12.5px;font-weight:600;cursor:pointer;text-align:center}
.platform .ana{grid-column:1/-1;flex-direction:row;justify-content:center;background:linear-gradient(45deg,#f58529,#dd2a7b,#8134af);border:0;color:#fff;font-size:15px;padding:13px}
.platform i{font-style:normal;font-size:20px;line-height:1}
.not{font-size:12px;color:var(--soluk);margin:10px 0 0;text-align:center}
.bildirim{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);background:var(--yazi);color:var(--zemin);padding:9px 16px;border-radius:999px;font-size:14px;opacity:0;transition:.25s;pointer-events:none;z-index:30}
.bildirim.goster{opacity:1;transform:translateX(-50%)}
.seo{max-width:760px;margin:0 auto;padding:18px 16px 40px;line-height:1.65}
.seo h2{font-size:21px;margin:26px 0 8px;line-height:1.25}.seo h3{font-size:17px;margin:18px 0 4px}
.seo ul,.seo ol{padding-left:20px}
.seo table{width:100%;border-collapse:collapse;background:var(--kart);border:1px solid var(--cizgi);font-size:14.5px}
.seo th,.seo td{padding:8px 10px;border-bottom:1px solid var(--cizgi);text-align:left}
.diger{display:flex;flex-wrap:wrap;gap:8px}.diger a{padding:7px 14px;border:1px solid var(--cizgi);border-radius:999px;background:var(--kart);font-weight:600;font-size:14px}.diger a:hover{border-color:var(--vurgu);color:var(--vurgu)}
footer{border-top:1px solid var(--cizgi);padding:18px 0 28px;color:var(--soluk);font-size:13px;text-align:center}
footer a{color:var(--vurgu);font-weight:600}
@media(max-width:420px){h1{font-size:24px}.soru{font-size:18px}}
"""

PAYLAS_HTML = """
<div class="perde" id="perde" role="dialog" aria-modal="true" aria-labelledby="pb">
  <div class="panel">
    <h3><span id="pb">Sonucunu paylaş</span><button id="kapat" aria-label="Kapat">×</button></h3>
    <img class="onizleme" id="onizleme" alt="Paylaşım görseli önizlemesi">
    <div class="platform">
      <button class="ana" id="hikaye"><i>◎</i> Instagram / hikayede paylaş</button>
      <a id="wa" target="_blank" rel="noopener"><i>💬</i>WhatsApp</a>
      <a id="tw" target="_blank" rel="noopener"><i>𝕏</i>X</a>
      <a id="fb" target="_blank" rel="noopener"><i>f</i>Facebook</a>
      <a id="tg" target="_blank" rel="noopener"><i>✈</i>Telegram</a>
      <button id="indir"><i>⬇</i>Görseli indir</button>
      <button id="kopyala"><i>⧉</i>Metni kopyala</button>
    </div>
    <p class="not">Telefonda "hikayede paylaş" ile Instagram, WhatsApp, Facebook ve TikTok hikayelerine görsel olarak gönderebilirsin. Bilgisayarda görseli indirip paylaşabilirsin.</p>
  </div>
</div>
<div class="bildirim" id="bildirim"></div>
"""

# ortak JS: depo, bildir, paylaşım (P.ac({baslik, alt, kutular:[[deger,etiket],...], metin, cizim}))
ORTAK_JS = r"""
const $ = id => document.getElementById(id);
const tr = s => s.toLocaleUpperCase("tr-TR");
const karistir = a => { a=a.slice(); for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; };
function depo(k,v){ try{ if(v===undefined) return JSON.parse(localStorage.getItem("7y4-"+OYUN+"-"+k)); localStorage.setItem("7y4-"+OYUN+"-"+k, JSON.stringify(v)); }catch(e){ return null; } }
function bildir(m){ const b=$("bildirim"); b.textContent=m; b.classList.add("goster"); setTimeout(()=>b.classList.remove("goster"),2000); }
const P = (()=>{
  let blob=null, metin="";
  function gorsel(o){
    const c=document.createElement("canvas"); c.width=1080; c.height=1920; const g=c.getContext("2d");
    const gr=g.createLinearGradient(0,0,0,1920); gr.addColorStop(0,"#e01b28"); gr.addColorStop(1,"#8f0a13");
    g.fillStyle=gr; g.fillRect(0,0,1080,1920);
    g.fillStyle="rgba(255,255,255,.06)"; g.font="900 150px system-ui,Arial";
    "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ".split("").forEach((h,i)=>g.fillText(h,(i%6)*190+10,260+Math.floor(i/6)*330));
    g.textAlign="center";
    g.fillStyle="#fff"; g.beginPath(); g.roundRect(390,150,300,120,24); g.fill();
    g.fillStyle="#d4121e"; g.font="900 96px system-ui,Arial"; g.fillText("7",462,245);
    g.fillStyle="#16181d"; g.font="900 64px system-ui,Arial"; g.fillText("yirmi4",585,236);
    g.fillStyle="#fff"; g.font="900 104px system-ui,Arial";
    o.baslik.forEach((s,i)=>g.fillText(s,540,460+i*120));
    const y0=460+o.baslik.length*120-40;
    g.font="700 46px system-ui,Arial"; g.fillStyle="rgba(255,255,255,.85)"; g.fillText(o.alt||"",540,y0+40);
    if(o.cizim) o.cizim(g, y0+100);
    const kutu=(x,y,deger,etiket)=>{ g.fillStyle="rgba(255,255,255,.14)"; g.beginPath(); g.roundRect(x,y,300,220,28); g.fill(); g.fillStyle="#fff"; g.font="900 96px system-ui,Arial"; g.fillText(String(deger),x+150,y+125); g.font="600 34px system-ui,Arial"; g.fillStyle="rgba(255,255,255,.85)"; g.fillText(etiket,x+150,y+180); };
    o.kutular.slice(0,3).forEach((k,i)=>kutu(60+i*330,1270,k[0],k[1]));
    g.fillStyle="#fff"; g.font="800 56px system-ui,Arial"; g.fillText(o.davet||"Sen de dene!",540,1640);
    g.fillStyle="#fff"; g.beginPath(); g.roundRect(170,1690,740,100,50); g.fill();
    g.fillStyle="#d4121e"; g.font="800 44px system-ui,Arial"; g.fillText("7yirmi4.com/oyunlar",540,1756);
    return c;
  }
  function ac(o){
    metin=o.metin; const c=gorsel(o); $("onizleme").src=c.toDataURL("image/png"); c.toBlob(b=>blob=b,"image/png");
    const t=encodeURIComponent(metin), u=encodeURIComponent(SITE);
    $("wa").href="https://wa.me/?text="+t; $("tw").href="https://twitter.com/intent/tweet?text="+t;
    $("fb").href="https://www.facebook.com/sharer/sharer.php?u="+u; $("tg").href="https://t.me/share/url?url="+u+"&text="+t;
    $("perde").classList.add("acik");
  }
  function indir(){ try{ const a=document.createElement("a"); a.href=$("onizleme").src; a.download="7yirmi4-"+OYUN+".png"; document.body.appendChild(a); a.click(); a.remove(); bildir("Görsel indirildi"); }catch(e){ bildir("İndirilemedi"); } }
  $("kapat").onclick=()=>$("perde").classList.remove("acik");
  $("perde").onclick=e=>{ if(e.target.id==="perde") $("perde").classList.remove("acik"); };
  $("indir").onclick=indir;
  $("kopyala").onclick=async()=>{ try{ await navigator.clipboard.writeText(metin); bildir("Metin kopyalandı"); }catch(e){ bildir("Kopyalanamadı"); } };
  $("hikaye").onclick=async()=>{
    try{ if(blob){ const f=new File([blob],"7yirmi4-"+OYUN+".png",{type:"image/png"});
      if(navigator.canShare && navigator.canShare({files:[f]})){ await navigator.share({files:[f], text:metin}); return; } } }
    catch(e){ if(e && e.name==="AbortError") return; }
    indir(); bildir("Görseli indirip hikayene ekleyebilirsin");
  };
  return {ac, acik:()=>$("perde").classList.contains("acik")};
})();
"""

def header():
    a = "".join(f'<a href="{u}"{" class=\"secili\"" if t=="Oyunlar" else ""}>{t}</a>' for u, t in NAV)
    return f'<header><div class="sar"><div class="ust"><a class="logo" href="/" aria-label="7yirmi4 ana sayfa"><b>7</b>yirmi4</a></div><nav aria-label="Bölümler">{a}</nav></div></header>'

def strip(t): return re.sub(r"<[^>]+>", "", t)

def sayfa(slug, ad, title, desc, keywords, h1, alt, govde, seo, sss, js, oyun_turu="Bilgi yarışması"):
    url = f"https://7yirmi4.com/oyunlar/{slug}/"
    if "eklamsız" not in desc: desc = desc.rstrip() + " Reklamsız."
    keywords = keywords + ", reklamsız oyun, reklamsız " + ad.lower()
    sss = list(sss) + [("Oyunda reklam var mı?", "Hayır. 7yirmi4 oyunları reklamsızdır; oyun sırasında reklam, açılır pencere ya da video reklam çıkmaz. Ücretsiz ve üyeliksiz oynarsın.")]
    seo = '  <p class="reklamsiz"><strong>Ücretsiz · Reklamsız · Üyeliksiz:</strong> ' + html.escape(ad) + ' oyununda reklam, açılır pencere ya da video reklam yok; indirme ve kayıt gerektirmeden doğrudan tarayıcında oynarsın.</p>\n' + seo
    diger = "".join(f'<a href="/oyunlar/{s}/">{n}</a>' for s, n, _ in OYUNLAR if s != slug)
    sss_html = "".join(f"<h3>{html.escape(q)}</h3><p>{a}</p>" for q, a in sss)
    ld = [
        {"@context": "https://schema.org", "@type": ["VideoGame", "WebApplication"], "name": "7yirmi4 " + ad, "url": url,
         "description": desc, "inLanguage": "tr", "genre": [oyun_turu], "gamePlatform": "Web tarayıcı",
         "applicationCategory": "GameApplication", "operatingSystem": "Tümü", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"},
         "publisher": {"@type": "Organization", "name": "7yirmi4", "url": "https://7yirmi4.com/"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "7yirmi4", "item": "https://7yirmi4.com/"},
            {"@type": "ListItem", "position": 2, "name": "Oyunlar", "item": "https://7yirmi4.com/oyunlar/"},
            {"@type": "ListItem", "position": 3, "name": ad, "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in sss]}]
    ldj = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="keywords" content="{html.escape(keywords)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="7yirmi4"><meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://7yirmi4.com/favicon-192.png">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#d4121e">
<style>{CSS_TABAN}</style>
</head>
<body>
{header()}
<main class="oyun">
  <p class="yol"><a href="/">7yirmi4</a> › <a href="/oyunlar/">Oyunlar</a> › {html.escape(ad)}</p>
  <h1>{html.escape(h1)}</h1>
  <p class="alt">{alt}</p>
{govde}
</main>
{PAYLAS_HTML}
<article class="seo">
{seo}
  <h2>Sık sorulan sorular</h2>
{sss_html}
  <h2>Diğer oyunlar</h2>
  <div class="diger">{diger}</div>
</article>
<footer><div class="sar">© 7yirmi4 · <a href="/">Ana sayfa</a> · <a href="/oyunlar/">Tüm oyunlar</a></div></footer>
<script type="application/ld+json">{ldj}</script>
<script>
{{
const OYUN = "{slug}"; const SITE = "{url}";
{ORTAK_JS}
{js}
}}
</script>
</body>
</html>
"""
