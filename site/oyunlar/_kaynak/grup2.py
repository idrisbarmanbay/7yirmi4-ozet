import json
from ek import *

SOZLUK_URL = "https://raw.githubusercontent.com/idrisbarmanbay/7yirmi4-ozet/main/oyunlar/sozluk.txt"
YAYGIN = json.load(open("yaygin.json", encoding="utf-8"))
SEED8 = json.load(open("seed8.json", encoding="utf-8"))

# kelimeler.txt -> [{w,i,k}]
KEL = []; kat = None
for l in open("kelimeler.txt", encoding="utf-8"):
    l = l.strip()
    if l.startswith("#"): kat = l[1:]
    elif "|" in l:
        w, ip = l.split("|", 1)
        if " " not in w and "-" not in w: KEL.append({"w": w, "i": ip, "k": kat})
KATS = sorted(set(x["k"] for x in KEL), key=lambda k: (k != "Genel Kültür", k))
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))

SOZLUK_JS = r"""
let SOZ=null;
async function sozlukYukle(){ if(SOZ) return SOZ; try{ const r=await fetch(SOZ_URL); const t=await r.text(); SOZ=new Set(t.split("\n")); }catch(e){ SOZ=new Set(YEDEK_SOZ); } return SOZ; }
const kucuk = s => s.toLocaleLowerCase("tr-TR");
""".replace("SOZ_URL", json.dumps(SOZLUK_URL))

Q_JS = r"""const QDUZEN=["QWERTYUIOPĞÜ","ASDFGHJKLŞİ","ZXCVBNMÖÇ"]; const ALFABE="ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ";
function qKlavye(el, cb, ek){ el.innerHTML=QDUZEN.map((r,ri)=>`<div class="sira">${[...r].map(c=>ALFABE.includes(c)?`<button data-h="${c}">${c}</button>`:`<button class="yok" disabled>${c}</button>`).join("")}${ri===2?'<button class="genis" data-h="SIL">⌫</button>':""}</div>`).join("");
  el.querySelectorAll("button[data-h]").forEach(b=>{ b.addEventListener("mousedown",e=>e.preventDefault()); b.onclick=()=>cb(b.dataset.h); }); }
"""
Q_CSS = """  .klavye{display:flex;flex-direction:column;gap:5px;margin-top:8px}
  .sira{display:flex;justify-content:center;gap:4px}
  .sira button{flex:1 1 0;max-width:44px;min-width:0;padding:13px 0;border:0;border-radius:6px;background:var(--cizgi);color:var(--yazi);font-size:15px;font-weight:800;cursor:pointer;touch-action:manipulation}
  .sira button.genis{max-width:66px;flex:1.5 1 0}.sira button.yok{opacity:.3}
"""

# ======================= KELİME AVI =======================
govde = seviye("8×8 · 6 kelime", "10×10 · 8 kelime", "12×12 · 10 kelime, her yön") + '''  <div class="kategoriler" id="kategoriler"></div>
''' + skor("Süre", "Bulunan", "Tamamlanan", "En iyi süre") + '''  <style>
  .avi{display:grid;width:min(100%,480px);margin:0 auto 10px;background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;overflow:hidden;user-select:none;touch-action:none}
  .avi div{aspect-ratio:1;display:grid;place-items:center;font-weight:800;font-size:clamp(13px,4.4vw,22px);cursor:pointer}
  .avi div.sec{background:rgba(212,18,30,.25)} .avi div.bul{background:rgba(31,138,76,.22);color:var(--yesil)}
  .liste{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:0 0 6px}
  .liste span{padding:4px 10px;border-radius:999px;border:1px solid var(--cizgi);font-weight:700;font-size:13.5px;background:var(--kart)}
  .liste span.bul{text-decoration:line-through;color:var(--soluk);background:rgba(31,138,76,.1)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket"></span><span>Sürükle ya da baş ve son harfe dokun</span></div>
    <div class="avi" id="avi"></div>
    <div class="liste" id="liste"></div>
''' + sonuc("Yeni tablo →") + '''  </section>'''
js = "const KEL=" + J(KEL) + ";const KATS=" + J(KATS) + ";\n" + SEV_JS + r"""
const AY={kolay:[8,6,[[0,1],[1,0]]],orta:[10,8,[[0,1],[1,0],[1,1]]],zor:[12,10,[[0,1],[1,0],[1,1],[-1,1],[0,-1],[-1,0],[-1,-1],[1,-1]]]};
let kat=depo("kat")||"Karışık", N=8, harf=[], kelimeler=[], bulunan=new Set(), bulHucre=new Set(), bas=-1, sec=[], sure=0, zam=null, bitti=false;
let ist=depo("ist")||{tamam:0,enIyi:{}};
function katKur(){ const k=["Karışık",...KATS]; $("kategoriler").innerHTML=k.map(x=>`<button class="${x===kat?"secili":""}" data-k="${x}">${x}</button>`).join("");
  $("kategoriler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ kat=b.dataset.k; depo("kat",kat); katKur(); yeni(); }); }
function yeni(){
  const [n,adet,yon]=AY[ayar.seviye]; N=n; clearInterval(zam); zam=null; sure=0; bitti=false; bulunan=new Set(); bulHucre=new Set(); sec=[]; bas=-1; sonucGizle();
  for(let deneme=0;deneme<30;deneme++){
    harf=Array(N*N).fill(""); kelimeler=[];
    const havuz=karistir(KEL.filter(x=>(kat==="Karışık"||x.k===kat)&&x.w.length>=3&&x.w.length<=N));
    for(const x of havuz){ if(kelimeler.length>=adet) break; if(kelimeler.some(k=>k.w===x.w)) continue; if(yerlestir(x.w,yon)) kelimeler.push(x); }
    if(kelimeler.length>=Math.min(adet,4)) break;
  }
  harf=harf.map(h=>h||ALF[Math.floor(Math.random()*ALF.length)]);
  $("etiket").textContent=kat; $("avi").style.gridTemplateColumns=`repeat(${N},1fr)`; ciz();
}
const ALF="AAABCÇDEEEFGĞHIIİİKKLLMMNNOÖPRRSSŞTTUUÜVYZ";
function yerlestir(w,yon){
  for(let t=0;t<120;t++){ const [dr,dc]=yon[Math.floor(Math.random()*yon.length)]; const r0=Math.floor(Math.random()*N), c0=Math.floor(Math.random()*N);
    const re=r0+dr*(w.length-1), ce=c0+dc*(w.length-1); if(re<0||re>=N||ce<0||ce>=N) continue;
    let ok=true; for(let i=0;i<w.length;i++){ const h=harf[(r0+dr*i)*N+c0+dc*i]; if(h&&h!==w[i]){ ok=false; break; } }
    if(!ok) continue; for(let i=0;i<w.length;i++) harf[(r0+dr*i)*N+c0+dc*i]=w[i]; return true; }
  return false;
}
function skorYaz(){ $("s1").textContent=sureYaz(sure); $("s2").textContent=bulunan.size+"/"+kelimeler.length; $("s3").textContent=ist.tamam; const e=ist.enIyi[ayar.seviye]; $("s4").textContent=e?sureYaz(e):"-"; }
function ciz(){
  $("avi").innerHTML=harf.map((h,i)=>`<div data-i="${i}" class="${bulHucre.has(i)?"bul":""} ${sec.includes(i)?"sec":""}">${h}</div>`).join("");
  $("liste").innerHTML=kelimeler.map(k=>`<span class="${bulunan.has(k.w)?"bul":""}" title="${k.i}">${k.w}</span>`).join(""); skorYaz();
}
function hat(a,b){ const ra=Math.floor(a/N), ca=a%N, rb=Math.floor(b/N), cb=b%N, dr=Math.sign(rb-ra), dc=Math.sign(cb-ca), L=Math.max(Math.abs(rb-ra),Math.abs(cb-ca));
  if(!(ra===rb||ca===cb||Math.abs(rb-ra)===Math.abs(cb-ca))) return [a]; return [...Array(L+1)].map((_,i)=>(ra+dr*i)*N+ca+dc*i); }
function secCiz(){ $("avi").querySelectorAll("div").forEach((d,i)=>d.classList.toggle("sec",sec.includes(i))); }
function bitir(){
  const s=sec.map(i=>harf[i]).join(""), ters=[...s].reverse().join("");
  const k=kelimeler.find(k=>!bulunan.has(k.w)&&(k.w===s||k.w===ters));
  if(k){ bulunan.add(k.w); sec.forEach(i=>bulHucre.add(i)); bildir(k.w+" ✓"); }
  sec=[]; bas=-1; ciz();
  if(bulunan.size===kelimeler.length&&!bitti){ bitti=true; clearInterval(zam); ist.tamam++; const e=ist.enIyi[ayar.seviye]; const rekor=!e||sure<e; if(rekor) ist.enIyi[ayar.seviye]=sure; depo("ist",ist); skorYaz();
    sonucGoster(rekor?"Yeni rekor! 🏆":"Hepsini buldun! 🎉", `${kelimeler.length} kelime ${sureYaz(sure)} sürede bulundu`); }
}
function baslat(){ if(!zam&&!bitti) zam=setInterval(()=>{ if(!bitti){ sure++; skorYaz(); } },1000); }
const hucre=e=>{ const el=document.elementFromPoint(e.clientX,e.clientY); return el&&el.parentElement===$("avi")?+el.dataset.i:-1; };
let surukle=false, hareketti=false;
$("avi").addEventListener("pointerdown",e=>{ const i=hucre(e); if(i<0||bitti) return; baslat(); e.preventDefault();
  if(bas>=0&&!surukle){ sec=hat(bas,i); hareketti=true; bitir(); return; }
  bas=i; sec=[i]; surukle=true; hareketti=false; secCiz(); });
$("avi").addEventListener("pointermove",e=>{ if(!surukle) return; const i=hucre(e); if(i<0) return; if(i!==bas) hareketti=true; sec=hat(bas,i); secCiz(); });
addEventListener("pointerup",()=>{ if(!surukle) return; surukle=false; if(hareketti) bitir(); });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["KELİME","AVI"], alt:SEVAD[ayar.seviye]+" · "+kat, kutular:[[bulunan.size+"/"+kelimeler.length,"Bulunan"],[sureYaz(sure),"Süre"],[ist.tamam,"Tamamlanan"]], davet:"Sen kaç saniyede bulursun?",
  metin:`7yirmi4 Kelime Avı (${SEVAD[ayar.seviye]}) 🔎 ${bulunan.size}/${kelimeler.length} kelime · ${sureYaz(sure)}\nSen de dene 👉 ${SITE}`});
katKur(); seviyeKur(yeni); yeni();
"""
seo = f'''  <h2>Kelime avı oyunu nedir?</h2>
  <p>Kelime avı (kelime bulmaca, word search), harf tablosuna gizlenmiş kelimeleri bulduğun klasik bir bulmacadır. 7yirmi4 sürümünde genel kültür, spor, coğrafya, bilim ve daha birçok kategoriden {len(KEL)} Türkçe kelime vardır; her tablo yeniden üretilir, oyun sınırsızdır.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviye ve kategori seç.</li><li>Bulduğun kelimenin ilk harfinden son harfine parmağını ya da fareni sürükle. İstersen önce ilk harfe, sonra son harfe dokunabilirsin.</li><li>Doğru kelime yeşile boyanır ve listede üstü çizilir. Tüm kelimeleri bulduğunda tablo tamamlanır.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Kolay:</strong> 8×8 tablo, kelimeler soldan sağa ve yukarıdan aşağı.</li><li><strong>Orta:</strong> 10×10 tablo, çapraz kelimeler de var.</li><li><strong>Zor:</strong> 12×12 tablo, kelimeler sekiz yönde ve tersten de yazılabilir.</li></ul>'''
sss = [("Kelime avı ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Kelimeler tersten yazılır mı?", "Zor seviyede kelimeler sağdan sola, aşağıdan yukarı ve çapraz da yazılabilir."),
       ("Telefonda nasıl seçerim?", "Parmağını ilk harften son harfe sürükle ya da sırayla ilk ve son harfe dokun.")]
yaz("kelime-avi", sayfa("kelime-avi", "Kelime Avı", "Kelime Avı Oyunu – Online Kelime Bulmaca (Word Search) | 7yirmi4",
    f"Kelime avı oyna: harf tablosunda gizli kelimeleri bul. {len(KEL)} Türkçe kelime, kategoriler, kolay-orta-zor seviye. Ücretsiz, sınırsız online kelime bulmaca.",
    "kelime avı, kelime bulmaca, kelime avı oyunu, word search, harf tablosu, gizli kelime bulma, kelime oyunu",
    "Kelime Avı", "Harf tablosuna gizlenen kelimeleri bul.", govde, seo, sss, js, "Kelime oyunu"))

# ======================= BİR KELİME BİR İŞLEM =======================
govde = seviye("90 sn kelime · 120 sn işlem", "60 sn · 90 sn", "45 sn · 60 sn") + '''  <div class="kategoriler" id="mod"><button data-m="kelime" class="secili">Bir Kelime</button><button data-m="islem">Bir İşlem</button></div>
''' + skor("Puan", "Süre", "En iyi kelime", "En iyi işlem") + '''  <style>
  .harfler{display:grid;grid-template-columns:repeat(9,1fr);gap:5px;margin:6px 0 10px}
  .harfler button,.sayilar button{aspect-ratio:1;border:0;border-radius:10px;background:linear-gradient(#ffd34d,#f2b705);color:#16181d;font-weight:900;font-size:clamp(16px,5.4vw,26px);cursor:pointer;box-shadow:0 3px 0 #b8860b}
  .harfler button:disabled,.sayilar button:disabled{opacity:.25;box-shadow:none}
  .yazilan{min-height:52px;display:flex;justify-content:center;align-items:center;gap:4px;flex-wrap:wrap;font-size:26px;font-weight:900;letter-spacing:4px;border-bottom:3px solid var(--yazi);margin:0 auto 10px;max-width:420px;padding:4px}
  .sayilar{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:6px 0 8px}
  .sayilar button{aspect-ratio:auto;padding:12px 0;font-size:clamp(16px,5vw,24px)}
  .hedef{text-align:center;font-size:44px;font-weight:900;color:var(--vurgu);letter-spacing:2px;margin:0}
  .islemler{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-bottom:8px}
  .islemler button{padding:11px 0;border:0;border-radius:10px;background:var(--yazi);color:var(--zemin);font-size:20px;font-weight:900;cursor:pointer}
  .araclar{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin:4px 0}
  .araclar button{padding:9px 16px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;font-size:14px;cursor:pointer}
  .araclar button.ana{background:var(--vurgu);border-color:var(--vurgu);color:#fff}
  .gecmis{list-style:none;padding:0;margin:6px 0 0;font-size:14px;color:var(--soluk);text-align:center}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket" id="etiket">Bir Kelime</span><span>Kalan: <b id="kalan"></b> sn</span></div>
    <div class="sure"><i id="sureCubuk"></i></div>
    <div id="kelimeAlan">
      <div class="yazilan" id="yazilan"></div>
      <div class="harfler" id="harfler"></div>
      <div class="araclar"><button id="kSil">⌫ Sil</button><button id="kTemiz">Temizle</button><button id="kOnay" class="ana">Onayla ✓</button><button id="kBitir">Bitir</button></div>
      <ul class="gecmis" id="kGecmis"></ul>
    </div>
    <div id="islemAlan" hidden>
      <p class="hedef" id="hedef"></p>
      <div class="yazilan" id="ifade" style="letter-spacing:1px;font-size:22px"></div>
      <p style="text-align:center;margin:-4px 0 8px;font-weight:700" id="ara"></p>
      <div class="sayilar" id="sayilar"></div>
      <div class="islemler" id="islemler"></div>
      <div class="araclar"><button id="iSil">⌫ Sil</button><button id="iTemiz">Temizle</button><button id="iOnay" class="ana">Onayla ✓</button></div>
    </div>
''' + sonuc("Yeni tur →") + '''  </section>'''
js = "const SEED=" + J(SEED8) + ";const YEDEK_SOZ=" + J(YAYGIN) + ";\n" + SEV_JS + SOZLUK_JS + r"""
const SK={kolay:90,orta:60,zor:45}, SI={kolay:120,orta:90,zor:60};
let mod=depo("mod")||"kelime", kalan=0, zam=null, bitti=false, puan=0;
let ist=depo("ist")||{enK:0,enI:0};
// ---- kelime
let harfler=[], secim=[], kelimeler=[], tohum="";
const UNLU="AEIİOÖUÜ";
function kYeni(){ tohum=SEED[Math.floor(Math.random()*SEED.length)]; const h=[...tr(tohum)]; h.push(UNLU[Math.floor(Math.random()*UNLU.length)]); harfler=karistir(h); secim=[]; kelimeler=[]; kCiz(); }
function kCiz(){ $("yazilan").textContent=secim.map(i=>harfler[i]).join("")||"\u00a0";
  $("harfler").innerHTML=harfler.map((h,i)=>`<button data-i="${i}" ${secim.includes(i)||bitti?"disabled":""}>${h}</button>`).join("");
  $("harfler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ secim.push(+b.dataset.i); kCiz(); });
  $("kGecmis").innerHTML=kelimeler.slice().sort((a,b)=>b.length-a.length).map(w=>`<li>${w} · ${w.length} puan</li>`).join(""); }
async function kOnay(){ const w=secim.map(i=>harfler[i]).join(""); if(w.length<3){ bildir("En az 3 harf"); return; }
  const s=await sozlukYukle(); if(!s.has(kucuk(w))){ bildir("Sözlükte yok: "+w); return; }
  if(kelimeler.includes(w)){ bildir("Bu kelimeyi zaten yazdın"); return; }
  kelimeler.push(w); bildir(w+" ✓ "+w.length+" puan"); secim=[]; kCiz(); }
function kBitir(){ const en=kelimeler.reduce((a,w)=>w.length>a.length?w:a,""); puan=en.length; if(puan>ist.enK) ist.enK=puan; depo("ist",ist);
  bitir(en?`En uzun kelimen: ${en} (${puan} puan)`:"Kelime bulamadın", `Bu harflerle yazılabilecek uzun kelimelerden biri: ${tr(tohum)}`); }
// ---- işlem
let sayi=[], kullan=[], ifade=[], hedef=0;
function iYeni(){ sayi=[...Array(5)].map(()=>1+Math.floor(Math.random()*9)); sayi.push([25,50,75,100][Math.floor(Math.random()*4)]); hedef=101+Math.floor(Math.random()*899); ifade=[]; iCiz(); }
function iCiz(){ $("hedef").textContent=hedef; $("ifade").textContent=ifade.map(t=>t.v).join(" ")||"\u00a0";
  const kul=ifade.filter(t=>t.t==="n").map(t=>t.i);
  $("sayilar").innerHTML=sayi.map((n,i)=>`<button data-i="${i}" ${kul.includes(i)||bitti?"disabled":""}>${n}</button>`).join("");
  $("sayilar").querySelectorAll("button").forEach(b=>b.onclick=()=>{ ifade.push({t:"n",v:String(sayi[+b.dataset.i]),i:+b.dataset.i}); iCiz(); });
  $("islemler").innerHTML=["+","−","×","÷","(",")"].map(o=>`<button data-o="${o}">${o}</button>`).join("");
  $("islemler").querySelectorAll("button").forEach(b=>b.onclick=()=>{ ifade.push({t:"o",v:b.dataset.o}); iCiz(); });
  const r=hesapla(); $("ara").textContent= r===null ? "" : (Number.isInteger(r)?"= "+r:"= "+r.toFixed(2)+" (tam sayı olmalı)"); }
function hesapla(){ try{ if(!ifade.length) return null; const s=ifade.map(t=>t.v).join(" ").replace(/−/g,"-").replace(/×/g,"*").replace(/÷/g,"/");
  if(!/^[0-9+\-*/() .]+$/.test(s)) return null; const r=Function('"use strict";return ('+s+')')(); return (typeof r==="number"&&isFinite(r))?r:null; }catch(e){ return null; } }
function coz(){ // en yakın çözüm
  let en={f:1e9,e:""}; const go=(a)=>{ for(const x of a){ const f=Math.abs(x.v-hedef); if(f<en.f){ en={f,e:x.e}; } } if(en.f===0) return;
    for(let i=0;i<a.length;i++) for(let j=0;j<a.length;j++){ if(i===j) continue; const A=a[i], B=a[j], kalan=a.filter((_,k)=>k!==i&&k!==j);
      const c=[]; if(i<j){ c.push({v:A.v+B.v,e:`(${A.e} + ${B.e})`}); c.push({v:A.v*B.v,e:`${A.e} × ${B.e}`}); }
      if(A.v>B.v) c.push({v:A.v-B.v,e:`(${A.e} − ${B.e})`}); if(B.v>1&&A.v%B.v===0) c.push({v:A.v/B.v,e:`${A.e} ÷ ${B.e}`});
      for(const x of c){ go([...kalan,x]); if(en.f===0) return; } } };
  go(sayi.map(n=>({v:n,e:String(n)}))); return en; }
function iOnay(){ const r=hesapla(); if(r===null||!Number.isInteger(r)||r<=0){ bildir("Geçerli bir işlem yaz (sonuç pozitif tam sayı)"); return; }
  const f=Math.abs(r-hedef); puan=f===0?10:f<=5?7:f<=10?5:f<=25?2:0; if(puan>ist.enI) ist.enI=puan; depo("ist",ist);
  const en=coz(); bitir(f===0?`Tam isabet! ${r} 🎯 (10 puan)`:`Sonucun ${r}, hedefe ${f} uzak (${puan} puan)`, en.f===0?`Bir çözüm: ${en.e.replace(/^\((.*)\)$/,"$1")} = ${hedef}`:`En yakın: ${en.e} = ${hedef+(en.f)} ya da ${hedef-en.f}`); }
// ---- ortak
function bitir(b,m){ if(bitti) return; bitti=true; clearInterval(zam); mod==="kelime"?kCiz():iCiz(); skorYaz(); sonucGoster(b,m); }
function skorYaz(){ $("s1").textContent=puan; $("s2").textContent=Math.max(0,kalan); $("s3").textContent=ist.enK; $("s4").textContent=ist.enI; }
function yeni(){ clearInterval(zam); bitti=false; puan=0; sonucGizle();
  $("kelimeAlan").hidden=mod!=="kelime"; $("islemAlan").hidden=mod!=="islem"; $("etiket").textContent=mod==="kelime"?"Bir Kelime":"Bir İşlem";
  document.querySelectorAll("#mod button").forEach(b=>b.classList.toggle("secili",b.dataset.m===mod));
  const T=(mod==="kelime"?SK:SI)[ayar.seviye]; kalan=T; mod==="kelime"?kYeni():iYeni();
  const cz=()=>{ $("kalan").textContent=Math.max(0,kalan); $("sureCubuk").style.width=(100*Math.max(0,kalan)/T)+"%"; skorYaz(); }; cz();
  zam=setInterval(()=>{ kalan--; cz(); if(kalan<=0){ if(mod==="kelime") kBitir(); else { const r=hesapla(); if(r!==null&&Number.isInteger(r)&&r>0) iOnay(); else { const en=coz(); bitir("Süre doldu ⏰", en.f===0?`Bir çözüm: ${en.e.replace(/^\((.*)\)$/,"$1")} = ${hedef}`:"" ); } } } },1000);
  if(mod==="kelime") sozlukYukle(); }
document.querySelectorAll("#mod button").forEach(b=>b.onclick=()=>{ mod=b.dataset.m; depo("mod",mod); yeni(); });
$("kSil").onclick=()=>{ secim.pop(); kCiz(); }; $("kTemiz").onclick=()=>{ secim=[]; kCiz(); }; $("kOnay").onclick=kOnay; $("kBitir").onclick=kBitir;
$("iSil").onclick=()=>{ ifade.pop(); iCiz(); }; $("iTemiz").onclick=()=>{ ifade=[]; iCiz(); }; $("iOnay").onclick=iOnay;
document.addEventListener("keydown",e=>{ if(P.acik()||bitti) return; if(mod==="kelime"){ if(e.key==="Enter"){ e.preventDefault(); kOnay(); return; } if(e.key==="Backspace"){ secim.pop(); kCiz(); return; }
  const h=tr(e.key); if(h.length===1){ const i=harfler.findIndex((x,k)=>x===h&&!secim.includes(k)); if(i>=0){ secim.push(i); kCiz(); } } } });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["BİR KELİME","BİR İŞLEM"], alt:(mod==="kelime"?"Bir Kelime":"Bir İşlem")+" · "+SEVAD[ayar.seviye], kutular:[[puan,"Puan"],[ist.enK,"En iyi kelime"],[ist.enI,"En iyi işlem"]], davet:"Sen kaç puan alırsın?",
  metin:`7yirmi4 Bir Kelime Bir İşlem 🔤🔢 ${mod==="kelime"?"Bir Kelime":"Bir İşlem"} turunda ${puan} puan aldım!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Bir Kelime Bir İşlem online</h2>
  <p>Televizyonun efsane yarışmasından tanıdığın Bir Kelime Bir İşlem'i tarayıcında ücretsiz oyna. İki bölüm var: <strong>Bir Kelime</strong>'de verilen 9 harften en uzun anlamlı Türkçe kelimeyi kurarsın; <strong>Bir İşlem</strong>'de 6 sayıyı dört işlemle kullanarak üç basamaklı hedef sayıya ulaşmaya çalışırsın.</p>
  <h2>Bir Kelime nasıl oynanır?</h2>
  <ol><li>Harflere sırayla dokun ya da klavyeden yaz; her harf bir kez kullanılabilir.</li><li>"Onayla" ile kelimeyi gönder; kelime Türkçe sözlükte varsa listene eklenir.</li><li>Süre bitene kadar istediğin kadar kelime dene. En uzun kelimen puanındır (her harf 1 puan).</li></ol>
  <h2>Bir İşlem nasıl oynanır?</h2>
  <ol><li>Ekranda hedef sayı ve 6 sayı görünür: beş tek basamaklı sayı ve 25, 50, 75 ya da 100'den biri.</li><li>Sayılara ve işlem tuşlarına (+ − × ÷ ve parantez) dokunarak işlemini kur; her sayıyı en fazla bir kez kullanabilirsin.</li><li>Onayla'ya bas. Tam isabet 10, 5 farka kadar 7, 10 farka kadar 5, 25 farka kadar 2 puan.</li><li>Tur sonunda bilgisayarın bulduğu bir çözüm gösterilir.</li></ol>'''
sss = [("Bir Kelime Bir İşlem ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Kelimeler hangi sözlükten kontrol ediliyor?", "Türkçe kelime listesi ve sık kullanılan çekimli biçimlerden oluşan yaklaşık 85 bin kelimelik bir sözlükten."),
       ("İşlemde ara sonuçlar kesirli olabilir mi?", "Sonucun pozitif tam sayı olması gerekir; bilgisayarın çözümü yalnızca tam sayılı ara sonuçlar kullanır.")]
yaz("bir-kelime-bir-islem", sayfa("bir-kelime-bir-islem", "Bir Kelime Bir İşlem", "Bir Kelime Bir İşlem Oyna – Online Ücretsiz | 7yirmi4",
    "Bir Kelime Bir İşlem online oyna: 9 harften en uzun kelimeyi kur, 6 sayıyla hedef sayıyı tuttur. Süreli, 3 seviye, çözüm gösterimi. Ücretsiz ve sınırsız.",
    "bir kelime bir işlem, bir kelime bir işlem oyna, kelime türetme, sayı bulma oyunu, işlem oyunu, kelime oyunu",
    "Bir Kelime Bir İşlem", "Harflerden en uzun kelimeyi kur, sayılarla hedefe ulaş.", govde, seo, sss, js, "Kelime ve sayı oyunu"))

# ======================= MİNİ BULMACA =======================
govde = seviye("5 kelime", "7 kelime", "9 kelime") + skor("Süre", "Çözülen", "Harf ipucu", "En iyi süre") + '''  <style>
  .cng{display:grid;gap:2px;margin:0 auto 10px;width:min(100%,440px);user-select:none}
  .cng div{aspect-ratio:1;position:relative;display:grid;place-items:center;font-weight:900;font-size:clamp(15px,5vw,24px);border-radius:4px}
  .cng div.h{background:var(--kart);border:1.5px solid var(--yazi);cursor:pointer}
  .cng div.h.aktif{background:rgba(212,18,30,.12)} .cng div.h.sec{background:rgba(212,18,30,.32)}
  .cng div.h.yanlis{color:var(--vurgu)} .cng div.h.acik{color:var(--yesil)}
  .cng div.h.yesilK{background:#1f8a4c;border-color:#1f8a4c;color:#fff} .cng div.h.kirmiziK{background:#d4121e;border-color:#d4121e;color:#fff}
  .cng div.h.yesilK sup,.cng div.h.kirmiziK sup{color:rgba(255,255,255,.85)}
  .cng div.h.sec{outline:3px solid var(--yazi);outline-offset:-3px}
  .cng div sup{position:absolute;top:1px;left:3px;font-size:clamp(8px,2.2vw,11px);font-weight:700;color:var(--soluk)}
  .ipuclari{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:14px}
  .ipuclari h3{font-size:14px;margin:0 0 4px;text-transform:uppercase;color:var(--soluk)} .ipuclari ol{margin:0;padding-left:0;list-style:none}
  .ipuclari li{padding:3px 6px;border-radius:6px;cursor:pointer} .ipuclari li.aktif{background:rgba(212,18,30,.12);font-weight:700} .ipuclari li.tamam{color:var(--soluk);text-decoration:line-through}
  .simdiki{background:var(--yazi);color:var(--zemin);border-radius:10px;padding:8px 12px;font-weight:700;font-size:14.5px;margin-bottom:8px;min-height:38px}
  .araclar{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin:8px 0 0}
  .araclar button{padding:8px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;font-size:14px;cursor:pointer}
  @media(max-width:560px){.ipuclari{grid-template-columns:1fr}}
''' + Q_CSS + '''  </style>
  <section class="kart" aria-live="polite">
    <div class="simdiki" id="simdiki"></div>
    <div class="cng" id="cng"></div>
    <div class="klavye" id="klavye"></div>
    <div class="araclar"><button id="kontrol">✓ Kontrol et</button><button id="harfAc">💡 Harf aç</button><button id="kelimeAc">Kelimeyi aç</button><button id="yeniB">↻ Yeni</button></div>
''' + sonuc("Yeni bulmaca →") + '''    <div class="ipuclari" style="margin-top:12px"><div><h3>Soldan sağa</h3><ol id="yatay"></ol></div><div><h3>Yukarıdan aşağı</h3><ol id="dikey"></ol></div></div>
  </section>'''
js = "const KEL=" + J([x for x in KEL if 3 <= len(x["w"]) <= 8]) + ";\n" + SEV_JS + Q_JS + r"""
const ADET={kolay:5,orta:7,zor:9};
let G=13, izgara={}, yerler=[], R0=0,C0=0,R=0,C=0, giris={}, secili=null, yon="y", sure=0, zam=null, bitti=false, ipucu=0, acilan=new Set();
let ist=depo("ist")||{cozulen:0,enIyi:{}};
const key=(r,c)=>r+","+c;
function uygunMu(w,r,c,dy){ // dy: true=dikey
  const dr=dy?1:0, dc=dy?0:1; let kesisme=0;
  const once=key(r-dr,c-dc), sonra=key(r+dr*w.length,c+dc*w.length); if(izgara[once]||izgara[sonra]) return -1;
  for(let i=0;i<w.length;i++){ const rr=r+dr*i, cc=c+dc*i, k=key(rr,cc), v=izgara[k];
    if(rr<0||cc<0||rr>=G||cc>=G) return -1;
    if(v){ if(v!==w[i]) return -1; kesisme++; continue; }
    const y1=dy?key(rr,cc-1):key(rr-1,cc), y2=dy?key(rr,cc+1):key(rr+1,cc); if(izgara[y1]||izgara[y2]) return -1; }
  return kesisme; }
function koy(x,r,c,dy){ for(let i=0;i<x.w.length;i++) izgara[key(r+(dy?i:0),c+(dy?0:i))]=x.w[i]; yerler.push({...x,r,c,dy}); }
function uret(){
  for(let deneme=0;deneme<40;deneme++){
    izgara={}; yerler=[]; const havuz=karistir(KEL); const ilk=havuz.find(x=>x.w.length>=6)||havuz[0];
    koy(ilk,6,Math.floor((G-ilk.w.length)/2),false);
    for(const x of havuz){ if(yerler.length>=ADET[ayar.seviye]) break; if(yerler.some(y=>y.w===x.w)) continue;
      let enIyi=null; for(let r=0;r<G;r++) for(let c=0;c<G;c++) for(const dy of [true,false]){ const k=uygunMu(x.w,r,c,dy); if(k>0&&(!enIyi||k>enIyi.k||(k===enIyi.k&&Math.random()<.3))) enIyi={r,c,dy,k}; }
      if(enIyi) koy(x,enIyi.r,enIyi.c,enIyi.dy); }
    if(yerler.length>=ADET[ayar.seviye]) break; }
  const ks=Object.keys(izgara).map(k=>k.split(",").map(Number)); R0=Math.min(...ks.map(k=>k[0])); C0=Math.min(...ks.map(k=>k[1])); R=Math.max(...ks.map(k=>k[0]))-R0+1; C=Math.max(...ks.map(k=>k[1]))-C0+1;
  // numaralandır
  const bas={}; let no=0; for(let r=0;r<R;r++) for(let c=0;c<C;c++){ const ys=yerler.filter(y=>y.r-R0===r&&y.c-C0===c); if(ys.length){ no++; bas[key(r,c)]=no; ys.forEach(y=>y.no=no); } }
  yerler.forEach(y=>{ y.r-=R0; y.c-=C0; }); const yeni={}; for(const k in izgara){ const [r,c]=k.split(",").map(Number); yeni[key(r-R0,c-C0)]=izgara[k]; } izgara=yeni; return bas; }
let BAS={};
function yeni(){ clearInterval(zam); zam=null; sure=0; bitti=false; ipucu=0; acilan=new Set(); giris={}; sonucGizle(); BAS=uret(); const y0=yerler.slice().sort((a,b)=>a.no-b.no)[0]; secili=[y0.r,y0.c]; yon=y0.dy?"d":"y"; ciz(); }
function aktifKelime(){ if(!secili) return null; const [r,c]=secili; const ad=yerler.filter(y=>y.dy?(y.c===c&&r>=y.r&&r<y.r+y.w.length):(y.r===r&&c>=y.c&&c<y.c+y.w.length));
  return ad.find(y=>(y.dy?"d":"y")===yon)||ad[0]; }
function hucreler(y){ return [...y.w].map((_,i)=>[y.r+(y.dy?i:0),y.c+(y.dy?0:i)]); }
function skorYaz(){ $("s1").textContent=sureYaz(sure); $("s2").textContent=ist.cozulen; $("s3").textContent=ipucu; const e=ist.enIyi[ayar.seviye]; $("s4").textContent=e?sureYaz(e):"-"; }
function ciz(){
  const ak=aktifKelime(); if(ak) yon=ak.dy?"d":"y"; const akH=ak?hucreler(ak).map(h=>key(...h)):[];
  $("cng").style.gridTemplateColumns=`repeat(${C},1fr)`; $("cng").style.width=`min(100%,${Math.max(C*44,240)}px)`;
  const yes=new Set(), kir=new Set();
  yerler.forEach(y=>{ const hs=hucreler(y).map(x=>key(...x)); if(!hs.every(k=>giris[k])) return; const ok=hs.every(k=>giris[k]===izgara[k]); hs.forEach(k=>(ok?yes:kir).add(k)); });
  let h=""; for(let r=0;r<R;r++) for(let c=0;c<C;c++){ const k=key(r,c); if(!izgara[k]){ h+="<div></div>"; continue; }
    const kl=["h"]; if(akH.includes(k)) kl.push("aktif"); if(secili&&secili[0]===r&&secili[1]===c) kl.push("sec"); if(acilan.has(k)) kl.push("acik"); if(giris[k+"_y"]) kl.push("yanlis");
    if(kir.has(k)&&!(yes.has(k)&&giris[k]===izgara[k])) kl.push("kirmiziK"); else if(yes.has(k)) kl.push("yesilK");
    h+=`<div class="${kl.join(" ")}" data-k="${k}">${BAS[k]?`<sup>${BAS[k]}</sup>`:""}${giris[k]||""}</div>`; }
  $("cng").innerHTML=h; $("cng").querySelectorAll(".h").forEach(d=>d.onclick=()=>{ const [r,c]=d.dataset.k.split(",").map(Number); if(secili&&secili[0]===r&&secili[1]===c) yon=yon==="y"?"d":"y"; secili=[r,c]; const a=aktifKelime(); if(a&&(a.dy?"d":"y")!==yon){ const b=yerler.find(y=>y!==a&&hucreler(y).some(x=>x[0]===r&&x[1]===c)); if(!b) yon=a.dy?"d":"y"; } ciz(); });
  const li=(dy)=>yerler.filter(y=>y.dy===dy).sort((a,b)=>a.no-b.no).map(y=>`<li data-n="${y.no}" data-d="${dy?1:0}" class="${y===ak?"aktif":""} ${hucreler(y).every(x=>giris[key(...x)]===izgara[key(...x)])?"tamam":""}"><b>${y.no}.</b> ${y.i} (${y.w.length})</li>`).join("");
  $("yatay").innerHTML=li(false); $("dikey").innerHTML=li(true);
  document.querySelectorAll(".ipuclari li").forEach(l=>l.onclick=()=>{ const y=yerler.find(v=>v.no===+l.dataset.n&&v.dy===(l.dataset.d==="1")); yon=y.dy?"d":"y"; const bos=hucreler(y).find(x=>!giris[key(...x)])||hucreler(y)[0]; secili=bos; ciz(); });
  $("simdiki").textContent=ak?`${ak.no} ${ak.dy?"↓":"→"} ${ak.i} (${ak.w.length} harf)`:""; skorYaz(); }
function ilerle(adim){ const ak=aktifKelime(); if(!ak) return; const hs=hucreler(ak); const i=hs.findIndex(x=>x[0]===secili[0]&&x[1]===secili[1]); const j=i+adim; if(j>=0&&j<hs.length) secili=hs[j]; }
function tus(h){
  if(bitti||!secili) return; if(!zam) zam=setInterval(()=>{ if(!bitti){ sure++; skorYaz(); } },1000);
  const k=key(...secili);
  if(h==="SIL"){ if(giris[k]&&!acilan.has(k)){ delete giris[k]; delete giris[k+"_y"]; } else { ilerle(-1); const k2=key(...secili); if(!acilan.has(k2)){ delete giris[k2]; delete giris[k2+"_y"]; } } ciz(); return; }
  if(!acilan.has(k)){ giris[k]=h; delete giris[k+"_y"]; } ilerle(1); ciz(); kontrolBitis(); }
function kontrolBitis(){ if(Object.keys(izgara).every(k=>giris[k]===izgara[k])){ bitti=true; clearInterval(zam); ist.cozulen++; const e=ist.enIyi[ayar.seviye]; const rekor=(!e||sure<e)&&ipucu===0; if(rekor) ist.enIyi[ayar.seviye]=sure; depo("ist",ist); ciz();
  sonucGoster(rekor?"Yeni rekor! 🏆":"Bulmaca çözüldü! 🎉", `${yerler.length} kelime · ${sureYaz(sure)} · ${ipucu} ipucu`); } }
$("kontrol").onclick=()=>{ let y=0; for(const k in izgara){ if(giris[k]&&giris[k]!==izgara[k]){ giris[k+"_y"]=1; y++; } } ciz(); bildir(y?y+" yanlış harf":"Şimdilik hata yok"); };
$("harfAc").onclick=()=>{ if(bitti||!secili) return; const k=key(...secili); giris[k]=izgara[k]; delete giris[k+"_y"]; acilan.add(k); ipucu++; ilerle(1); ciz(); kontrolBitis(); };
$("kelimeAc").onclick=()=>{ const ak=aktifKelime(); if(bitti||!ak) return; hucreler(ak).forEach(x=>{ const k=key(...x); if(giris[k]!==izgara[k]){ giris[k]=izgara[k]; acilan.add(k); ipucu++; } delete giris[k+"_y"]; }); ciz(); kontrolBitis(); };
$("yeniB").onclick=yeni; $("sonraki").onclick=yeni;
qKlavye($("klavye"), tus);
document.addEventListener("keydown",e=>{ if(P.acik()||e.ctrlKey||e.metaKey||e.altKey) return; if(e.key==="Backspace"){ e.preventDefault(); tus("SIL"); return; }
  const m={ArrowRight:[0,1],ArrowLeft:[0,-1],ArrowDown:[1,0],ArrowUp:[-1,0]}[e.key]; if(m&&secili){ e.preventDefault(); const r=secili[0]+m[0], c=secili[1]+m[1]; if(izgara[key(r,c)]){ secili=[r,c]; yon=m[0]?"d":"y"; ciz(); } return; }
  const h=tr(e.key); if(h.length===1&&ALFABE.includes(h)) tus(h); });
$("paylasAc").onclick=()=>P.ac({baslik:["MİNİ","BULMACA"], alt:SEVAD[ayar.seviye]+" · "+yerler.length+" kelime", kutular:[[bitti?sureYaz(sure):"-","Süre"],[ipucu,"İpucu"],[ist.cozulen,"Çözülen"]], davet:"Sen kaç dakikada çözersin?",
  metin:`7yirmi4 Mini Bulmaca ✏️ ${bitti?sureYaz(sure)+" sürede çözdüm":"çözüyorum"} (${ipucu} ipucu)\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = f'''  <h2>Mini bulmaca (çengel bulmaca) online</h2>
  <p>Gazetelerin vazgeçilmezi çengel bulmacanın kısa ve hızlı sürümü. Her bulmaca, {len([x for x in KEL if 3 <= len(x["w"]) <= 8])} kelimelik ipucu havuzundan yeniden oluşturulur; genel kültür, spor, coğrafya, bilim ve günlük hayattan sorular gelir. Birkaç dakikada çözülür, sınırsızdır.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Bir kelimenin tüm harflerini doldurduğunda kelime doğruysa yeşile, yanlışsa kırmızıya döner.</li><li>Bir kareye dokun; üstteki siyah kutuda o kelimenin ipucu görünür. Aynı kareye tekrar dokunmak yönü (soldan sağa / yukarıdan aşağı) değiştirir.</li><li>Ekrandaki Türkçe Q klavyeyle ya da bilgisayar klavyesiyle harfleri yaz.</li><li>"Kontrol et" yanlış harfleri kırmızı gösterir; "Harf aç" ve "Kelimeyi aç" ipucu verir.</li><li>Tüm kareler doğru dolduğunda bulmaca çözülür.</li></ol>
  <h2>Çengel bulmaca ipuçları</h2>
  <ul><li>Önce emin olduğun kısa kelimelerle başla; kesişen harfler uzun kelimeleri kolaylaştırır.</li><li>İpucundaki harf sayısına dikkat et.</li><li>Rekor süre için ipucu kullanmadan çözmen gerekir.</li></ul>'''
sss = [("Mini bulmaca ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Her seferinde farklı bulmaca mı geliyor?", "Evet, bulmaca her yeni oyunda kelime havuzundan yeniden oluşturulur."),
       ("Telefonda nasıl yazarım?", "Ekrandaki Türkçe Q klavyeyi kullan; Ç, Ğ, İ, Ö, Ş, Ü harflerinin hepsi var.")]
yaz("mini-bulmaca", sayfa("mini-bulmaca", "Mini Bulmaca", "Mini Bulmaca – Online Çengel Bulmaca Çöz | 7yirmi4",
    "Online mini bulmaca: ipuçlarıyla çözülen kısa çengel bulmaca. Her oyunda yeni bulmaca, 3 seviye, harf ve kelime ipucu, Türkçe Q klavye. Ücretsiz ve sınırsız.",
    "mini bulmaca, çengel bulmaca, online bulmaca, bulmaca çöz, kare bulmaca, günlük bulmaca, kelime bulmaca",
    "Mini Bulmaca", "İpuçlarını oku, kareleri doldur.", govde, seo, sss, js, "Bulmaca"))

# ======================= KELİME ZİNCİRİ =======================
govde = seviye("25 sn · en az 3 harf", "15 sn · en az 4 harf", "10 sn · en az 5 harf") + skor("Zincir", "Puan", "En uzun zincir", "Oyun") + '''  <style>
  .zincir{list-style:none;padding:0;margin:0 0 10px;max-height:300px;overflow:auto;display:flex;flex-direction:column;gap:6px}
  .zincir li{padding:8px 12px;border-radius:12px;max-width:80%;font-weight:700;font-size:17px}
  .zincir li.pc{background:var(--zemin);border:1px solid var(--cizgi);align-self:flex-start}
  .zincir li.ben{background:var(--vurgu);color:#fff;align-self:flex-end}
  .zincir li b{font-size:20px;text-decoration:underline}
  .yaz{display:flex;gap:6px}
  .yaz input{flex:1;font-size:18px;padding:12px;border:2px solid var(--cizgi);border-radius:12px;background:var(--kart);color:var(--yazi);text-transform:uppercase;min-width:0}
  .yaz input:focus{outline:none;border-color:var(--vurgu)}
  .ipucuH{text-align:center;font-size:15px;margin:6px 0 8px} .ipucuH b{font-size:24px;color:var(--vurgu)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span class="etiket">Sıra sende</span><span>Kalan: <b id="kalan"></b> sn</span></div>
    <div class="sure"><i id="sureCubuk"></i></div>
    <ul class="zincir" id="zincir"></ul>
    <p class="ipucuH" id="ipucuH"></p>
    <form class="yaz" id="form" autocomplete="off"><input id="girdi" type="text" inputmode="text" autocapitalize="characters" autocorrect="off" spellcheck="false" placeholder="Kelimeni yaz" aria-label="Kelime"><button class="btn" type="submit">Gönder</button></form>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = "const YAYGIN=" + J(YAYGIN) + ";const YEDEK_SOZ=YAYGIN;\n" + SEV_JS + SOZLUK_JS + r"""
const SURE={kolay:25,orta:15,zor:10}, ENAZ={kolay:3,orta:4,zor:5};
let zincir=[], kullanildi=new Set(), kalan=0, zam=null, bitti=false, puan=0;
let ist=depo("ist")||{enUzun:0,oyun:0};
const sonHarf=w=>{ let h=w[w.length-1]; if(h==="ğ") h=w[w.length-2]; return h; };
function skorYaz(){ $("s1").textContent=zincir.filter(z=>z.ben).length; $("s2").textContent=puan; $("s3").textContent=ist.enUzun; $("s4").textContent=ist.oyun; }
function ciz(){ $("zincir").innerHTML=zincir.map(z=>`<li class="${z.ben?"ben":"pc"}">${tr(z.w.slice(0,-1))}<b>${tr(z.w.slice(-1))}</b></li>`).join(""); $("zincir").scrollTop=1e6;
  const s=zincir.length?sonHarf(zincir[zincir.length-1].w):""; $("ipucuH").innerHTML=bitti?"":`<b>${tr(s)}</b> harfiyle başlayan, en az ${ENAZ[ayar.seviye]} harfli bir kelime yaz`; skorYaz(); }
function pcOyna(h){ const ad=karistir(YAYGIN.filter(w=>w[0]===h&&!kullanildi.has(w)&&w.length>=3&&sonHarf(w)!=="ğ"));
  const zorAd=ayar.seviye==="zor"?ad.filter(w=>"ğjfvyz".includes(sonHarf(w))):[]; const w=zorAd[0]||ad[0]; return w; }
function turBasla(){ clearInterval(zam); kalan=SURE[ayar.seviye]; const T=kalan; const cz=()=>{ $("kalan").textContent=kalan; $("sureCubuk").style.width=(100*kalan/T)+"%"; }; cz();
  zam=setInterval(()=>{ kalan--; cz(); if(kalan<=0) bitir("Süre doldu ⏰", "Zincir burada koptu."); },1000); }
function yeni(){ clearInterval(zam); bitti=false; puan=0; zincir=[]; kullanildi=new Set(); sonucGizle(); const ilk=karistir(YAYGIN.filter(w=>w.length>=4&&w.length<=7&&sonHarf(w)!=="ğ"))[0]; zincir.push({w:ilk}); kullanildi.add(ilk); ciz(); turBasla(); $("girdi").value=""; sozlukYukle(); }
async function gonder(){
  if(bitti) return; const w=kucuk($("girdi").value.trim()); if(!w) return; const h=sonHarf(zincir[zincir.length-1].w);
  if(w[0]!==h){ bildir(tr(h)+" harfiyle başlamalı"); return; } if(w.length<ENAZ[ayar.seviye]){ bildir("En az "+ENAZ[ayar.seviye]+" harf"); return; }
  if(kullanildi.has(w)){ bildir("Bu kelime kullanıldı"); return; } const s=await sozlukYukle(); if(!s.has(w)){ bildir("Sözlükte bulunamadı"); return; }
  zincir.push({w,ben:true}); kullanildi.add(w); puan+=w.length+Math.max(0,kalan); $("girdi").value=""; clearInterval(zam); ciz();
  setTimeout(()=>{ const p=pcOyna(sonHarf(w)); if(!p){ bitir("Kazandın! 🏆", "Bilgisayar "+tr(sonHarf(w))+" ile başlayan kelime bulamadı."); return; } zincir.push({w:p}); kullanildi.add(p); ciz(); turBasla(); $("girdi").focus({preventScroll:true}); },500); }
function bitir(b,m){ if(bitti) return; bitti=true; clearInterval(zam); const n=zincir.filter(z=>z.ben).length; ist.oyun++; if(n>ist.enUzun) ist.enUzun=n; depo("ist",ist); ciz(); sonucGoster(b, `${m} Zincirin: ${n} kelime · ${puan} puan`); }
$("form").onsubmit=e=>{ e.preventDefault(); gonder(); };
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["KELİME","ZİNCİRİ"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[zincir.filter(z=>z.ben).length,"Zincir"],[puan,"Puan"],[ist.enUzun,"En uzun"]], davet:"Zinciri sen koparma!",
  metin:`7yirmi4 Kelime Zinciri 🔗 ${zincir.filter(z=>z.ben).length} kelimelik zincir kurdum, ${puan} puan!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Kelime zinciri oyunu</h2>
  <p>Kelime zinciri (kelime türetme, son harf oyunu), bir önceki kelimenin son harfiyle başlayan yeni bir kelime söylediğin klasik Türkçe kelime oyunudur. 7yirmi4 sürümünde bilgisayara karşı oynarsın: sen bir kelime yazarsın, bilgisayar senin kelimenin son harfiyle cevap verir. Süre bitmeden kelime bulamazsan zincir kopar.</p>
  <h2>Kurallar</h2>
  <ol><li>Yeni kelime, önceki kelimenin son harfiyle başlamalı.</li><li>Kelime Türkçe sözlükte bulunmalı ve oyunda daha önce kullanılmamış olmalı.</li><li>Türkçede Ğ ile başlayan kelime olmadığından, Ğ ile biten kelimelerde sondan bir önceki harf geçerlidir.</li><li>Seviyeye göre en az 3, 4 ya da 5 harfli kelime yazmalısın; süre de 25, 15 ya da 10 saniyedir.</li></ol>
  <h2>Puanlama ve taktik</h2>
  <p>Her kelime harf sayısı kadar puan, artı kalan saniye kadar bonus getirir. Bilgisayarı zorlamak için J, F, V, Y, Z gibi az kelimenin başladığı harflerle biten kelimeler seç.</p>'''
sss = [("Kelime zinciri ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Ğ ile biten kelimede ne olur?", "Türkçede Ğ ile başlayan kelime olmadığı için sondan bir önceki harfle devam edilir."),
       ("Bilgisayarı yenmek mümkün mü?", "Evet; bilgisayar senin kelimenin son harfiyle başlayan yeni bir kelime bulamazsa kazanırsın.")]
yaz("kelime-zinciri", sayfa("kelime-zinciri", "Kelime Zinciri", "Kelime Zinciri Oyunu – Son Harfle Kelime Türetme | 7yirmi4",
    "Kelime zinciri oyna: önceki kelimenin son harfiyle başlayan kelimeyi yaz, bilgisayara karşı zinciri koparma. 3 seviye, süreli, Türkçe sözlük kontrolü. Ücretsiz.",
    "kelime zinciri, kelime türetme oyunu, son harf oyunu, kelime oyunu, türkçe kelime oyunu, kelime zinciri oyna",
    "Kelime Zinciri", "Son harfle başlayan kelimeyi bul, zinciri koparma.", govde, seo, sss, js, "Kelime oyunu"))

# ======================= EŞ VE ZIT ANLAMLI =======================
EZ = [l.strip().split("|") for l in open("es_zit.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
EZJ = [{"t": t, "w": w, "c": c} for t, w, c in EZ]
govde = seviye("15 sn", "10 sn", "6 sn") + '''  <div class="kategoriler" id="kategoriler"><button data-k="E">Eş anlamlı</button><button data-k="Z">Zıt anlamlı</button><button data-k="K">Karışık</button></div>
''' + QUIZ_SKOR + quiz_govde()
js = "const EZ=" + J(EZJ) + ";\n" + SEV_JS + QUIZ_JS + r"""
const SURE={kolay:15,orta:10,zor:6}, PUAN={kolay:10,orta:15,zor:25};
let tur=depo("tur")||"K";
function katKur(){ document.querySelectorAll("#kategoriler button").forEach(b=>{ b.classList.toggle("secili",b.dataset.k===tur); b.onclick=()=>{ tur=b.dataset.k; depo("tur",tur); katKur(); quizYeni(); }; }); }
function quizSec(){ const h=EZ.filter(x=>tur==="K"||x.t===tur); const x=siradan(h,"ez"+tur,x=>x.t+x.w);
  const ayni=EZ.filter(y=>y.t===x.t&&y.c!==x.c&&y.w!==x.c&&y.c!==x.w&&!EZ.some(z=>z.w===x.w&&z.c===y.c)); const y=karistir([...new Set(ayni.map(y=>y.c))]).slice(0,3);
  return {s:x.w, d:x.c, y, t:x.t}; }
function quizCiz(a){ $("etiket").textContent=a.t==="E"?"Eş anlamlısı":"Zıt anlamlısı"; $("soru").innerHTML=`<span style="font-size:15px;color:var(--soluk);font-weight:600">${a.t==="E"?"Eş anlamlısı hangisi?":"Zıt anlamlısı hangisi?"}</span><br><span style="font-size:34px">${tr(a.s)}</span>`; }
$("sonraki").onclick=quizYeni;
$("paylasAc").onclick=()=>P.ac({baslik:["EŞ VE ZIT","ANLAMLI"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Türkçen ne kadar güçlü?",
  metin:`7yirmi4 Eş ve Zıt Anlamlı 📚 ${oturum.oynanan} soruda ${oturum.dogru} doğru · En iyi seri ${kalici.enIyi}\nSen de dene 👉 ${SITE}`});
katKur(); seviyeKur(quizYeni); quizYeni();
"""
ne = sum(1 for x in EZJ if x["t"] == "E"); nz = len(EZJ) - ne
seo = f'''  <h2>Eş anlamlı ve zıt anlamlı kelimeler oyunu</h2>
  <p>Türkçe kelime bilgini test eden hızlı bir oyun: ekrana gelen kelimenin eş anlamlısını (anlamdaşını) ya da zıt anlamlısını (karşıt anlamlısını) dört şık arasından seç. Havuzda {ne} eş anlamlı ve {nz} zıt anlamlı kelime çifti var. İlkokul, ortaokul ve LGS Türkçe konularını tekrar etmek için de idealdir.</p>
  <h2>Eş anlamlı kelime nedir?</h2>
  <p>Yazılışları farklı, anlamları aynı ya da çok yakın olan kelimelere eş anlamlı kelime denir. Örnek: siyah – kara, cevap – yanıt, okul – mektep, kent – şehir.</p>
  <h2>Zıt anlamlı kelime nedir?</h2>
  <p>Anlamca birbirinin karşıtı olan kelimelere zıt anlamlı kelime denir. Örnek: büyük – küçük, sıcak – soğuk, gelmek – gitmek, ucuz – pahalı.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Eş anlamlı, zıt anlamlı ya da karışık modu ve seviyeni seç.</li><li>Süre bitmeden doğru şıkka dokun (klavyede 1-4 ya da A-D).</li><li>Doğru cevaplar puanını ve serini artırır.</li></ol>'''
sss = [("Kaç kelime çifti var?", f"{ne} eş anlamlı ve {nz} zıt anlamlı çift bulunur."), ("Öğrenciler için uygun mu?", "Evet, ilkokul ve ortaokul Türkçe dersindeki eş ve zıt anlamlı kelimeler konusunu tekrar etmek için uygundur."),
       ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("es-zit-anlamli", sayfa("es-zit-anlamli", "Eş ve Zıt Anlamlı", "Eş ve Zıt Anlamlı Kelimeler Oyunu – Online Test | 7yirmi4",
    f"Eş anlamlı ve zıt anlamlı kelimeler oyunu: {len(EZJ)} kelime çifti, süreli 4 şıklı test, 3 seviye. Türkçe kelime bilgini ölç, LGS ve okul tekrarı için ücretsiz.",
    "eş anlamlı kelimeler, zıt anlamlı kelimeler, eş anlamlı kelimeler testi, zıt anlamlı kelimeler testi, anlamdaş kelimeler, karşıt anlamlı kelimeler",
    "Eş ve Zıt Anlamlı Kelimeler", "Kelimenin eş ya da zıt anlamlısını hızlıca bul.", govde, seo, sss, js, "Kelime oyunu"))

# ======================= ATASÖZÜ VE DEYİM =======================
AD = [l.strip().split("|") for l in open("atasozu.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
ADJ = [{"t": t, "m": m, "c": c, "a": a} for t, m, c, a in AD]
govde = seviye("25 sn", "18 sn", "12 sn") + '''  <div class="kategoriler" id="kategoriler"><button data-k="A">Atasözleri</button><button data-k="D">Deyimler</button><button data-k="K">Karışık</button></div>
''' + QUIZ_SKOR + quiz_govde()
js = "const AD=" + J(ADJ) + ";\n" + SEV_JS + QUIZ_JS + r"""
const SURE={kolay:25,orta:18,zor:12}, PUAN={kolay:10,orta:15,zor:25};
let tur=depo("tur")||"K";
function katKur(){ document.querySelectorAll("#kategoriler button").forEach(b=>{ b.classList.toggle("secili",b.dataset.k===tur); b.onclick=()=>{ tur=b.dataset.k; depo("tur",tur); katKur(); quizYeni(); }; }); }
function quizSec(){ const h=AD.filter(x=>tur==="K"||x.t===tur); const x=siradan(h,"ad"+tur,x=>x.m);
  const son=w=>w.slice(-2); const ad=karistir([...new Set(AD.filter(z=>z.c!==x.c&&z.t===x.t&&!z.c.includes(" ")===!x.c.includes(" ")).map(z=>z.c))]);
  ad.sort((p,q)=>(son(q)===son(x.c))-(son(p)===son(x.c))||(q.slice(-1)===x.c.slice(-1))-(p.slice(-1)===x.c.slice(-1))); const y=ad.slice(0,3).length===3?ad.slice(0,3):karistir(AD.filter(z=>z.c!==x.c).map(z=>z.c)).slice(0,3);
  return {s:x.m, d:x.c, y, t:x.t, a:"Anlamı: "+x.a+" — "+x.m.replace("___",x.c)}; }
function quizCiz(a){ $("etiket").textContent=a.t==="A"?"Atasözü":"Deyim"; $("soru").innerHTML=a.s.replace("___",'<span style="display:inline-block;min-width:70px;border-bottom:3px solid var(--vurgu)">&nbsp;</span>'); }
$("sonraki").onclick=quizYeni;
$("paylasAc").onclick=()=>P.ac({baslik:["ATASÖZÜ","VE DEYİM"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[oturum.puan,"Puan"],[kalici.enIyi,"En iyi seri"],[oturum.dogru+"/"+oturum.oynanan,"Doğru"]], davet:"Atasözlerini ne kadar biliyorsun?",
  metin:`7yirmi4 Atasözü ve Deyim Tamamlama 📜 ${oturum.oynanan} soruda ${oturum.dogru} doğru\nSen de dene 👉 ${SITE}`});
katKur(); seviyeKur(quizYeni); quizYeni();
"""
na = sum(1 for x in ADJ if x["t"] == "A"); nd = len(ADJ) - na
seo = f'''  <h2>Atasözü ve deyim tamamlama oyunu</h2>
  <p>Eksik bırakılan kelimeyi bularak atasözlerini ve deyimleri tamamladığın bir Türkçe bilgi oyunu. Havuzda {na} atasözü ve {nd} deyim var; her cevaptan sonra atasözünün ya da deyimin anlamı da gösterilir. Okul ödevleri, LGS ve genel kültür tekrarı için eğlenceli bir yöntem.</p>
  <h2>Atasözü ile deyim arasındaki fark</h2>
  <p><strong>Atasözü</strong>, atalarımızın uzun deneyimlerle vardığı ve öğüt veren kalıplaşmış sözdür; genellikle bir yargı bildirir ("Damlaya damlaya göl olur."). <strong>Deyim</strong> ise bir durumu çarpıcı biçimde anlatan kalıplaşmış söz grubudur; öğüt vermez ve çoğunlukla mastar hâlinde kullanılır ("Kulak vermek", "Etekleri zil çalmak").</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Atasözleri, deyimler ya da karışık modu seç.</li><li>Boşluğa gelecek kelimeyi dört şık arasından süre bitmeden seç.</li><li>Cevaptan sonra sözün tamamını ve anlamını oku.</li></ol>'''
sss = [("Kaç atasözü ve deyim var?", f"{na} atasözü ve {nd} deyim bulunur."), ("Anlamları da gösteriliyor mu?", "Evet, her cevaptan sonra sözün tam hâli ve anlamı gösterilir."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("atasozu-deyim", sayfa("atasozu-deyim", "Atasözü ve Deyim Tamamlama", "Atasözü ve Deyim Tamamlama Oyunu – Anlamlarıyla | 7yirmi4",
    f"Atasözü ve deyim tamamlama oyunu: {len(ADJ)} atasözü ve deyim, eksik kelimeyi bul, anlamını öğren. Süreli 4 şıklı test, 3 seviye. Ücretsiz Türkçe bilgi oyunu.",
    "atasözleri, deyimler, atasözü tamamlama, deyim tamamlama, atasözleri ve anlamları, deyimler ve anlamları, atasözü testi",
    "Atasözü ve Deyim Tamamlama", "Boşluğa gelecek kelimeyi bul, sözün anlamını öğren.", govde, seo, sss, js, "Bilgi yarışması"))
