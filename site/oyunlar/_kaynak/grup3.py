import json
from ek import *
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
RAW = "https://raw.githubusercontent.com/idrisbarmanbay/7yirmi4-ozet/main/oyunlar/"

# ======================= BU KİM? =======================
BK = [l.strip().split("|") for l in open("bukim.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
BKJ = [{"a": x[0], "k": x[1], "i": x[2:6]} for x in BK]
govde = '''  <div class="kategoriler" id="kategoriler"></div>
''' + QUIZ_SKOR + '''  <style>
  .ipuclari-k{list-style:none;padding:0;margin:0 0 10px;display:flex;flex-direction:column;gap:6px}
  .ipuclari-k li{padding:10px 12px;border-radius:10px;background:var(--zemin);border:1px solid var(--cizgi);font-size:15.5px}
  .ipuclari-k li b{color:var(--vurgu);margin-right:6px}
  .ipuclari-k li.kapali{color:var(--soluk);font-style:italic;text-align:center;cursor:pointer;border-style:dashed}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span><span id="durum"></span></div>
    <div class="soru" style="font-size:16px;color:var(--soluk);margin-bottom:6px">Bu kim? Ne kadar az ipucuyla bilirsen o kadar çok puan.</div>
    <ul class="ipuclari-k" id="ipuclari"></ul>
    <div class="secenek" id="secenek"></div>
    <div class="aciklama" id="aciklama"></div>
''' + sonuc("Sonraki →") + '''  </section>'''
js = "const BK=" + J(BKJ) + ";\n" + SEV_JS + QUIZ_JS.replace("$(\"soru\")", "$(\"durum\")") + r"""
let kat=depo("kat")||"Hepsi", acik=1;
const KATS=[...new Set(BK.map(x=>x.k))];
function katKur(){ $("kategoriler").innerHTML=["Hepsi",...KATS].map(k=>`<button class="${k===kat?"secili":""}" data-k="${k}">${k}</button>`).join("");
  $("kategoriler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ kat=b.dataset.k; depo("kat",kat); katKur(); quizYeni(); }); }
function quizSec(){ acik=1; const h=BK.filter(x=>kat==="Hepsi"||x.k===kat); const x=siradan(h,"bk"+kat,x=>x.a);
  const ay=BK.filter(y=>y.a!==x.a&&y.k===x.k); const y=karistir(ay.length>=3?ay:BK.filter(y=>y.a!==x.a)).slice(0,3).map(y=>y.a); return {d:x.a, y, x}; }
function ipucuCiz(){ const x=aktif.x; $("ipuclari").innerHTML=x.i.map((t,i)=>i<acik?`<li><b>${i+1}.</b>${t}</li>`:"").join("")+(acik<4&&!bitti?`<li class="kapali" id="dahaAc">Bir ipucu daha aç (puan ${40-acik*10}'a düşer)</li>`:"");
  const d=$("dahaAc"); if(d) d.onclick=()=>{ acik++; ipucuCiz(); }; $("durum").textContent="Değer: "+(50-acik*10)+" puan"; }
function quizCiz(a){ $("etiket").textContent=a.x.k; ipucuCiz(); }
const eskiCevap=quizCevap; quizCevap=function(b){ if(bitti) return; const ok=b&&b.dataset.d==="1"; if(ok){ PUAN_K=50-acik*10; } acik=4; eskiCevap(b); ipucuCiz(); };
var PUAN_K=40; const PUAN=new Proxy({}, {get:()=>PUAN_K});
$("sonraki").onclick=quizYeni;
$("paylasAc").onclick=()=>P.ac({baslik:["BU KİM?"], alt:kat, kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Kaç ipucunda bilirsin?",
  metin:`7yirmi4 Bu Kim? 🕵️ ${oturum.oynanan} kişide ${oturum.dogru} doğru · ${oturum.puan} puan\nSen de dene 👉 ${SITE}`});
katKur(); quizYeni();
"""
seo = f'''  <h2>Bu kim? Ünlü tahmin oyunu</h2>
  <p>İpuçlarından yola çıkarak ünlü kişiyi bulduğun bir bilgi oyunu. Tarih, bilim, edebiyat, sanat, müzik, sinema ve spordan {len(BKJ)} ünlü isim var. İlk ipucu en zor olanıdır; ipucu açtıkça tahmin kolaylaşır ama puan düşer.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>İlk ipucunu oku. Bildiysen hemen dört şıktan birini seç: 40 puan.</li><li>Emin değilsen "Bir ipucu daha aç" ile yeni ipucu gör: 30, 20 ve 10 puan.</li><li>Doğru cevap serini uzatır; yanlış cevap seriyi sıfırlar.</li></ol>
  <h2>Kategoriler</h2>
  <p>Tarih (Atatürk, Fatih Sultan Mehmet, Napolyon…), Bilim (Einstein, Aziz Sancar, Marie Curie…), Edebiyat (Yunus Emre, Orhan Pamuk, Shakespeare…), Sanat, Müzik, Sinema, Spor ve Teknoloji.</p>'''
sss = [("Kaç ünlü var?", f"{len(BKJ)} ünlü isim ve her biri için dört ipucu bulunur."), ("Puan nasıl hesaplanır?", "İlk ipucunda bilirsen 40, ikincide 30, üçüncüde 20, dördüncüde 10 puan alırsın."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("bu-kim", sayfa("bu-kim", "Bu Kim?", "Bu Kim? – İpuçlarından Ünlüyü Tahmin Et | 7yirmi4",
    f"Bu kim oyunu: ipuçlarından ünlü kişiyi tahmin et. {len(BKJ)} ünlü, tarih, bilim, edebiyat, sanat, spor kategorileri. Az ipucu, çok puan. Ücretsiz genel kültür oyunu.",
    "bu kim, ünlü tahmin oyunu, kim bu oyunu, ipucu ile tahmin, genel kültür soruları, ünlüler quiz",
    "Bu Kim?", "İpuçlarını oku, ünlü kişiyi tahmin et.", govde, seo, sss, js, "Bilgi yarışması"))

# ======================= BAYRAK VE BAŞKENT =======================
UL = [l.strip().split("|") for l in open("ulkeler.txt", encoding="utf-8") if l.strip()]
ULJ = [{"u": u, "b": b, "c": c, "z": int(z)} for u, b, c, z in UL]
govde = seviye("Tanınmış ülkeler", "+ Avrupa, Asya, Afrika", "Tüm ülkeler") + '''  <div class="kategoriler" id="kategoriler"><button data-k="bayrak">Bayraktan ülke</button><button data-k="baskent">Ülkeden başkent</button><button data-k="ters">Başkentten ülke</button></div>
''' + QUIZ_SKOR + quiz_govde(soru_ek='\n    <div style="text-align:center;margin:0 0 10px"><img id="bayrak" alt="Bayrak" style="max-width:240px;width:70%;border-radius:8px;box-shadow:0 2px 10px rgba(0,0,0,.18);display:none"></div>')
js = "const UL=" + J(ULJ) + ";\n" + SEV_JS + QUIZ_JS + r"""
const SURE={kolay:15,orta:12,zor:10}, PUAN={kolay:10,orta:15,zor:25}, Z={kolay:1,orta:2,zor:3};
let mod=depo("mod")||"bayrak";
function katKur(){ document.querySelectorAll("#kategoriler button").forEach(b=>{ b.classList.toggle("secili",b.dataset.k===mod); b.onclick=()=>{ mod=b.dataset.k; depo("mod",mod); katKur(); quizYeni(); }; }); }
function quizSec(){ const h=UL.filter(x=>x.z<=Z[ayar.seviye]&&(mod!=="bayrak"||x.c!=="-")&&(mod!=="ters"||x.u!==x.b)); const x=siradan(h,mod+ayar.seviye,x=>x.u);
  const ad=karistir(UL.filter(y=>y.u!==x.u&&(mod!=="bayrak"||y.c!=="-")));
  if(mod==="baskent") return {x, d:x.b, y:ad.filter(y=>y.b!==x.b).slice(0,3).map(y=>y.b)};
  return {x, d:x.u, y:ad.slice(0,3).map(y=>y.u)}; }
function quizCiz(a){ const im=$("bayrak");
  if(mod==="bayrak"){ $("etiket").textContent="Bayrak"; $("soru").textContent="Bu bayrak hangi ülkenin?"; im.style.display=""; im.src="https://flagcdn.com/w320/"+a.x.c+".png"; }
  else { im.style.display="none"; im.removeAttribute("src");
    if(mod==="baskent"){ $("etiket").textContent="Başkent"; $("soru").innerHTML=`<span style="font-size:30px">${a.x.u}</span><br><span style="font-size:15px;color:var(--soluk)">ülkesinin başkenti neresi?</span>`; }
    else { $("etiket").textContent="Ülke"; $("soru").innerHTML=`<span style="font-size:30px">${a.x.b}</span><br><span style="font-size:15px;color:var(--soluk)">hangi ülkenin başkenti?</span>`; } } }
$("sonraki").onclick=quizYeni;
$("paylasAc").onclick=()=>P.ac({baslik:["BAYRAK VE","BAŞKENT"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Dünyayı ne kadar tanıyorsun?",
  metin:`7yirmi4 Bayrak ve Başkent 🌍 ${oturum.oynanan} soruda ${oturum.dogru} doğru · En iyi seri ${kalici.enIyi}\nSen de dene 👉 ${SITE}`});
katKur(); seviyeKur(quizYeni); quizYeni();
"""
seo = f'''  <h2>Bayrak ve başkent bilgi oyunu</h2>
  <p>Dünya ülkelerinin bayraklarını ve başkentlerini ne kadar iyi tanıyorsun? {len(ULJ)} ülkeyle üç farklı mod var: bayraktan ülkeyi bul, ülkenin başkentini bul ya da başkentten ülkeyi bul. Coğrafya derslerine hazırlık ve genel kültür için ideal.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Modu ve seviyeni seç. Kolay seviyede en tanınmış ülkeler, zorda tüm ülkeler sorulur.</li><li>Süre bitmeden dört şıktan doğru olanı seç.</li><li>Doğru cevaplar puan ve seri kazandırır.</li></ol>
  <h2>Sık karıştırılan başkentler</h2>
  <ul><li>Avustralya'nın başkenti Sidney değil <strong>Kanberra</strong>'dır.</li><li>Kanada'nın başkenti Toronto değil <strong>Ottawa</strong>'dır.</li><li>Brezilya'nın başkenti Rio de Janeiro değil <strong>Brasília</strong>'dır.</li><li>Kazakistan'ın başkenti Almatı değil <strong>Astana</strong>'dır.</li><li>Bolivya'nın anayasal başkenti <strong>Sucre</strong>, hükümet merkezi La Paz'dır.</li></ul>'''
sss = [("Kaç ülke var?", f"{len(ULJ)} ülke bulunur; zor seviyede hepsi sorulur."), ("Bayraklar nereden geliyor?", "Bayrak görselleri açık kaynaklı flagcdn.com servisinden yüklenir."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("bayrak-baskent", sayfa("bayrak-baskent", "Bayrak ve Başkent", "Bayrak ve Başkent Bilmece – Ülke Bayrakları Quiz | 7yirmi4",
    f"Bayrak ve başkent oyunu: bayraktan ülkeyi, ülkeden başkenti bul. {len(ULJ)} ülke, 3 mod, kolay-orta-zor seviye. Ücretsiz coğrafya ve genel kültür quizi.",
    "bayrak bilmece, ülke bayrakları, başkentler, ülkelerin başkentleri, bayrak quiz, başkent quiz, coğrafya oyunu",
    "Bayrak ve Başkent", "Bayraktan ülkeyi, ülkeden başkenti bul.", govde, seo, sss, js, "Bilgi yarışması"))

# ======================= PLAKA KODU =======================
IL = [l.strip().split("|") for l in open("iller.txt", encoding="utf-8") if l.strip()]
ILJ = [{"p": int(p), "i": i, "b": b} for p, i, b in IL]
govde = seviye("12 sn", "8 sn", "5 sn") + '''  <div class="kategoriler" id="kategoriler"><button data-k="plaka">Plakadan il</button><button data-k="il">İlden plaka</button><button data-k="bolge">İlin bölgesi</button></div>
''' + QUIZ_SKOR + quiz_govde()
js = "const IL=" + J(ILJ) + ";\n" + SEV_JS + QUIZ_JS + r"""
const SURE={kolay:12,orta:8,zor:5}, PUAN={kolay:10,orta:15,zor:25};
const BOLGE=["Marmara","Ege","Akdeniz","İç Anadolu","Karadeniz","Doğu Anadolu","Güneydoğu Anadolu"];
let mod=depo("mod")||"plaka";
function katKur(){ document.querySelectorAll("#kategoriler button").forEach(b=>{ b.classList.toggle("secili",b.dataset.k===mod); b.onclick=()=>{ mod=b.dataset.k; depo("mod",mod); katKur(); quizYeni(); }; }); }
const pk=n=>String(n).padStart(2,"0");
function quizSec(){ const x=siradan(IL,mod,x=>x.p); const ad=karistir(IL.filter(y=>y.p!==x.p));
  if(mod==="plaka"){ const yakin=ad.sort((a,b)=>Math.abs(a.p-x.p)-Math.abs(b.p-x.p)).slice(0,10); return {x, d:x.i, y:karistir(yakin).slice(0,3).map(y=>y.i)}; }
  if(mod==="il"){ const s=new Set(); while(s.size<3){ const v=Math.max(1,Math.min(81,x.p+(Math.floor(Math.random()*15)-7))); if(v!==x.p) s.add(v); } return {x, d:pk(x.p), y:[...s].map(pk)}; }
  return {x, d:x.b, y:karistir(BOLGE.filter(b=>b!==x.b)).slice(0,3)}; }
function quizCiz(a){ if(mod==="plaka"){ $("etiket").textContent="Plaka"; $("soru").innerHTML=`<span style="display:inline-block;border:3px solid var(--yazi);border-radius:8px;padding:4px 18px;font-size:40px;letter-spacing:3px;background:#fff;color:#16181d"><span style="background:#1f4fb5;color:#fff;font-size:14px;padding:2px 4px;border-radius:3px;vertical-align:middle;margin-right:8px">TR</span>${pk(a.x.p)}</span><br><span style="font-size:15px;color:var(--soluk)">Bu plaka hangi ilin?</span>`; }
  else if(mod==="il"){ $("etiket").textContent="İl"; $("soru").innerHTML=`<span style="font-size:32px">${a.x.i}</span><br><span style="font-size:15px;color:var(--soluk)">ilinin plaka kodu kaç?</span>`; }
  else { $("etiket").textContent="Bölge"; $("soru").innerHTML=`<span style="font-size:32px">${a.x.i}</span><br><span style="font-size:15px;color:var(--soluk)">hangi coğrafi bölgede?</span>`; } }
$("sonraki").onclick=quizYeni;
$("paylasAc").onclick=()=>P.ac({baslik:["PLAKA KODU","HANGİ İL?"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"81 ili ne kadar tanıyorsun?",
  metin:`7yirmi4 Plaka Kodu Oyunu 🚗 ${oturum.oynanan} soruda ${oturum.dogru} doğru · En iyi seri ${kalici.enIyi}\nSen de dene 👉 ${SITE}`});
katKur(); seviyeKur(quizYeni); quizYeni();
"""
tablo = "".join(f"<tr><td>{x['p']:02d}</td><td>{x['i']}</td><td>{x['b']}</td></tr>" for x in ILJ)
seo = f'''  <h2>Plaka kodu oyunu: hangi il?</h2>
  <p>Türkiye'nin 81 ilinin plaka kodlarını ne kadar biliyorsun? Bu oyunda plakadan ili, ilden plaka kodunu ya da ilin coğrafi bölgesini bulursun. Ehliyet sınavına hazırlananlar, öğrenciler ve yolculukta plaka tahmin edenler için eğlenceli bir test.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Modu seç: Plakadan il, İlden plaka ya da İlin bölgesi.</li><li>Seviyeye göre 12, 8 ya da 5 saniyede doğru şıkkı seç.</li><li>Seriyi uzat, rekorunu paylaş.</li></ol>
  <h2>Türkiye il plaka kodları listesi</h2>
  <p>Plaka kodları 1'den 67'ye kadar illerin 1960'lardaki alfabetik sırasına göre verilmiştir; sonradan il olan Aksaray (68) ile Düzce (81) arasındaki iller ise il oldukları sıraya göre numaralandırılmıştır.</p>
  <table><thead><tr><th>Plaka</th><th>İl</th><th>Bölge</th></tr></thead><tbody>{tablo}</tbody></table>'''
sss = [("Plaka kodları neye göre verilmiştir?", "01-67 arası kodlar illerin alfabetik sırasına göre verilmiştir; 68-81 arasındaki kodlar sonradan il olan şehirlere il oldukları sırayla verilmiştir."),
       ("İstanbul'un plaka kodu kaç?", "İstanbul'un plaka kodu 34'tür."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("plaka-il-bulmaca", sayfa("plaka-il-bulmaca", "Plaka Kodu: Hangi İl?", "Plaka Kodu Oyunu – Hangi İlin Plakası? 81 İl Plaka Listesi | 7yirmi4",
    "Plaka kodu oyunu: plakadan ili, ilden plaka kodunu ve bölgesini bul. 81 il plaka listesi, süreli test, 3 seviye. Ücretsiz Türkiye coğrafya oyunu.",
    "il plaka kodları, plaka kodu oyunu, hangi ilin plakası, 81 il plaka listesi, plaka kodları, türkiye illeri, coğrafi bölgeler",
    "Plaka Kodu: Hangi İl?", "Plakadan ili, ilden plakayı bul.", govde, seo, sss, js, "Bilgi yarışması"))

# ======================= HANGİSİ DAHA BÜYÜK? =======================
HB = [l.strip().split("|") for l in open("buyukluk.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
HBJ = [{"k": k, "a": a, "v": int(v), "u": u} for k, a, v, u in HB]
govde = '''  <div class="kategoriler" id="kategoriler"></div>
''' + skor("Seri", "En iyi seri", "Doğru", "Oynanan") + '''  <style>
  .ikili{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .ikili>div{border-radius:14px;padding:18px 10px;text-align:center;min-height:180px;display:flex;flex-direction:column;justify-content:center;gap:6px}
  .sol{background:linear-gradient(135deg,#2a2f3a,#16181d);color:#fff}.sag{background:linear-gradient(135deg,#e01b28,#8f0a13);color:#fff}
  .ikili h3{margin:0;font-size:clamp(17px,4.8vw,24px)} .ikili .deger{font-size:clamp(20px,6vw,30px);font-weight:900}
  .ikili small{opacity:.85}
  .ikili button{margin:4px auto 0;padding:10px 16px;border-radius:999px;border:2px solid #fff;background:transparent;color:#fff;font-weight:800;font-size:15px;cursor:pointer;width:85%}
  .ikili button:hover{background:rgba(255,255,255,.15)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span><span>Sağdaki daha mı büyük, daha mı küçük?</span></div>
    <div class="ikili"><div class="sol" id="sol"></div><div class="sag" id="sag"></div></div>
''' + sonuc("Tekrar oyna →") + '''  </section>'''
js = "const HB=" + J(HBJ) + ";\n" + SEV_JS + r"""
let kat=depo("kat")||"Karışık", A=null, B=null, seri=0, bitti=false, kilit=false;
let ist=depo("ist")||{enIyi:0,dogru:0,oynanan:0};
const KATS=[...new Set(HB.map(x=>x.k))];
const fmt=n=>n.toLocaleString("tr-TR");
function katKur(){ $("kategoriler").innerHTML=["Karışık",...KATS].map(k=>`<button class="${k===kat?"secili":""}" data-k="${k}">${k}</button>`).join("");
  $("kategoriler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ kat=b.dataset.k; depo("kat",kat); katKur(); yeni(); }); }
function sec(haric){ const k=haric?haric.k:(kat==="Karışık"?KATS[Math.floor(Math.random()*KATS.length)]:kat); const h=HB.filter(x=>x.k===k&&(!haric||(x.a!==haric.a&&x.v!==haric.v))); return h[Math.floor(Math.random()*h.length)]; }
function skorYaz(){ $("s1").textContent=seri; $("s2").textContent=ist.enIyi; $("s3").textContent=ist.dogru; $("s4").textContent=ist.oynanan; }
function ciz(goster){ $("etiket").textContent=A.k;
  $("sol").innerHTML=`<h3>${A.a}</h3><div class="deger">${fmt(A.v)} ${A.u}</div><small>${A.k}</small>`;
  $("sag").innerHTML=`<h3>${B.a}</h3>`+(goster?`<div class="deger">${fmt(B.v)} ${B.u}</div>`:`<button id="dahaB">▲ Daha büyük</button><button id="dahaK">▼ Daha küçük</button>`);
  if(!goster){ $("dahaB").onclick=()=>cevap(true); $("dahaK").onclick=()=>cevap(false); } skorYaz(); }
function yeni(){ seri=0; bitti=false; kilit=false; sonucGizle(); A=sec(); B=sec(A); ciz(false); }
function cevap(buyuk){ if(bitti||kilit) return; kilit=true; ist.oynanan++; const ok=(B.v>A.v)===buyuk; ciz(true);
  if(ok){ seri++; ist.dogru++; if(seri>ist.enIyi) ist.enIyi=seri; depo("ist",ist); skorYaz();
    setTimeout(()=>{ A=B; B=(kat==="Karışık"&&Math.random()<.35)?null:sec(A); if(!B){ A=sec(); B=sec(A); } kilit=false; ciz(false); },1100); }
  else { bitti=true; depo("ist",ist); skorYaz(); sonucGoster("Seri bitti!", `${B.a}: ${fmt(B.v)} ${B.u} · Serin: ${seri}`); } }
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="ArrowUp") cevap(true); if(e.key==="ArrowDown") cevap(false); if(e.key==="Enter"&&bitti) yeni(); });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["HANGİSİ","DAHA BÜYÜK?"], alt:kat, kutular:[[seri,"Seri"],[ist.enIyi,"En iyi seri"],[ist.dogru,"Toplam doğru"]], davet:"Benim serimi geçebilir misin?",
  metin:`7yirmi4 Hangisi Daha Büyük? 📏 ${seri} doğru seri yaptım!\nSen de dene 👉 ${SITE}`});
katKur(); yeni();
"""
seo = f'''  <h2>Hangisi daha büyük? Daha fazla mı az mı oyunu</h2>
  <p>Solda değeri verilen bir ülke, dağ, bina ya da nehir; sağda ise değeri gizli bir başkası var. Sağdakinin daha büyük mü daha küçük mü olduğunu tahmin et. Bildikçe sağdaki sola geçer ve seri devam eder; ilk yanlışta seri biter. {len(HBJ)} farklı veriyle ülke yüzölçümleri, dağ ve bina yükseklikleri, nehir uzunlukları sorulur.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Kategori seç ya da karışık oyna.</li><li>Sağdaki için "Daha büyük" veya "Daha küçük" düğmesine bas (klavyede yukarı/aşağı ok).</li><li>En uzun seriyi yapmaya çalış.</li></ol>
  <h2>Veriler hakkında</h2>
  <p>Değerler ansiklopedik kaynaklarda yaygın kabul gören yaklaşık değerlerdir; yüzölçümleri km², yükseklikler metre, uzunluklar kilometre cinsindendir. Farklı kaynaklarda küçük farklar görülebilir.</p>'''
sss = [("Değerler kesin mi?", "Değerler yaygın kabul gören yaklaşık değerlerdir; ölçüm yöntemine göre kaynaklar arasında küçük farklar olabilir."), ("Hangi kategoriler var?", "Yüzölçümü, Yükseklik ve Uzunluk."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("hangisi-daha-buyuk", sayfa("hangisi-daha-buyuk", "Hangisi Daha Büyük?", "Hangisi Daha Büyük? – Daha Fazla mı Az mı Tahmin Oyunu | 7yirmi4",
    "Hangisi daha büyük oyunu: ülke yüzölçümü, dağ ve bina yüksekliği, nehir uzunluğu. Sağdaki daha mı büyük küçük mü? Seri yap, rekorunu paylaş. Ücretsiz.",
    "hangisi daha büyük, daha fazla mı az mı, higher lower oyunu, ülke yüzölçümleri, en yüksek dağlar, en uzun nehirler, genel kültür oyunu",
    "Hangisi Daha Büyük?", "Sağdaki daha mı büyük, daha mı küçük? Seriyi koparma.", govde, seo, sss, js, "Bilgi yarışması"))

# ======================= MANŞET TAMAMLA =======================
MS = json.load(open("/home/claude/7yirmi4-ozet/oyunlar/manset.json", encoding="utf-8"))
govde = '''  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span><span id="ilerleme"></span></div>
    <div class="sure"><i id="ilerCubuk" style="width:0"></i></div>
    <div id="oyunAlan">
      <div class="soru" id="soru" style="font-size:19px;line-height:1.45"></div>
      <div class="secenek" id="secenek"></div>
      <div class="aciklama" id="aciklama"></div>
      <div class="dugmeler" style="margin-top:12px"><button class="btn" id="ileri" style="display:none">Sonraki →</button></div>
    </div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="paylasAc">Sonucu paylaş</button><button class="btn ikincil" id="sonraki">Yeni 10 manşet</button></div></div>
  </section>'''
js = "const YEDEK=" + J(MS) + ";\n" + SEV_JS + r"""
let Q=YEDEK, sira=[], i=0, dogru=0, bitti=false;
let ist=depo("ist")||{toplam:0,dogru:0};
async function yukle(){ try{ const r=await fetch(""" + json.dumps(RAW + "manset.json") + r"""+"?t="+Math.floor(Date.now()/3e5)); if(r.ok){ const j=await r.json(); if(j&&j.sorular&&j.sorular.length) Q=j; } }catch(e){} basla(); }
function basla(){ sira=karistir(Q.sorular).slice(0,10); i=0; dogru=0; sonucGizle(); $("oyunAlan").style.display=""; goster(); }
function goster(){ bitti=false; const s=sira[i]; $("etiket").textContent=s.b||"Gündem"; $("ilerleme").textContent=`${i+1}/${sira.length} · ${dogru} doğru`; $("ilerCubuk").style.width=(100*i/sira.length)+"%";
  $("soru").innerHTML=s.s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace("___",'<span style="display:inline-block;min-width:70px;border-bottom:3px solid var(--vurgu)">&nbsp;</span>'); $("aciklama").classList.remove("goster"); $("ileri").style.display="none";
  const sec=karistir([{t:s.d,d:1},...s.y.map(t=>({t,d:0}))]); $("secenek").innerHTML=sec.map(o=>`<button data-d="${o.d}"></button>`).join("");
  $("secenek").querySelectorAll("button").forEach((b,k)=>{ b.textContent=sec[k].t; b.onclick=()=>cevap(b); }); }
function cevap(b){ if(bitti) return; bitti=true; const s=sira[i]; $("secenek").querySelectorAll("button").forEach(x=>{ x.disabled=true; if(x.dataset.d==="1") x.classList.add("dogru"); });
  if(b.dataset.d==="1") dogru++; else b.classList.add("yanlis");
  const a=$("aciklama"); a.textContent=s.s.replace("___",s.d)+" "; const l=document.createElement("a"); l.href=s.l; l.target="_blank"; l.rel="noopener nofollow"; l.textContent="Kaynak: "+s.k+" ("+s.t.split("-").reverse().join(".")+")"; a.appendChild(l); a.classList.add("goster");
  $("ileri").textContent=i+1<sira.length?"Sonraki →":"Sonucu gör →"; $("ileri").style.display=""; }
$("ileri").onclick=()=>{ if(i+1<sira.length){ i++; goster(); } else { $("oyunAlan").style.display="none"; $("ilerCubuk").style.width="100%"; ist.toplam+=sira.length; ist.dogru+=dogru; depo("ist",ist);
  sonucGoster(`${dogru}/${sira.length} doğru`, dogru>=9?"Gündemi çok iyi takip ediyorsun 🏆":dogru>=6?"İyi gidiyorsun 📰":"Günün Özeti'ne göz atmanın tam zamanı 🙂"); } };
$("sonraki").onclick=basla;
$("paylasAc").onclick=()=>P.ac({baslik:["MANŞET","TAMAMLA"], alt:Q.aralik||"", kutular:[[dogru+"/"+sira.length,"Doğru"],[ist.dogru,"Toplam doğru"],[ist.toplam,"Toplam soru"]], davet:"Gündemi ne kadar takip ettin?",
  metin:`7yirmi4 Manşet Tamamla 📰 10 manşetin ${dogru} tanesini tamamladım!\nSen de dene 👉 ${SITE}`});
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti&&$("ileri").style.display!=="none"){ e.preventDefault(); $("ileri").click(); return; } const k="abcd".indexOf(e.key.toLowerCase()); if(k>=0&&!bitti){ const b=$("secenek").querySelectorAll("button")[k]; if(b) cevap(b); } });
yukle();
"""
seo = '''  <h2>Manşet tamamla: gündem bilgi oyunu</h2>
  <p>7yirmi4'te yayımlanan Günün Özeti maddelerinden hazırlanan gerçek haber cümlelerinde eksik bırakılan kelimeyi bul. Sorular son iki haftanın gündeminden; ekonomi, siyaset, dünya ve spordan rakamlar, isimler ve yerler sorulur. Her cevaptan sonra haberin tamamı ve kaynağı gösterilir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Her turda 10 haber cümlesi gelir.</li><li>Boşluğa gelecek kelimeyi ya da rakamı dört şık arasından seç.</li><li>Haberin kaynağına bağlantıdan ulaşabilirsin.</li></ol>
  <h2>Sorular ne zaman yenilenir?</h2>
  <p>Soru havuzu Günün Özeti güncellendikçe yenilenir; her gün yeni manşetler eklenir.</p>'''
sss = [("Sorular nereden geliyor?", "7yirmi4 Günün Özeti'nde kaynağıyla yer alan haber maddelerinden."), ("Ne sıklıkla güncelleniyor?", "Günün Özeti yayımlandıkça soru havuzu yenilenir."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("manset-tamamla", sayfa("manset-tamamla", "Manşet Tamamla", "Manşet Tamamla – Gündem Haberleri Bilgi Oyunu | 7yirmi4",
    "Manşet tamamla: son iki haftanın gerçek haber cümlelerindeki eksik kelimeyi bul. Ekonomi, siyaset, dünya, spor. Kaynaklı, her gün yenilenen ücretsiz gündem oyunu.",
    "manşet tamamla, gündem quiz, haber bilgi oyunu, güncel olaylar testi, gündem soruları, haber oyunu",
    "Manşet Tamamla", "Gerçek haber cümlelerindeki eksik kelimeyi bul.", govde, seo, sss, js, "Bilgi yarışması"))

# ======================= FUTBOLCU TAHMİN =======================
FT = json.load(open("/home/claude/7yirmi4-ozet/oyunlar/futbolcular.json", encoding="utf-8"))
govde = '''  <div class="kategoriler" id="kategoriler"><button data-k="guncel">Güncel kadrolar</button><button data-k="efsane">Efsaneler</button></div>
''' + skor("Tahmin", "Bulunan", "Seri", "En az tahmin") + '''  <style>
  .ft-giris{position:relative;display:flex;gap:6px;margin-bottom:10px}
  .ft-giris input{flex:1;min-width:0;font-size:17px;padding:12px;border:2px solid var(--cizgi);border-radius:12px;background:var(--kart);color:var(--yazi)}
  .ft-giris input:focus{outline:none;border-color:var(--vurgu)}
  .oneriler{position:absolute;top:100%;left:0;right:90px;background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;z-index:4;max-height:240px;overflow:auto;box-shadow:0 6px 20px rgba(0,0,0,.15)}
  .oneriler div{padding:9px 12px;cursor:pointer;font-size:15px}.oneriler div:hover,.oneriler div.sec{background:rgba(212,18,30,.1)}
  .oneriler small{color:var(--soluk)}
  .ft-tablo{width:100%;border-collapse:separate;border-spacing:3px;font-size:12.5px;table-layout:fixed}
  .ft-tablo th{color:var(--soluk);font-weight:700;font-size:11px;text-transform:uppercase}
  .ft-tablo td{border-radius:6px;padding:7px 3px;text-align:center;background:var(--soluk);color:#fff;font-weight:700;word-break:break-word;line-height:1.2}
  .ft-tablo td.y{background:var(--yesil)} .ft-tablo td.s{background:var(--sari)} .ft-tablo td.ad{background:var(--zemin);color:var(--yazi);border:1px solid var(--cizgi);text-align:left;padding-left:6px}
  .ft-not{font-size:12.5px;color:var(--soluk);text-align:center;margin:8px 0 0}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span><span id="hak"></span></div>
    <form class="ft-giris" id="form" autocomplete="off"><input id="girdi" placeholder="Futbolcu adı yaz…" aria-label="Futbolcu adı"><button class="btn" type="submit">Tahmin</button><div class="oneriler" id="oneriler" hidden></div></form>
    <table class="ft-tablo"><thead id="baslik"></thead><tbody id="tahminler"></tbody></table>
    <p class="ft-not" id="not"></p>
''' + sonuc("Yeni futbolcu →") + '''  </section>'''
js = "const YEDEK=" + J(FT) + ";\n" + SEV_JS + r"""
const HAK=8; let VERI=YEDEK, mod=depo("mod")||"guncel", hedef=null, tahmin=[], bitti=false, oneriSec=-1;
let ist=depo("ist")||{bulunan:0,seri:0,enAz:{}};
async function yukle(){ try{ const r=await fetch(""" + json.dumps(RAW + "futbolcular.json") + r"""+"?t="+Math.floor(Date.now()/3e5)); if(r.ok){ const j=await r.json(); if(j&&j.guncel&&j.guncel.length) VERI=j; } }catch(e){} katKur(); yeni(); }
const liste=()=>mod==="guncel"?VERI.guncel:VERI.efsane;
const norm=s=>s.toLocaleLowerCase("tr-TR").normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/ı/g,"i");
function katKur(){ document.querySelectorAll("#kategoriler button").forEach(b=>{ b.classList.toggle("secili",b.dataset.k===mod); b.onclick=()=>{ mod=b.dataset.k; depo("mod",mod); katKur(); yeni(); }; }); }
function skorYaz(){ $("s1").textContent=tahmin.length+"/"+HAK; $("s2").textContent=ist.bulunan; $("s3").textContent=ist.seri; $("s4").textContent=ist.enAz[mod]||"-"; }
function yeni(){ bitti=false; tahmin=[]; sonucGizle(); hedef=siradan(liste(),"ft"+mod,x=>x.a); $("girdi").value=""; $("girdi").disabled=false;
  $("etiket").textContent=mod==="guncel"?"Süper Lig":"Efsaneler";
  $("baslik").innerHTML="<tr><th style='width:28%'>Futbolcu</th><th>Milliyet</th><th>Takım</th><th>Mevki</th>"+(mod==="guncel"?"<th>Yaş</th><th>Forma</th>":"<th>Doğum</th>")+"</tr>";
  $("not").textContent=mod==="guncel"?`Güncel kadrolar: Galatasaray, Fenerbahçe, Beşiktaş, Trabzonspor (güncelleme: ${VERI.guncelleme.split("-").reverse().join(".")}, kaynak: ${VERI.kaynak}). Yeşil: aynı · Sarı: yakın (yaşta ±2, formada ±5) · Ok: gizli değer daha büyük/küçük.`:"Efsaneler: Türk ve dünya futbolunun emekli yıldızları; takım, en çok özdeşleştiği kulüptür. Sarı: doğum yılında ±5.";
  ciz(); }
function sayiHucre(g,h,yakin){ if(g==null||h==null) return `<td>${g??"-"}</td>`; if(g===h) return `<td class="y">${g}</td>`; return `<td class="${Math.abs(g-h)<=yakin?"s":""}">${g} ${h>g?"▲":"▼"}</td>`; }
function ciz(){ $("tahminler").innerHTML=tahmin.map(g=>{ const e=(k)=>`<td class="${g[k]===hedef[k]?"y":""}">${g[k]}</td>`;
    return `<tr><td class="ad">${g.a}</td>${e("m")}${e("t")}${e("p")}${mod==="guncel"?sayiHucre(g.y,hedef.y,2)+sayiHucre(g.f,hedef.f,5):sayiHucre(g.d,hedef.d,5)}</tr>`; }).reverse().join("");
  $("hak").textContent=`Kalan hak: ${HAK-tahmin.length}`; skorYaz(); }
function oneriler(){ const q=norm($("girdi").value.trim()); const o=$("oneriler"); if(q.length<2||bitti){ o.hidden=true; return; }
  const s=liste().filter(x=>norm(x.a).includes(q)&&!tahmin.includes(x)).slice(0,8); if(!s.length){ o.hidden=true; return; }
  oneriSec=-1; o.innerHTML=s.map((x,i)=>`<div data-i="${liste().indexOf(x)}">${x.a} <small>· ${x.t}</small></div>`).join(""); o.hidden=false;
  o.querySelectorAll("div").forEach(d=>d.onmousedown=e=>{ e.preventDefault(); tahminEt(liste()[+d.dataset.i]); }); }
function tahminEt(x){ $("oneriler").hidden=true; $("girdi").value=""; if(!x||bitti) return; if(tahmin.includes(x)){ bildir("Bunu zaten denedin"); return; }
  tahmin.push(x); ciz();
  if(x===hedef){ bitti=true; ist.bulunan++; ist.seri++; if(!ist.enAz[mod]||tahmin.length<ist.enAz[mod]) ist.enAz[mod]=tahmin.length; depo("ist",ist); skorYaz(); $("girdi").disabled=true;
    sonucGoster("Buldun! ⚽", `${hedef.a} (${hedef.t}) · ${tahmin.length} tahminde`); }
  else if(tahmin.length>=HAK){ bitti=true; ist.seri=0; depo("ist",ist); skorYaz(); $("girdi").disabled=true; sonucGoster("Hakların bitti", `Gizli futbolcu: ${hedef.a} (${hedef.t})`); } }
$("girdi").addEventListener("input",oneriler);
$("girdi").addEventListener("keydown",e=>{ const d=[...$("oneriler").querySelectorAll("div")]; if(!d.length||$("oneriler").hidden) return;
  if(e.key==="ArrowDown"||e.key==="ArrowUp"){ e.preventDefault(); oneriSec=(oneriSec+(e.key==="ArrowDown"?1:-1)+d.length)%d.length; d.forEach((x,i)=>x.classList.toggle("sec",i===oneriSec)); } });
$("girdi").addEventListener("blur",()=>setTimeout(()=>$("oneriler").hidden=true,150));
$("form").onsubmit=e=>{ e.preventDefault(); const d=[...$("oneriler").querySelectorAll("div")]; if(!$("oneriler").hidden&&d.length){ tahminEt(liste()[+d[Math.max(0,oneriSec)].dataset.i]); return; }
  const q=norm($("girdi").value.trim()); const x=liste().find(x=>norm(x.a)===q); if(x) tahminEt(x); else bildir("Listeden bir futbolcu seç"); };
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>{ const ok=tahmin.includes(hedef); const kare=tahmin.map(g=>[g.m===hedef.m,g.t===hedef.t,g.p===hedef.p].map(b=>b?"🟩":"⬜").join("")+(g===hedef?" ⚽":"")).join("\n");
  P.ac({baslik:["FUTBOLCU","TAHMİN"], alt:(mod==="guncel"?"Süper Lig":"Efsaneler")+" · "+(ok?tahmin.length:"X")+"/"+HAK, kutular:[[ok?tahmin.length:"X","Tahmin"],[ist.bulunan,"Bulunan"],[ist.seri,"Seri"]], davet:"Sen kaç tahminde bulursun?",
  metin:`7yirmi4 Futbolcu Tahmin ${ok?tahmin.length:"X"}/${HAK}\n${kare}\n${SITE}`}); };
yukle();
"""
seo = f'''  <h2>Futbolcu tahmin oyunu</h2>
  <p>Gizli futbolcuyu en fazla 8 tahminde bulmaya çalıştığın, Wordle benzeri bir futbol bilgi oyunu. Her tahminden sonra milliyet, takım, mevki, yaş ve forma numarası ipuçları renklenir. İki mod var: <strong>Güncel kadrolar</strong> modunda Galatasaray, Fenerbahçe, Beşiktaş ve Trabzonspor'un bu sezonki oyuncuları ({len(FT["guncel"])} futbolcu), <strong>Efsaneler</strong> modunda Türk ve dünya futbolunun emekli yıldızları ({len(FT["efsane"])} futbolcu) sorulur.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Kutucuğa bir futbolcunun adını yazmaya başla ve listeden seç.</li><li><strong>Yeşil</strong> hücre gizli futbolcuyla aynı özelliği, <strong>sarı</strong> hücre yakın değeri gösterir. Oklar, gizli futbolcunun yaşının ya da forma numarasının daha büyük mü küçük mü olduğunu söyler.</li><li>8 hakkın bitmeden gizli futbolcuyu bul.</li></ol>
  <h2>Kadrolar ne zaman güncelleniyor?</h2>
  <p>Güncel kadro verisi transferler ve kadro değişiklikleriyle birlikte düzenli olarak güncellenir. Son güncelleme: {FT["guncelleme"]}.</p>'''
sss = [("Hangi takımların oyuncuları var?", "Güncel modda Galatasaray, Fenerbahçe, Beşiktaş ve Trabzonspor'un bu sezonki kadroları; efsaneler modunda Türk ve dünya futbolunun emekli yıldızları bulunur."),
       ("Kadrolar güncel mi?", "Evet, kadro verisi düzenli olarak güncellenir; transfer dönemlerinde yeni oyuncular eklenir."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("futbolcu-tahmin", sayfa("futbolcu-tahmin", "Futbolcu Tahmin", "Futbolcu Tahmin Oyunu – Gizli Futbolcuyu Bul (Süper Lig) | 7yirmi4",
    f"Futbolcu tahmin oyunu: milliyet, takım, mevki, yaş ve forma ipuçlarıyla gizli futbolcuyu 8 tahminde bul. Güncel Süper Lig kadroları ve efsaneler. Ücretsiz.",
    "futbolcu tahmin, futbolcu tahmin oyunu, futbol wordle, süper lig futbolcuları, gizli futbolcu, futbol bilgi yarışması, galatasaray fenerbahçe beşiktaş trabzonspor kadro",
    "Futbolcu Tahmin", "İpuçlarıyla gizli futbolcuyu 8 tahminde bul.", govde, seo, sss, js, "Spor bilgi oyunu"))
