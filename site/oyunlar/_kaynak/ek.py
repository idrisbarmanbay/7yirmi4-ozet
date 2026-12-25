import os, json
from ortak import sayfa

def yaz(slug, s):
    os.makedirs(f"cikti/oyunlar/{slug}", exist_ok=True)
    open(f"cikti/oyunlar/{slug}/index.html", "w", encoding="utf-8").write(s)
    print(slug, len(s))

def seviye(a, b, c):
    return f'''  <div class="seviye" role="group" aria-label="Zorluk seviyesi">
    <button data-s="kolay">Kolay<small>{a}</small></button>
    <button data-s="orta">Orta<small>{b}</small></button>
    <button data-s="zor">Zor<small>{c}</small></button>
  </div>
'''

def skor(*etiketler):
    ids = ["s1", "s2", "s3", "s4"]
    return '  <div class="skor">' + "".join(f'<div><b id="{i}">0</b><span>{e}</span></div>' for i, e in zip(ids, etiketler)) + '</div>\n'

def sonuc(sonraki="Yeni oyun →"):
    return f'''    <div class="sonuc" id="sonuc"><h2 id="sonucBaslik"></h2><p id="sonucMetin"></p>
      <div class="dugmeler"><button class="btn" id="sonraki">{sonraki}</button><button class="btn ikincil" id="paylasAc">Paylaş</button></div></div>
'''

# seviye seçimi ortak JS
SEV_JS = r"""
let ayar = depo("ayar") || {seviye:"orta"};
const SEVAD={kolay:"Kolay",orta:"Orta",zor:"Zor"};
function seviyeKur(cb){ document.querySelectorAll(".seviye button").forEach(b=>{ b.classList.toggle("secili", b.dataset.s===ayar.seviye); b.onclick=()=>{ ayar.seviye=b.dataset.s; depo("ayar",ayar); seviyeKur(cb); cb(); }; }); }
function sonucGoster(b,m){ $("sonucBaslik").textContent=b; $("sonucMetin").textContent=m; $("sonuc").classList.add("goster"); }
function sonucGizle(){ $("sonuc").classList.remove("goster"); }
const sureYaz = s => Math.floor(s/60)+":"+String(s%60).padStart(2,"0");
function siradan(havuz, anahtar, kimlik){
  const g=new Set(depo("g-"+anahtar)||[]); let aday=havuz.filter(x=>!g.has(kimlik(x)));
  if(!aday.length){ g.clear(); aday=havuz.slice(); }
  const sec=aday[Math.floor(Math.random()*aday.length)]; g.add(kimlik(sec)); depo("g-"+anahtar,[...g]); return sec; }
"""

# Quiz tipi (4 şıklı) ortak motor: SORU havuzu -> {s, d, y:[..], a?, k?, img?}
QUIZ_JS = r"""
let kalici = depo("kalici") || {enIyi:0, toplam:0};
let oturum = {puan:0, seri:0, oynanan:0, dogru:0};
function skorYaz(){ $("s1").textContent=oturum.puan; $("s2").textContent=oturum.seri; $("s3").textContent=kalici.enIyi; $("s4").textContent=kalici.toplam; }
let aktif=null, bitti=false, kalan=0, zam=null;
function quizYeni(){
  clearInterval(zam); bitti=false; sonucGizle(); aktif=quizSec(); if($("aciklama")) $("aciklama").classList.remove("goster");
  quizCiz(aktif);
  const sec=karistir([{t:aktif.d,d:1},...aktif.y.map(t=>({t,d:0}))]);
  $("secenek").innerHTML=sec.map((o,i)=>`<button data-d="${o.d}">${o.t}</button>`).join("");
  $("secenek").querySelectorAll("button").forEach(b=>b.onclick=()=>quizCevap(b));
  if(typeof SURE!=="undefined"){ kalan=SURE[ayar.seviye]; sureCiz(); zam=setInterval(()=>{ kalan--; sureCiz(); if(kalan<=0) quizCevap(null); },1000); }
  skorYaz();
}
function sureCiz(){ if(!$("kalan")) return; $("kalan").textContent=Math.max(0,kalan); $("sureCubuk").style.width=(100*Math.max(0,kalan)/SURE[ayar.seviye])+"%"; }
function quizCevap(b){
  if(bitti) return; bitti=true; clearInterval(zam); oturum.oynanan++;
  $("secenek").querySelectorAll("button").forEach(x=>{ x.disabled=true; if(x.dataset.d==="1") x.classList.add("dogru"); });
  const ok=b && b.dataset.d==="1";
  if(ok){ const p=(typeof PUAN!=="undefined"?PUAN[ayar.seviye]:10)+(typeof SURE!=="undefined"?kalan:0); oturum.puan+=p; oturum.seri++; oturum.dogru++; kalici.toplam++; if(oturum.seri>kalici.enIyi) kalici.enIyi=oturum.seri; sonucGoster("Doğru! 🎉", `+${p} puan · Seri: ${oturum.seri}`); }
  else { if(b) b.classList.add("yanlis"); oturum.seri=0; sonucGoster(b?"Yanlış 😕":"Süre doldu ⏰", "Doğru cevap: "+aktif.d); }
  depo("kalici",kalici);
  if(aktif.a && $("aciklama")){ $("aciklama").textContent=aktif.a; $("aciklama").classList.add("goster"); }
  skorYaz(); $("sonraki").focus({preventScroll:true});
}
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"&&bitti){e.preventDefault();quizYeni();return;} const i="abcd".indexOf(e.key.toLowerCase()); if(i>=0&&!bitti){ const b=$("secenek").querySelectorAll("button")[i]; if(b) quizCevap(b);} if(e.key>="1"&&e.key<="4"&&!bitti){ const b=$("secenek").querySelectorAll("button")[+e.key-1]; if(b) quizCevap(b);} });
"""

QUIZ_SKOR = skor("Puan", "Seri", "En iyi seri", "Toplam doğru")

def quiz_govde(ust="", sureli=True, soru_ek=""):
    s = '''  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span>''' + ('<span>Kalan süre: <b id="kalan"></b> sn</span>' if sureli else '<span id="durum"></span>') + '''</div>
''' + ('    <div class="sure"><i id="sureCubuk"></i></div>\n' if sureli else '') + ust + '''    <div class="soru" id="soru"></div>''' + soru_ek + '''
    <div class="secenek" id="secenek"></div>
    <div class="aciklama" id="aciklama"></div>
''' + sonuc("Sonraki →") + '''  </section>'''
    return s
