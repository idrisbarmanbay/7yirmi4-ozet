import json, os, re, html
from ortak import sayfa, OYUNLAR

def oku(f, n):
    return [l.rstrip("\n").split("|") for l in open(f, encoding="utf-8") if l.strip() and not l.startswith("#") and len(l.split("|")) == n]

def yaz(slug, s):
    os.makedirs(f"cikti/oyunlar/{slug}", exist_ok=True)
    open(f"cikti/oyunlar/{slug}/index.html", "w", encoding="utf-8").write(s)
    print(slug, len(s))

SEVIYE_HTML = lambda a, b, c: f'''  <div class="seviye" role="group" aria-label="Zorluk seviyesi">
    <button data-s="kolay">Kolay<small>{a}</small></button>
    <button data-s="orta">Orta<small>{b}</small></button>
    <button data-s="zor">Zor<small>{c}</small></button>
  </div>'''
SKOR_HTML = '''  <div class="skor">
    <div><b id="puan">0</b><span>Puan</span></div><div><b id="seri">0</b><span>Seri</span></div>
    <div><b id="enIyi">0</b><span>En iyi seri</span></div><div><b id="toplam">0</b><span>Doğru</span></div>
  </div>'''
SEV_JS = r"""
let ayar = depo("ayar") || {seviye:"orta", kat:"Hepsi"};
let kalici = depo("kalici") || {enIyi:0, toplam:0};
let oturum = {puan:0, seri:0, oynanan:0, dogru:0};
function skorYaz(){ $("puan").textContent=oturum.puan; $("seri").textContent=oturum.seri; $("enIyi").textContent=kalici.enIyi; $("toplam").textContent=kalici.toplam; }
function seviyeKur(cb){ document.querySelectorAll(".seviye button").forEach(b=>{ b.classList.toggle("secili", b.dataset.s===ayar.seviye); b.onclick=()=>{ ayar.seviye=b.dataset.s; depo("ayar",ayar); seviyeKur(cb); oturum.seri=0; cb(); }; }); }
function kategoriKur(liste, cb){ const k=["Hepsi",...liste]; $("kategoriler").innerHTML=k.map(x=>`<button data-k="${x}" class="${x===ayar.kat?"secili":""}">${x}</button>`).join("");
  $("kategoriler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ ayar.kat=b.dataset.k; depo("ayar",ayar); kategoriKur(liste,cb); oturum.seri=0; cb(); }); }
function dogruSay(puan){ oturum.puan+=puan; oturum.seri++; oturum.dogru++; kalici.toplam++; if(oturum.seri>kalici.enIyi) kalici.enIyi=oturum.seri; depo("kalici",kalici); }
function yanlisSay(){ oturum.seri=0; depo("kalici",kalici); }
const SEVAD={kolay:"Kolay",orta:"Orta",zor:"Zor"};
function siradan(havuz, anahtar, kimlik){ // tekrar etmeden sıradaki
  const g=new Set(depo("g-"+anahtar)||[]); let aday=havuz.filter(x=>!g.has(kimlik(x)));
  if(!aday.length){ g.clear(); aday=havuz.slice(); }
  const sec=aday[Math.floor(Math.random()*aday.length)]; g.add(kimlik(sec)); depo("g-"+anahtar,[...g]); return sec; }
"""
QDUZEN_JS = r"""const QDUZEN=["QWERTYUIOPĞÜ","ASDFGHJKLŞİ","ZXCVBNMÖÇ"]; const ALFABE="ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ";"""

# ---------------- Genel Kültür Yarışması ----------------
S = oku("sorular.txt", 7)
gk = [{"s": a, "c": [b, c, d, e], "v": f, "k": g} for a, b, c, d, e, f, g in S]
kats = sorted(set(x["k"] for x in gk))
govde = SEVIYE_HTML("25 sn · temel bilgiler", "20 sn · orta düzey", "15 sn · uzman") + '''
  <div class="kategoriler" id="kategoriler" role="group" aria-label="Kategori"></div>
''' + SKOR_HTML + '''
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="kategori"></span><span>Kalan süre: <b id="kalan"></b> sn</span></div>
    <div class="sure"><i id="sureCubuk"></i></div>
    <div class="soru" id="soru"></div>
    <div class="secenek" id="secenek"></div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">Sonraki soru →</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div></div>
  </section>'''
js = "const SORULAR=" + json.dumps(gk, ensure_ascii=False, separators=(",", ":")) + ";\n" + SEV_JS + r"""
const SURE={kolay:25,orta:20,zor:15}, PUAN={kolay:10,orta:20,zor:30}, SV={kolay:"k",orta:"o",zor:"z"};
let aktif=null, kalan=0, zam=null, bitti=false;
function havuz(){ let l=SORULAR.filter(x=>x.v===SV[ayar.seviye] && (ayar.kat==="Hepsi"||x.k===ayar.kat)); if(l.length<5) l=SORULAR.filter(x=>ayar.kat==="Hepsi"||x.k===ayar.kat); return l; }
function yeni(){
  clearInterval(zam); bitti=false; aktif=siradan(havuz(), ayar.seviye+ayar.kat, x=>x.s);
  $("kategori").textContent=aktif.k; $("soru").textContent=aktif.s; $("sonuc").classList.remove("goster");
  const sec=karistir(aktif.c.map((t,i)=>({t,d:i===0})));
  $("secenek").innerHTML=sec.map((o,i)=>`<button data-d="${o.d?1:0}">${String.fromCharCode(65+i)}) ${o.t}</button>`).join("");
  $("secenek").querySelectorAll("button").forEach(b=>b.onclick=()=>cevap(b));
  kalan=SURE[ayar.seviye]; sureYaz(); zam=setInterval(()=>{ kalan--; sureYaz(); if(kalan<=0) cevap(null); },1000); skorYaz();
}
function sureYaz(){ $("kalan").textContent=Math.max(0,kalan); $("sureCubuk").style.width=(100*Math.max(0,kalan)/SURE[ayar.seviye])+"%"; }
function cevap(b){
  if(bitti) return; bitti=true; clearInterval(zam); oturum.oynanan++;
  const btns=[...$("secenek").querySelectorAll("button")]; btns.forEach(x=>{ x.disabled=true; if(x.dataset.d==="1") x.classList.add("dogru"); });
  const ok=b && b.dataset.d==="1";
  if(ok){ const p=PUAN[ayar.seviye]+kalan; dogruSay(p); $("sonucBaslik").textContent="Doğru! 🎉"; $("sonucMetin").textContent=`+${p} puan · Seri: ${oturum.seri}`; }
  else { if(b) b.classList.add("yanlis"); yanlisSay(); $("sonucBaslik").textContent=b?"Yanlış 😕":"Süre doldu ⏰"; $("sonucMetin").textContent="Doğru cevap: "+aktif.c[0]; }
  skorYaz(); $("sonuc").classList.add("goster"); $("sonraki").focus({preventScroll:true});
}
function paylas(){ P.ac({baslik:["GENEL KÜLTÜR","YARIŞMASI"], alt:SEVAD[ayar.seviye]+" seviye · "+ayar.kat, kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Sen kaç soru bilirsin?",
  metin:`7yirmi4 Genel Kültür Yarışması (${SEVAD[ayar.seviye]}) 🧠\n${oturum.oynanan} soruda ${oturum.dogru} doğru · ${oturum.puan} puan · En iyi seri: ${kalici.enIyi}\nSen de dene 👉 ${SITE}`}); }
$("sonraki").onclick=yeni; $("paylasAc").onclick=paylas;
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti){e.preventDefault();yeni();return;} const i="abcd".indexOf(e.key.toLowerCase()); if(i>=0&&!bitti){ const b=$("secenek").querySelectorAll("button")[i]; if(b) cevap(b);} });
seviyeKur(yeni); kategoriKur(""" + json.dumps(kats, ensure_ascii=False) + r""",yeni); yeni();
"""
seo = f'''  <h2>Online genel kültür yarışması</h2>
  <p>7yirmi4 Genel Kültür Yarışması, tarih, coğrafya, bilim, edebiyat, sanat ve spor alanlarında {len(gk)} soruluk havuzuyla ücretsiz, üyeliksiz ve sınırsız oynanan bir <strong>genel kültür testi</strong>dir. Her soruda dört şık vardır; süre bitmeden doğru cevabı seç, puanını ve serini büyüt.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviyeni seç: Kolay, Orta ya da Zor.</li><li>İstersen kategori seç ya da tüm kategorilerden karışık sorularla oyna.</li><li>Süre dolmadan şıklardan birine dokun ya da klavyede A, B, C, D tuşlarına bas.</li><li>Doğru cevap yeşil, yanlış cevap kırmızı yanar. "Sonraki soru" ile devam et.</li></ol>
  <h2>Seviyeler ve puanlama</h2>
  <table><thead><tr><th>Seviye</th><th>Süre</th><th>Taban puan</th></tr></thead><tbody><tr><td>Kolay</td><td>25 sn</td><td>10</td></tr><tr><td>Orta</td><td>20 sn</td><td>20</td></tr><tr><td>Zor</td><td>15 sn</td><td>30</td></tr></tbody></table>
  <p>Her doğru cevapta taban puanın üzerine kalan saniye kadar bonus eklenir. Art arda doğru cevaplar serini uzatır; en iyi serin tarayıcında saklanır.</p>
  <h2>Genel kültür soruları ve cevapları nasıl seçildi?</h2>
  <p>Sorular okul müfredatında ve günlük hayatta sık karşılaşılan, doğrulanabilir bilgilerden seçildi: Türkiye ve dünya tarihi, başkentler, nehirler ve dağlar, ünlü eserler ve yazarlar, temel bilim bilgileri ve spor tarihi. Aynı soru, havuzdaki tüm sorular çıkmadan tekrar etmez.</p>'''
sss = [("Genel kültür yarışması ücretsiz mi?", "Evet, tamamen ücretsizdir; üyelik ya da indirme gerekmez."),
       ("Kaç soru var?", f"Üç seviyede toplam {len(gk)} soru bulunur ve havuz düzenli olarak genişletilir. Sorular bitince havuz yeniden karılır, oyun sınırsız devam eder."),
       ("Telefonda oynanır mı?", "Evet. Oyun telefon, tablet ve bilgisayarda tarayıcıdan çalışır."),
       ("Sonucumu nasıl paylaşırım?", "Bir soruyu cevapladıktan sonra Paylaş düğmesine bas. Instagram hikayesine uygun dikey bir görsel oluşturulur; WhatsApp, X, Facebook ve Telegram'da da paylaşabilirsin.")]
yaz("genel-kultur-yarismasi", sayfa("genel-kultur-yarismasi", "Genel Kültür Yarışması",
    "Genel Kültür Yarışması – Online Genel Kültür Testi ve Soruları | 7yirmi4",
    f"Online genel kültür yarışması: {len(gk)} soru, kolay-orta-zor seviye, süreli 4 şıklı sorular. Tarih, coğrafya, bilim, edebiyat ve spor. Ücretsiz, sınırsız, hikayede paylaş.",
    "genel kültür yarışması, genel kültür soruları, genel kültür testi, bilgi yarışması, online quiz, genel kültür soruları ve cevapları",
    "Genel Kültür Yarışması", "Süreli, dört şıklı sorularla bilgini test et. Seviyeni seç, seriyi uzat.", govde, seo, sss, js))

# ---------------- Doğru mu Yanlış mı ----------------
D = oku("dogruyanlis.txt", 4)
dy = [{"s": a, "d": b == "D", "a": c, "k": k} for a, b, c, k in D]
govde = SEVIYE_HTML("15 sn süre", "10 sn süre", "6 sn süre") + SKOR_HTML + '''
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="kategori"></span><span>Kalan süre: <b id="kalan"></b> sn</span></div>
    <div class="sure"><i id="sureCubuk"></i></div>
    <div class="soru" id="soru" style="min-height:84px;display:flex;align-items:center;justify-content:center;text-align:center"></div>
    <div class="secenek" style="grid-template-columns:1fr 1fr">
      <button id="bD" style="text-align:center;font-size:19px;padding:18px">✓ Doğru</button>
      <button id="bY" style="text-align:center;font-size:19px;padding:18px">✗ Yanlış</button>
    </div>
    <div class="aciklama" id="aciklama"></div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">Sonraki →</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div></div>
  </section>'''
js = "const ONERMELER=" + json.dumps(dy, ensure_ascii=False, separators=(",", ":")) + ";\n" + SEV_JS + r"""
const SURE={kolay:15,orta:10,zor:6}, PUAN={kolay:10,orta:15,zor:25};
let aktif=null, kalan=0, zam=null, bitti=false;
function yeni(){
  clearInterval(zam); bitti=false; aktif=siradan(ONERMELER, "dy", x=>x.s);
  $("kategori").textContent=aktif.k; $("soru").textContent=aktif.s; $("sonuc").classList.remove("goster"); $("aciklama").classList.remove("goster");
  ["bD","bY"].forEach(i=>{ $(i).disabled=false; $(i).className=""; });
  kalan=SURE[ayar.seviye]; sureYaz(); zam=setInterval(()=>{ kalan--; sureYaz(); if(kalan<=0) cevap(null); },1000); skorYaz();
}
function sureYaz(){ $("kalan").textContent=Math.max(0,kalan); $("sureCubuk").style.width=(100*Math.max(0,kalan)/SURE[ayar.seviye])+"%"; }
function cevap(secim){
  if(bitti) return; bitti=true; clearInterval(zam); oturum.oynanan++;
  $("bD").disabled=$("bY").disabled=true; $(aktif.d?"bD":"bY").classList.add("dogru");
  const ok = secim!==null && secim===aktif.d;
  if(secim!==null && !ok) $(secim?"bD":"bY").classList.add("yanlis");
  if(ok){ const p=PUAN[ayar.seviye]+kalan; dogruSay(p); $("sonucBaslik").textContent="Bildin! 🎯"; $("sonucMetin").textContent=`+${p} puan · Seri: ${oturum.seri}`; }
  else { yanlisSay(); $("sonucBaslik").textContent=secim===null?"Süre doldu ⏰":"Olmadı 😕"; $("sonucMetin").textContent="Bu bilgi "+(aktif.d?"DOĞRU":"YANLIŞ")+"."; }
  $("aciklama").textContent=aktif.a; $("aciklama").classList.add("goster");
  skorYaz(); $("sonuc").classList.add("goster"); $("sonraki").focus({preventScroll:true});
}
function paylas(){ P.ac({baslik:["DOĞRU MU","YANLIŞ MI?"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Sen kaçını bilirsin?",
  metin:`7yirmi4 Doğru mu Yanlış mı? ✅❌\n${oturum.oynanan} bilgide ${oturum.dogru} doğru · En iyi seri: ${kalici.enIyi}\nSen de dene 👉 ${SITE}`}); }
$("bD").onclick=()=>cevap(true); $("bY").onclick=()=>cevap(false); $("sonraki").onclick=yeni; $("paylasAc").onclick=paylas;
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti){e.preventDefault();yeni();return;} if(bitti) return;
  if(e.key==="ArrowLeft"||tr(e.key)==="D") cevap(true); if(e.key==="ArrowRight"||tr(e.key)==="Y") cevap(false); });
seviyeKur(yeni); yeni();
"""
seo = f'''  <h2>Doğru mu yanlış mı oyunu nedir?</h2>
  <p>Ekrana gelen bilginin doğru mu yanlış mı olduğuna süre bitmeden karar verdiğin hızlı bir bilgi oyunudur. Havuzda bilim, tarih, coğrafya, edebiyat, sanat ve spordan {len(dy)} önerme var. Her cevaptan sonra kısa bir açıklamayla doğrusunu öğrenirsin; böylece oynarken genel kültürün de gelişir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviyeni seç; seviye, karar verme süreni belirler (15, 10 ya da 6 saniye).</li><li>Bilgiyi oku, "Doğru" ya da "Yanlış" düğmesine bas. Klavyede D/Y harfleri ya da sol/sağ ok tuşları da çalışır.</li><li>Açıklamayı oku ve "Sonraki" ile devam et. Art arda doğru cevaplar serini uzatır.</li></ol>
  <h2>Neden faydalı?</h2>
  <p>Yaygın yanlış bilinen bilgileri ("yarasalar kördür", "deve hörgücünde su depolar" gibi) düzeltir, hızlı düşünmeyi teşvik eder. Arkadaşlarınla skorunu paylaşıp kim daha uzun seri yapacak yarışabilirsin.</p>'''
sss = [("Kaç soru var?", f"{len(dy)} önerme bulunur; hepsi çıkmadan aynı önerme tekrar gelmez. Sonra havuz yeniden karılır, oyun sınırsızdır."),
       ("Cevapların doğruluğu nereden?", "Önermeler ders kitaplarında ve ansiklopedilerde yer alan, doğrulanabilir genel bilgilerden seçildi; her cevabın altında kısa açıklama bulunur."),
       ("Ücretsiz mi?", "Evet, ücretsiz ve üyeliksizdir.")]
yaz("dogru-mu-yanlis-mi", sayfa("dogru-mu-yanlis-mi", "Doğru mu Yanlış mı?",
    "Doğru mu Yanlış mı? – Online Bilgi Oyunu | 7yirmi4",
    f"Doğru mu yanlış mı oyunu: {len(dy)} bilgi, süreli turlar, her cevapta açıklama. Bilim, tarih, coğrafya ve spor. Ücretsiz, sınırsız, hikayede paylaş.",
    "doğru mu yanlış mı, doğru yanlış oyunu, bilgi oyunu, genel kültür, doğru yanlış soruları, online quiz",
    "Doğru mu Yanlış mı?", "Bilgiyi oku, hızlı karar ver. Doğrusunu açıklamasıyla öğren.", govde, seo, sss, js))

# ---------------- Hangisi Önce Oldu ----------------
O = oku("olaylar.txt", 3)
ol = [{"o": a, "y": int(b), "k": c} for a, b, c in O]
govde = SEVIYE_HTML("en az 100 yıl fark", "20-100 yıl fark", "20 yıldan az fark") + SKOR_HTML + '''
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket">Hangisi önce oldu?</span><span id="durum"></span></div>
    <div class="secenek" id="secenek"></div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">Sonraki →</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div></div>
  </section>'''
js = "const OLAYLAR=" + json.dumps(ol, ensure_ascii=False, separators=(",", ":")) + ";\n" + SEV_JS + r"""
const PUAN={kolay:10,orta:20,zor:30};
const ARALIK={kolay:[100,1e9],orta:[20,99],zor:[1,19]};
let cift=null, bitti=false;
const yil=y=>y<0?("MÖ "+(-y)):String(y);
function yeni(){
  bitti=false; $("sonuc").classList.remove("goster");
  const [a,b]=ARALIK[ayar.seviye]; let t=0, x, y;
  do{ x=OLAYLAR[Math.floor(Math.random()*OLAYLAR.length)]; y=OLAYLAR[Math.floor(Math.random()*OLAYLAR.length)]; t++; }
  while(t<500 && (x===y || Math.abs(x.y-y.y)<a || Math.abs(x.y-y.y)>b));
  cift=[x,y];
  $("secenek").innerHTML=cift.map((o,i)=>`<button data-i="${i}" style="padding:18px 14px;font-size:17px"><span style="display:block;font-size:12px;color:inherit;opacity:.75;font-weight:700;text-transform:uppercase;margin-bottom:4px">${o.k}</span>${o.o}<span class="yil" style="display:none;font-size:22px;font-weight:900;margin-top:6px"></span></button>`).join('<div style="text-align:center;font-weight:800;color:var(--soluk)">mı, yoksa</div>');
  $("secenek").querySelectorAll("button").forEach(b=>b.onclick=()=>cevap(+b.dataset.i));
  $("durum").textContent="Önce olana dokun"; skorYaz();
}
function cevap(i){
  if(bitti) return; bitti=true; oturum.oynanan++;
  const once = cift[0].y<=cift[1].y?0:1, ok=i===once;
  $("secenek").querySelectorAll("button").forEach((b,j)=>{ b.disabled=true; const s=b.querySelector(".yil"); s.textContent=yil(cift[j].y); s.style.display="block"; if(j===once) b.classList.add("dogru"); else if(j===i) b.classList.add("yanlis"); });
  const fark=Math.abs(cift[0].y-cift[1].y);
  if(ok){ const p=PUAN[ayar.seviye]; dogruSay(p); $("sonucBaslik").textContent="Doğru! ⏳"; $("sonucMetin").textContent=`+${p} puan · ${fark} yıl fark · Seri: ${oturum.seri}`; }
  else { yanlisSay(); $("sonucBaslik").textContent="Olmadı 😕"; $("sonucMetin").textContent=`Aralarında ${fark} yıl var.`; }
  skorYaz(); $("sonuc").classList.add("goster"); $("sonraki").focus({preventScroll:true});
}
function paylas(){ P.ac({baslik:["HANGİSİ","ÖNCE OLDU?"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Tarih bilgine güveniyor musun?",
  metin:`7yirmi4 Hangisi Önce Oldu? ⏳\n${oturum.oynanan} turda ${oturum.dogru} doğru · En iyi seri: ${kalici.enIyi}\nSen de dene 👉 ${SITE}`}); }
$("sonraki").onclick=yeni; $("paylasAc").onclick=paylas;
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti){e.preventDefault();yeni();return;} if(!bitti&&(e.key==="1"||e.key==="ArrowUp")) cevap(0); if(!bitti&&(e.key==="2"||e.key==="ArrowDown")) cevap(1); });
seviyeKur(yeni); yeni();
"""
seo = f'''  <h2>Hangisi önce oldu? Tarih oyunu</h2>
  <p>Karşına çıkan iki tarihi olaydan hangisinin daha önce yaşandığını tahmin ettiğin bir zaman çizelgesi oyunu. Havuzda antik çağdan günümüze {len(ol)} olay var: Türkiye tarihi, dünya tarihi, bilim ve teknoloji buluşları, spor ve kültür. Cevabını verdikten sonra iki olayın yılı da gösterilir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviyeni seç. Seviye, iki olay arasındaki zaman farkını belirler: Kolayda en az 100 yıl, Ortada 20-100 yıl, Zorda 20 yıldan az.</li><li>Önce yaşandığını düşündüğün olaya dokun (klavyede 1 ya da 2).</li><li>Yılları gör, "Sonraki" ile yeni çifte geç. Kelime ya da tur sınırı yok.</li></ol>
  <h2>Kimler için uygun?</h2>
  <p>Tarih derslerine hazırlanan öğrenciler, KPSS ve benzeri sınavlara çalışanlar ve genel kültürünü test etmek isteyen herkes için eğlenceli bir tekrar aracıdır.</p>'''
sss = [("Kaç olay var?", f"{len(ol)} olay bulunur; her turda bunlardan rastgele iki olay seçildiği için yüzlerce farklı eşleşme çıkar."),
       ("MÖ ne demek?", "Milattan önce anlamına gelir; MÖ tarihler milattan sonraki tüm tarihlerden önce gelir."),
       ("Ücretsiz mi?", "Evet, ücretsiz ve üyeliksizdir.")]
yaz("hangisi-once-oldu", sayfa("hangisi-once-oldu", "Hangisi Önce Oldu?",
    "Hangisi Önce Oldu? – Online Tarih ve Zaman Çizelgesi Oyunu | 7yirmi4",
    f"Hangisi önce oldu oyunu: {len(ol)} tarihi olay, kolay-orta-zor seviye. Türkiye ve dünya tarihi, bilim buluşları, spor. Ücretsiz, sınırsız tarih bilgi oyunu.",
    "hangisi önce oldu, tarih oyunu, zaman çizelgesi oyunu, tarih bilgi yarışması, tarih soruları, online tarih quiz",
    "Hangisi Önce Oldu?", "İki olaydan hangisi daha önce yaşandı? Tahmin et, yılları gör.", govde, seo, sss, js, "Tarih oyunu"))

# ---------------- Haftanın Haber Quizi ----------------
HQ = json.load(open("/home/claude/7yirmi4-ozet/oyunlar/haber-quiz.json", encoding="utf-8"))
govde = '''  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="hafta"></span><span id="ilerleme"></span></div>
    <div class="sure"><i id="ilerCubuk" style="width:0"></i></div>
    <div id="oyunAlan">
      <div class="soru" id="soru"></div>
      <div class="secenek" id="secenek"></div>
      <div class="aciklama" id="aciklama"></div>
      <div class="dugmeler" style="margin-top:12px"><button class="btn" id="sonraki" style="display:none">Sonraki soru →</button></div>
    </div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="paylasAc">Sonucu paylaş</button><button class="btn ikincil" id="tekrar">Tekrar oyna</button></div>
      <p style="margin-top:12px;font-size:14px">Haberlerin ayrıntısı için <a href="/?k=ozet" style="color:var(--vurgu);font-weight:700">Günün Özeti</a> sayfasına göz at.</p></div>
  </section>'''
js = "const YEDEK=" + json.dumps(HQ, ensure_ascii=False, separators=(",", ":")) + ";\n" + r"""
let Q=YEDEK, sira=[], i=0, dogru=0, bitti=false;
async function yukle(){ try{ const r=await fetch("https://raw.githubusercontent.com/idrisbarmanbay/7yirmi4-ozet/main/oyunlar/haber-quiz.json?t="+Math.floor(Date.now()/3e5)); if(r.ok){ const j=await r.json(); if(j&&j.sorular&&j.sorular.length) Q=j; } }catch(e){} basla(); }
function basla(){ $("hafta").textContent=Q.baslik; sira=karistir(Q.sorular); i=0; dogru=0; $("sonuc").classList.remove("goster"); $("oyunAlan").style.display=""; goster(); }
function goster(){
  bitti=false; const s=sira[i]; $("ilerleme").textContent=`Soru ${i+1}/${sira.length} · ${dogru} doğru`; $("ilerCubuk").style.width=(100*i/sira.length)+"%";
  $("soru").textContent=s.s; $("aciklama").classList.remove("goster"); $("sonraki").style.display="none";
  const sec=karistir([{t:s.d,d:1},...s.y.map(t=>({t,d:0}))]);
  $("secenek").innerHTML=sec.map((o,k)=>`<button data-d="${o.d}">${String.fromCharCode(65+k)}) ${o.t}</button>`).join("");
  $("secenek").querySelectorAll("button").forEach(b=>b.onclick=()=>cevap(b));
}
function cevap(b){
  if(bitti) return; bitti=true; const s=sira[i];
  $("secenek").querySelectorAll("button").forEach(x=>{ x.disabled=true; if(x.dataset.d==="1") x.classList.add("dogru"); });
  if(b.dataset.d==="1") dogru++; else b.classList.add("yanlis");
  const a=$("aciklama"); a.textContent=s.a+" "; const l=document.createElement("a"); l.href=s.l; l.target="_blank"; l.rel="noopener"; l.textContent="Kaynak: "+s.k; a.appendChild(l); a.classList.add("goster");
  $("ilerleme").textContent=`Soru ${i+1}/${sira.length} · ${dogru} doğru`;
  $("sonraki").textContent = i+1<sira.length ? "Sonraki soru →" : "Sonucu gör →"; $("sonraki").style.display=""; $("sonraki").focus({preventScroll:true});
}
function bitir(){
  $("ilerCubuk").style.width="100%"; $("oyunAlan").style.display="none";
  const n=sira.length, o=dogru/n; const unvan = o===1?"Gündem ustası 🏆":o>=.75?"Haberleri yakından izliyorsun 📰":o>=.5?"Fena değil 👍":"Bu hafta biraz kaçırmışsın 🙈";
  $("sonucBaslik").textContent=`${dogru}/${n} · ${unvan}`; $("sonucMetin").textContent=Q.baslik+" gündemi";
  const k=depo("en")||{}; if(!(k[Q.hafta]>=dogru)){ k[Q.hafta]=dogru; depo("en",k); }
  $("sonuc").classList.add("goster");
}
$("sonraki").onclick=()=>{ if(i+1<sira.length){ i++; goster(); } else bitir(); };
$("tekrar").onclick=basla;
$("paylasAc").onclick=()=>P.ac({baslik:["HAFTANIN","HABER QUİZİ"], alt:Q.baslik, kutular:[[dogru+"/"+sira.length,"Doğru"],["%"+Math.round(100*dogru/sira.length),"Başarı"],[(depo("en")||{})[Q.hafta]||dogru,"En iyi"]], davet:"Gündemi ne kadar takip ettin?",
  metin:`7yirmi4 Haftanın Haber Quizi 📰 (${Q.baslik})\n${sira.length} soruda ${dogru} doğru!\nSen kaç yaparsın? 👉 ${SITE}`});
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti&&$("sonraki").style.display!=="none"){e.preventDefault();$("sonraki").click();return;} const k="abcd".indexOf(e.key.toLowerCase()); if(k>=0&&!bitti){ const b=$("secenek").querySelectorAll("button")[k]; if(b) cevap(b);} });
yukle();
"""
seo = '''  <h2>Haftanın haber quizi nedir?</h2>
  <p>Her hafta 7yirmi4'te yayımlanan Günün Özeti ve Analiz yazılarından hazırlanan bir <strong>gündem testi</strong>dir. Ekonomi, siyaset, dünya, spor ve teknoloji haberlerinden derlenen sorularla haftanın gelişmelerini ne kadar takip ettiğini ölçer. Her cevabın ardından kısa bir açıklama ve haberin kaynağı gösterilir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Soruyu oku, dört şıktan birini seç (klavyede A, B, C, D).</li><li>Doğru cevap yeşil yanar; açıklamayı ve kaynağı oku.</li><li>Tüm soruları bitirince sonucunu ve unvanını gör, paylaş.</li></ol>
  <h2>Sorular ne zaman yenilenir?</h2>
  <p>Quiz her hafta yeni haberlerle güncellenir. Bu sayfayı yer imlerine ekleyerek her hafta gündem bilgini test edebilirsin.</p>'''
sss = [("Haber quizi ne sıklıkla güncelleniyor?", "Her hafta, o haftanın öne çıkan haberleriyle yenilenir."),
       ("Sorular hangi haberlerden hazırlanıyor?", "7yirmi4 Günün Özeti'nde kaynağıyla yer alan haberlerden; her cevabın altında kaynak bağlantısı vardır."),
       ("Geçmiş haftaların quizleri var mı?", "Şu an güncel haftanın quizi yayında; geçmiş haftalar ileride arşivlenecek.")]
yaz("haftanin-haber-quizi", sayfa("haftanin-haber-quizi", "Haftanın Haber Quizi",
    "Haftanın Haber Quizi – Gündem Bilgi Yarışması | 7yirmi4",
    "Haftanın haber quizi: bu haftanın gündeminden sorularla haberleri ne kadar takip ettiğini test et. Ekonomi, siyaset, spor, dünya. Her hafta yenilenir, ücretsiz.",
    "haftanın haber quizi, gündem quiz, haber bilgi yarışması, güncel olaylar testi, gündem soruları, haftanın haberleri",
    "Haftanın Haber Quizi", "Bu haftanın gündemini ne kadar takip ettin? Soruları cevapla, kaynağıyla öğren.", govde, seo, sss, js, "Bilgi yarışması"))

# ---------------- Karışık Harf ----------------
H = {}; k = None
for l in open("kelimeler.txt", encoding="utf-8"):
    l = l.strip()
    if l.startswith("#"): k = l[1:]
    elif "|" in l:
        w, ip = l.split("|", 1)
        if " " not in w and 4 <= len(w) <= 10: H.setdefault(k, []).append([w, ip])
kh = [{"w": w, "i": ip, "k": kk} for kk, v in H.items() for w, ip in v]
govde = SEVIYE_HTML("4-5 harf · 60 sn", "6-7 harf · 50 sn", "8+ harf · 45 sn") + SKOR_HTML + '''
  <style>
  .karo{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:6px 0 10px;min-height:52px}
  .karo button{width:44px;height:50px;border-radius:10px;border:1px solid var(--cizgi);background:var(--zemin);color:var(--yazi);font-size:22px;font-weight:800;cursor:pointer;box-shadow:0 2px 0 var(--cizgi)}
  .karo button:disabled{opacity:.25;cursor:default}
  .cevap{display:flex;flex-wrap:wrap;justify-content:center;gap:5px;margin:6px 0 12px;min-height:48px}
  .cevap span{width:38px;height:46px;border-bottom:3px solid var(--yazi);display:grid;place-items:center;font-size:24px;font-weight:800}
  .cevap.dogru span{color:var(--yesil);border-color:var(--yesil)} .cevap.yanlis span{color:var(--vurgu);border-color:var(--vurgu)}
  .araclar{display:flex;gap:6px;justify-content:center;flex-wrap:wrap}
  .araclar button{padding:8px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;font-size:14px;cursor:pointer}
  .ipucu{text-align:center;color:var(--soluk);font-size:14.5px;margin:0 0 6px;min-height:22px}
  @media(max-width:420px){.karo button{width:38px;height:46px;font-size:20px}.cevap span{width:30px;height:40px;font-size:20px}}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="kategori"></span><span>Kalan süre: <b id="kalan"></b> sn</span></div>
    <div class="sure"><i id="sureCubuk"></i></div>
    <div class="ipucu" id="ipucu"></div>
    <div class="cevap" id="cevap"></div>
    <div class="karo" id="karo"></div>
    <div class="araclar" id="araclar"><button id="sil">⌫ Sil</button><button id="temizle">Temizle</button><button id="karistirB">⟳ Karıştır</button><button id="ipucuB">💡 İpucu (-5)</button><button id="pas">Pas</button></div>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">Sonraki kelime →</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div></div>
  </section>'''
js = "const KELIMELER=" + json.dumps(kh, ensure_ascii=False, separators=(",", ":")) + ";\n" + SEV_JS + r"""
const SURE={kolay:60,orta:50,zor:45}, PUAN={kolay:10,orta:20,zor:30}, UZ={kolay:[4,5],orta:[6,7],zor:[8,10]};
let aktif=null, harfler=[], secilen=[], kalan=0, zam=null, bitti=false, ipucuAcik=false, ceza=0;
function havuz(){ const [a,b]=UZ[ayar.seviye]; return KELIMELER.filter(x=>x.w.length>=a&&x.w.length<=b); }
function yeni(){
  clearInterval(zam); bitti=false; ipucuAcik=false; ceza=0; aktif=siradan(havuz(), "kh"+ayar.seviye, x=>x.w);
  do{ harfler=karistir([...aktif.w]); } while(harfler.join("")===aktif.w && aktif.w.length>1 && new Set(aktif.w).size>1);
  secilen=[]; $("kategori").textContent=aktif.k; $("ipucu").textContent="Kategori: "+aktif.k; $("sonuc").classList.remove("goster"); $("araclar").style.display=""; $("cevap").className="cevap";
  ciz(); kalan=SURE[ayar.seviye]; sureYaz(); zam=setInterval(()=>{ kalan--; sureYaz(); if(kalan<=0) bitir(false,true); },1000); skorYaz();
}
function sureYaz(){ $("kalan").textContent=Math.max(0,kalan); $("sureCubuk").style.width=(100*Math.max(0,kalan)/SURE[ayar.seviye])+"%"; }
function ciz(){
  $("cevap").innerHTML=[...aktif.w].map((c,i)=>`<span>${bitti?aktif.w[i]:(secilen[i]!==undefined?harfler[secilen[i]]:"")}</span>`).join("");
  $("karo").innerHTML=harfler.map((h,i)=>`<button data-i="${i}" ${secilen.includes(i)||bitti?"disabled":""}>${h}</button>`).join("");
  $("karo").querySelectorAll("button").forEach(b=>b.onclick=()=>sec(+b.dataset.i));
}
function sec(i){ if(bitti||secilen.includes(i)) return; secilen.push(i); ciz(); if(secilen.length===aktif.w.length){ const t=secilen.map(j=>harfler[j]).join(""); if(t===aktif.w) bitir(true); else { $("cevap").className="cevap yanlis"; setTimeout(()=>{ if(!bitti){ secilen=[]; $("cevap").className="cevap"; ciz(); } },600); } } }
function harfYaz(h){ const i=harfler.findIndex((x,j)=>x===h&&!secilen.includes(j)); if(i>=0) sec(i); }
function bitir(ok,sure){
  if(bitti) return; bitti=true; clearInterval(zam); oturum.oynanan++; $("araclar").style.display="none";
  if(ok){ const p=Math.max(1,PUAN[ayar.seviye]+kalan-ceza); dogruSay(p); $("cevap").className="cevap dogru"; $("sonucBaslik").textContent="Buldun! 🎉"; $("sonucMetin").textContent=`+${p} puan · Seri: ${oturum.seri}`; }
  else { yanlisSay(); $("cevap").className="cevap yanlis"; $("sonucBaslik").textContent=sure?"Süre doldu ⏰":"Pas geçildi"; $("sonucMetin").textContent="Doğru kelime: "+aktif.w; }
  ciz(); skorYaz(); $("sonuc").classList.add("goster"); $("sonraki").focus({preventScroll:true});
}
$("sil").onclick=()=>{ if(!bitti){ secilen.pop(); $("cevap").className="cevap"; ciz(); } };
$("temizle").onclick=()=>{ if(!bitti){ secilen=[]; $("cevap").className="cevap"; ciz(); } };
$("karistirB").onclick=()=>{ if(bitti) return; secilen=[]; harfler=karistir(harfler); ciz(); };
$("ipucuB").onclick=()=>{ if(bitti||ipucuAcik) return; ipucuAcik=true; ceza=5; $("ipucu").textContent="İpucu: "+aktif.i; };
$("pas").onclick=()=>bitir(false,false);
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["KARIŞIK","HARF"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Bulunan"]], davet:"Harfleri sen de çöz!",
  metin:`7yirmi4 Karışık Harf (${SEVAD[ayar.seviye]}) 🔤\n${oturum.oynanan} kelimede ${oturum.dogru} doğru · ${oturum.puan} puan\nSen de dene 👉 ${SITE}`});
document.addEventListener("keydown",e=>{ if(P.acik()||e.ctrlKey||e.metaKey||e.altKey) return; if(e.key==="Enter"&&bitti){e.preventDefault();yeni();return;} if(bitti) return;
  if(e.key==="Backspace"){ e.preventDefault(); $("sil").click(); return; } const h=tr(e.key); if(h.length===1) harfYaz(h); });
seviyeKur(yeni); yeni();
"""
seo = f'''  <h2>Karışık harf oyunu nedir?</h2>
  <p>Harfleri karıştırılmış bir kelimeyi süre bitmeden doğru sıraya dizdiğin klasik bir <strong>anagram</strong> oyunudur. Genel kültür, spor, magazin, bilim, ekonomi ve daha birçok kategoriden {len(kh)} Türkçe kelime vardır. Kategori her zaman görünür; takılırsan ipucu alabilirsin.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviyeni seç: Kolayda 4-5, Ortada 6-7, Zorda 8 ve daha uzun harfli kelimeler gelir.</li><li>Harflere sırayla dokun ya da klavyeden yaz. Yanlış dizilim kırmızı yanar ve sıfırlanır.</li><li>"Karıştır" harflerin yerini değiştirir, "Sil" son harfi geri alır, "İpucu" kelimenin anlamını gösterir (5 puan düşer).</li><li>Kelimeyi bulunca kalan süre kadar bonus puan kazanırsın. Kelime sınırı yok.</li></ol>
  <h2>Anagram çözme taktikleri</h2>
  <ul><li>Önce kelimenin sonunda sık görülen ekleri ve hece kalıplarını ara: -LIK, -CI, -LI gibi.</li><li>Ünlüleri ünsüzlerin arasına yerleştirerek hece hece dene.</li><li>Takıldığında harfleri yeniden karıştır; farklı dizilim yeni fikir verir.</li></ul>'''
sss = [("Karışık harf oyunu ücretsiz mi?", "Evet, ücretsiz ve üyeliksizdir."),
       ("Kaç kelime var?", f"{len(kh)} kelime bulunur; hepsi çıkmadan aynı kelime tekrar gelmez."),
       ("İpucu almak puanımı etkiler mi?", "İpucu 5 puan düşürür; kelimeyi bulursan yine de puan kazanırsın.")]
yaz("karisik-harf", sayfa("karisik-harf", "Karışık Harf",
    "Karışık Harf Oyunu – Online Türkçe Anagram Kelime Oyunu | 7yirmi4",
    f"Karışık harf oyunu: harfleri karışık kelimeyi süre bitmeden bul. {len(kh)} Türkçe kelime, kolay-orta-zor seviye, ipucu. Ücretsiz, sınırsız online anagram oyunu.",
    "karışık harf, karışık harflerden kelime bulma, anagram oyunu, kelime oyunu, harflerden kelime türetme, türkçe kelime oyunu",
    "Karışık Harf Oyunu", "Harfleri doğru sıraya diz, kelimeyi süre bitmeden bul.", govde, seo, sss, js, "Kelime oyunu"))

# ---------------- 5 Harfli Kelime Bulmaca ----------------
SOZ = json.load(open("bes_sozluk2.json", encoding="utf-8"))
CEV = json.load(open("bes_cevap.json", encoding="utf-8"))
up = lambda w: w.replace("i", "İ").replace("ı", "I").upper()
SOZ = sorted(set(up(w) for w in SOZ)); CEV = [up(w) for w in CEV]
govde = '''  <style>
  .izgara{display:grid;grid-template-rows:repeat(6,1fr);gap:6px;width:min(410px,100%,calc((100vh - 330px) * .83 + 80px));width:min(410px,100%,calc((100dvh - 330px) * .83 + 80px));margin:4px auto 12px}
  .satir{display:grid;grid-template-columns:repeat(5,1fr) 74px;gap:6px;align-items:center}
  .onay{height:100%;max-height:64px;border:0;border-radius:10px;background:var(--vurgu);color:#fff;font-weight:800;font-size:13px;cursor:pointer;padding:0 4px;line-height:1.15}
  .onay:disabled{background:var(--cizgi);color:var(--soluk);cursor:default}
  .onay.hazir{animation:nabiz 1s infinite}
  .ust-arac{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:0 0 8px}
  .ust-arac .lejant{margin:0;justify-content:flex-start}
  #yeniBtn{flex:none;padding:7px 12px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;font-size:13px;cursor:pointer}
  .satir.salla{animation:salla .4s}
  @keyframes salla{20%,60%{transform:translateX(-6px)}40%,80%{transform:translateX(6px)}}
  .kutu{aspect-ratio:1;border:2px solid var(--cizgi);border-radius:8px;display:grid;place-items:center;font-size:clamp(18px,7vw,28px);font-weight:900;background:var(--kart)}
  #oyunKart{scroll-margin-top:6px}
  @media(max-width:600px){.lejant{font-size:11px;gap:8px;flex-wrap:nowrap}.sira button{padding:15px 0}.istat b{font-size:16px}#oyunKart{padding:10px}}
  .kutu.dolu{border-color:var(--soluk)}
  .kutu.y{background:var(--yesil);border-color:var(--yesil);color:#fff}.kutu.s{background:var(--sari);border-color:var(--sari);color:#fff}.kutu.g{background:var(--soluk);border-color:var(--soluk);color:#fff}
  .klavye{display:flex;flex-direction:column;gap:6px}
  .sira{display:flex;justify-content:center;gap:4px}
  .sira button{flex:1 1 0;max-width:46px;min-width:0;padding:14px 0;border:0;border-radius:6px;background:var(--cizgi);color:var(--yazi);font-size:15px;font-weight:800;cursor:pointer;touch-action:manipulation}
  .sira button.genis{max-width:70px;flex:1.6 1 0;font-size:12px}
  .sira button.y{background:var(--yesil);color:#fff}.sira button.s{background:var(--sari);color:#fff}.sira button.g{background:var(--soluk);color:#fff;opacity:.6}
  .sira button.yok{opacity:.3;cursor:default}
  #girBtn:disabled{opacity:.35;cursor:default} #girBtn.hazir{animation:nabiz 1s infinite}
  @keyframes nabiz{50%{transform:scale(1.06)}}
  .istat{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:0 0 10px}
  .istat div{background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;padding:6px 4px;text-align:center}.istat b{display:block;font-size:19px}.istat span{font-size:11.5px;color:var(--soluk)}
  .lejant{display:flex;gap:10px;justify-content:center;font-size:12.5px;color:var(--soluk);margin:0 0 8px;flex-wrap:wrap}
  .lejant i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:4px;vertical-align:-1px}
  </style>
  <div class="istat"><div><b id="oynanan">0</b><span>Oynanan</span></div><div><b id="oran">0</b><span>Kazanma %</span></div><div><b id="seri">0</b><span>Seri</span></div><div><b id="enIyi">0</b><span>En iyi seri</span></div></div>
  <section class="kart" id="oyunKart" aria-live="polite">
    <div class="ust-arac"><div class="lejant"><span><i style="background:var(--yesil)"></i>Doğru yerde</span><span><i style="background:var(--sari)"></i>Kelimede var, yeri yanlış</span><span><i style="background:var(--soluk)"></i>Kelimede yok</span></div></div>
    <input id="gizli" type="text" inputmode="text" autocomplete="off" autocorrect="off" autocapitalize="characters" spellcheck="false" aria-label="Tahmin yaz" value=" " style="position:absolute;opacity:0;width:1px;height:1px;font-size:16px;border:0;padding:0;pointer-events:none">
    <div class="izgara" id="izgara" style="cursor:text" title="Yazmak için dokun"></div>
    <p id="durumYazi" role="status" style="min-height:22px;margin:-4px 0 8px;text-align:center;font-weight:700;font-size:14px;color:var(--vurgu)"></p>
    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">Yeni kelime →</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div><div style="height:12px"></div></div>
    <div class="klavye" id="klavye"></div>
  </section>'''
js = "const CEVAPLAR=" + json.dumps(CEV, ensure_ascii=False, separators=(",", ":")) + ";\n" + QDUZEN_JS + r"""
let ist=depo("ist")||{oynanan:0,kazanilan:0,seri:0,enIyi:0,dagilim:[0,0,0,0,0,0]};
let hedef="", tahminler=[], yazilan="", bitti=false, durum={};
function istYaz(){ $("oynanan").textContent=ist.oynanan; $("oran").textContent=ist.oynanan?Math.round(100*ist.kazanilan/ist.oynanan):0; $("seri").textContent=ist.seri; $("enIyi").textContent=ist.enIyi; }
function siradanCevap(){ const g=new Set(depo("g")||[]); let a=CEVAPLAR.filter(w=>!g.has(w)); if(!a.length){g.clear();a=CEVAPLAR.slice();} const w=a[Math.floor(Math.random()*a.length)]; g.add(w); depo("g",[...g]); return w; }
function yeni(){ hedef=siradanCevap(); tahminler=[]; yazilan=""; bitti=false; durum={}; $("sonuc").classList.remove("goster"); ciz(); klavye(); istYaz(); }
function renkler(t){ const r=Array(5).fill("g"), kalan={}; for(let i=0;i<5;i++){ if(t[i]===hedef[i]) r[i]="y"; else kalan[hedef[i]]=(kalan[hedef[i]]||0)+1; }
  for(let i=0;i<5;i++){ if(r[i]!=="y" && kalan[t[i]]>0){ r[i]="s"; kalan[t[i]]--; } } return r; }
function ciz(){
  let h=""; for(let s=0;s<6;s++){ const t=tahminler[s]; const w = t ? t : (s===tahminler.length ? yazilan : ""); const r = t ? renkler(t) : null;
    const aktif = !bitti && s===tahminler.length;
    const ek = aktif ? `<button type="button" class="onay ${w.length===5?"hazir":""}" ${w.length<5?"disabled":""} aria-label="Tahmini onayla">ONAYLA<br>✓</button>` : "<span></span>";
    h+=`<div class="satir" id="s${s}">`+[0,1,2,3,4].map(i=>`<div class="kutu ${r?r[i]:(w[i]?"dolu":"")}">${w[i]||""}</div>`).join("")+ek+"</div>"; }
  $("izgara").innerHTML=h;
  const ob=$("izgara").querySelector(".onay");
  if(ob){ const tut=e=>e.preventDefault(); ob.addEventListener("pointerdown",tut); ob.addEventListener("mousedown",tut); ob.addEventListener("touchstart",tut,{passive:false});
    ob.addEventListener("touchend",e=>{ e.preventDefault(); e.stopPropagation(); onayla(); }); ob.onclick=e=>{ e.stopPropagation(); onayla(); }; }
}
function klavye(){
  const sira=QDUZEN.map((r,ri)=>{ let b=[...r].map(c=>ALFABE.includes(c)?`<button data-h="${c}" class="${durum[c]||""}">${c}</button>`:`<button class="yok" disabled aria-hidden="true">${c}</button>`).join("");
    if(ri===2) b=b+`<button class="genis" data-h="SIL" aria-label="Sil">⌫</button>`; return `<div class="sira">${b}</div>`; }).join("");
  $("klavye").innerHTML=sira; $("klavye").querySelectorAll("button[data-h]").forEach(b=>b.onclick=()=>tus(b.dataset.h));
}
function tus(h){
  if(bitti){ if(h==="ENTER") yeni(); else durumYaz("Oyun bitti — Yeni kelime'ye bas"); return; }
  if(h==="SIL"){ yazilan=yazilan.slice(0,-1); ciz(); return; }
  if(h==="ENTER"){ gonder(); return; }
  if(yazilan.length<5 && ALFABE.includes(h)){ yazilan+=h; ciz(); }
}
function durumYaz(m){ const d=$("durumYazi"); d.textContent=m||""; clearTimeout(durumYaz.z); if(m) durumYaz.z=setTimeout(()=>d.textContent="",2500); }
window.addEventListener("error",e=>{ durumYaz("Hata: "+(e.message||"bilinmeyen")+" — sayfayı yenileyin"); });
function salla(m){ durumYaz(m); const s=$("s"+tahminler.length); if(s){ s.classList.add("salla"); setTimeout(()=>s.classList.remove("salla"),400); } }
function gonder(){
  if(yazilan.length<5) return salla("5 harf girmelisin");
  tahminler.push(yazilan); const r=renkler(yazilan); const oncelik={y:3,s:2,g:1};
  [...yazilan].forEach((c,i)=>{ if(!durum[c]||oncelik[r[i]]>oncelik[durum[c]]) durum[c]=r[i]; });
  yazilan=""; ciz(); klavye();
  if(tahminler[tahminler.length-1]===hedef) return bitir(true);
  if(tahminler.length===6) bitir(false);
}
function bitir(ok){
  bitti=true; ist.oynanan++;
  if(ok){ ist.kazanilan++; ist.seri++; ist.enIyi=Math.max(ist.enIyi,ist.seri); ist.dagilim[tahminler.length-1]++; $("sonucBaslik").textContent=["Dahi! 🤯","Harika! 🎉","Süper! ⭐","Güzel! 👏","Az kalsın! 😅","Son anda! 😮‍💨"][tahminler.length-1]; $("sonucMetin").textContent=`${tahminler.length}/6 denemede buldun · Seri: ${ist.seri}`; }
  else { ist.seri=0; $("sonucBaslik").textContent="Bu sefer olmadı 😕"; $("sonucMetin").textContent="Kelime: "+hedef; }
  depo("ist",ist); istYaz(); $("sonuc").classList.add("goster"); $("sonraki").focus({preventScroll:true});
}
function izgaraMetni(){ return tahminler.map(t=>renkler(t).map(c=>c==="y"?"🟩":c==="s"?"🟨":"⬜").join("")).join("\n"); }
$("sonraki").onclick=yeni;

$("paylasAc").onclick=()=>{ const ok=tahminler[tahminler.length-1]===hedef; P.ac({baslik:["5 HARFLİ","KELİME"], alt:(ok?tahminler.length:"X")+"/6 deneme",
  cizim:(g,y)=>{ const k=56, b=8, x0=540-(5*k+4*b)/2; tahminler.forEach((t,s)=>renkler(t).forEach((c,i)=>{ g.fillStyle=c==="y"?"#1f8a4c":c==="s"?"#c99a06":"rgba(255,255,255,.35)"; g.beginPath(); g.roundRect(x0+i*(k+b), y+s*(k+b), k, k, 10); g.fill(); })); },
  kutular:[[ist.oynanan,"Oynanan"],["%"+(ist.oynanan?Math.round(100*ist.kazanilan/ist.oynanan):0),"Kazanma"],[ist.enIyi,"En iyi seri"]], davet:"Sen kaç denemede bulursun?",
  metin:`7yirmi4 5 Harfli Kelime ${ok?tahminler.length:"X"}/6\n${izgaraMetni()}\n${SITE}`}); };
const gz=$("gizli");
let klavyeAcik=false;
gz.addEventListener("focus",()=>klavyeAcik=true); gz.addEventListener("blur",()=>{ setTimeout(()=>{ if(document.activeElement!==gz) klavyeAcik=false; },50); });
function odakla(){ try{ gz.focus({preventScroll:true}); }catch(e){} }
function onayla(){ const acik = klavyeAcik || document.activeElement===gz; tus("ENTER"); if(acik && !bitti) odakla(); }
$("izgara").addEventListener("click",odakla);
$("klavye").addEventListener("mousedown",e=>{ if(document.activeElement===gz) e.preventDefault(); });
gz.addEventListener("input",()=>{ const v=gz.value; if(v.length===0) tus("SIL"); else [...v.replace(/^ /,"")].forEach(c=>{ const h=tr(c); if(h.trim()) tus(h); }); gz.value=" "; });
document.addEventListener("keydown",e=>{ if(P.acik()||e.ctrlKey||e.metaKey||e.altKey) return;
  if(e.target===gz && e.key!=="Enter") return;
  if(e.key==="Enter"){ e.preventDefault(); if(bitti) yeni(); else tus("ENTER"); return; } if(e.key==="Backspace"){ e.preventDefault(); tus("SIL"); return; }
  const h=tr(e.key); if(h.length===1) tus(h); });
yeni();
if(!location.hash && $("oyunKart").getBoundingClientRect().bottom > innerHeight) setTimeout(()=>{ try{ const hd=document.querySelector("header"); const ust=(hd&&getComputedStyle(hd).position.match(/sticky|fixed/))?hd.offsetHeight:0; scrollTo(0,$("oyunKart").getBoundingClientRect().top+scrollY-ust-6); }catch(e){} },150);
"""
seo = f'''  <h2>5 harfli kelime bulmaca nedir?</h2>
  <p>6 denemede 5 harfli gizli Türkçe kelimeyi bulmaya çalıştığın, Wordle benzeri bir <strong>kelime tahmin oyunu</strong>dur. Her tahminden sonra harfler renklenir ve sana ipucu verir. 7yirmi4 sürümünde kelime sınırı yoktur: bir kelimeyi bitirince hemen yenisine geçebilirsin.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Türkçe Q klavyeyle 5 harfli bir kelime yaz ve satırın sağındaki kırmızı "ONAYLA" düğmesine bas (bilgisayarda Enter da olur).</li><li>Oyun bitince "Yeni kelime" ile sıradaki kelimeye geç.</li><li><strong>Yeşil</strong>: harf kelimede var ve doğru yerde. <strong>Sarı</strong>: harf kelimede var ama başka yerde. <strong>Gri</strong>: harf kelimede yok.</li><li>İpuçlarını kullanarak 6 deneme içinde kelimeyi bul.</li><li>Harfler renklenince bir sonraki tahmini alt satıra yazmaya devam et.</li></ol>
  <h2>Taktikler</h2>
  <ul><li>İlk tahminde farklı ünlüler ve sık ünsüzler içeren kelimeler seç: "KALEM", "DENİZ", "ORMAN" gibi.</li><li>Gri harfleri bir daha kullanma; sarı harfleri farklı konumlarda dene.</li><li>Türkçede aynı harf bir kelimede iki kez geçebilir; bunu unutma.</li></ul>
  <h2>Sonucunu paylaş</h2>
  <p>Oyun bitince renkli kare ızgaranı WhatsApp, X ve Telegram'da metin olarak, Instagram hikayende görsel olarak paylaşabilirsin. Izgara kelimeyi ele vermez.</p>'''
sss = [("Wordle Türkçe gibi mi?", "Evet, aynı mantıkla oynanır: 6 denemede 5 harfli kelimeyi renk ipuçlarıyla bulursun. Farkı, günde tek kelimeyle sınırlı olmamasıdır."),
       ("Kaç kelime var?", f"{len(CEV)} cevap kelimesi bulunur; hepsi çıkmadan aynı kelime tekrar gelmez."),
       ("Ç, Ğ, İ, Ö, Ş, Ü kullanılabiliyor mu?", "Evet, Türkçe Q klavyede tüm Türkçe harfler var."),
       ("İstatistiklerim kayboluyor mu?", "Oynanan oyun, kazanma oranı ve serilerin kendi tarayıcında saklanır.")]
yaz("kelime-bulmaca", sayfa("kelime-bulmaca", "5 Harfli Kelime Bulmaca",
    "5 Harfli Kelime Bulmaca – Türkçe Wordle Benzeri Kelime Oyunu | 7yirmi4",
    f"5 harfli kelime bulmaca: 6 denemede gizli Türkçe kelimeyi bul. Wordle benzeri, sınırsız oyun, Türkçe Q klavye, {len(CEV)} kelime. Ücretsiz, hikayede paylaş.",
    "5 harfli kelime bulmaca, wordle türkçe, kelime tahmin oyunu, 5 harfli kelimeler, türkçe wordle, kelime oyunu, kelimeyi bul",
    "5 Harfli Kelime Bulmaca", "5 harfi yaz, satırın yanındaki ONAYLA düğmesine bas. Renkler sana yol gösterir; 6 denemede kelimeyi bul.", govde, seo, sss, js, "Kelime oyunu"))
