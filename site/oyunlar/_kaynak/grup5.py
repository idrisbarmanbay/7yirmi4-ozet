from ek import *
import json

# ======================= BLOK BULMACA =======================
govde = seviye("Küçük bloklar", "Karışık", "Büyük bloklar") + skor("Puan", "Rekor", "Satır", "Kombo") + '''  <style>
  .bb-tahta{display:grid;grid-template-columns:repeat(8,1fr);gap:3px;width:min(100%,440px);margin:0 auto;padding:6px;background:#1d2440;border-radius:14px;touch-action:none;user-select:none}
  .bb-tahta i{aspect-ratio:1;border-radius:5px;background:rgba(255,255,255,.07)}
  .bb-tahta i.dolu,.bb-par i.dolu{box-shadow:inset 0 -3px 0 rgba(0,0,0,.25),inset 0 2px 0 rgba(255,255,255,.35)}
  .bb-tahta i.on{background:rgba(255,255,255,.35)!important}
  .bb-tahta i.sil{animation:bbsil .35s}
  @keyframes bbsil{50%{transform:scale(.6);filter:brightness(2)}}
  .bb-tepsi{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;width:min(100%,440px);margin:12px auto 0;min-height:110px;touch-action:none;user-select:none}
  .bb-slot{display:flex;align-items:center;justify-content:center;min-height:110px;border-radius:12px;background:var(--zemin);cursor:grab}
  .bb-slot.yok{opacity:.35}
  .bb-par{display:grid;gap:2px}
  .bb-par i{width:20px;height:20px;border-radius:4px}
  .bb-par i.bos{visibility:hidden}
  .bb-uc{position:fixed;pointer-events:none;z-index:50;display:grid;gap:3px;opacity:.9}
  .bb-uc i{border-radius:5px}
  </style>
  <section class="kart" aria-live="polite">
    <div class="bb-tahta" id="tahta"></div>
    <div class="bb-tepsi" id="tepsi"></div>
    <p style="text-align:center;font-size:13px;color:var(--soluk);margin:8px 0 0">Blokları sürükleyip tahtaya bırak. Dolan satır ve sütunlar silinir.</p>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const RENK=["#ff4d5e","#ffb020","#2ecc71","#3a8dff","#a259ff","#ff7ac6","#1fc8c8","#ff8c32"];
const S={
 n1:[[0,0]], i2:[[0,0],[0,1]], i2d:[[0,0],[1,0]], i3:[[0,0],[0,1],[0,2]], i3d:[[0,0],[1,0],[2,0]],
 i4:[[0,0],[0,1],[0,2],[0,3]], i4d:[[0,0],[1,0],[2,0],[3,0]], i5:[[0,0],[0,1],[0,2],[0,3],[0,4]], i5d:[[0,0],[1,0],[2,0],[3,0],[4,0]],
 k2:[[0,0],[0,1],[1,0],[1,1]], k3:[[0,0],[0,1],[0,2],[1,0],[1,1],[1,2],[2,0],[2,1],[2,2]], d23:[[0,0],[0,1],[0,2],[1,0],[1,1],[1,2]], d32:[[0,0],[0,1],[1,0],[1,1],[2,0],[2,1]],
 v1:[[0,0],[1,0],[1,1]], v2:[[0,0],[0,1],[1,0]], v3:[[0,0],[0,1],[1,1]], v4:[[0,1],[1,0],[1,1]],
 l1:[[0,0],[1,0],[2,0],[2,1]], l2:[[0,0],[0,1],[0,2],[1,0]], l3:[[0,0],[0,1],[1,1],[2,1]], l4:[[0,2],[1,0],[1,1],[1,2]],
 j1:[[0,1],[1,1],[2,1],[2,0]], j2:[[0,0],[1,0],[1,1],[1,2]], j3:[[0,0],[0,1],[1,0],[2,0]], j4:[[0,0],[0,1],[0,2],[1,2]],
 t1:[[0,0],[0,1],[0,2],[1,1]], t2:[[0,1],[1,0],[1,1],[1,2]], t3:[[0,0],[1,0],[1,1],[2,0]], t4:[[0,1],[1,0],[1,1],[2,1]],
 s1:[[0,1],[0,2],[1,0],[1,1]], s2:[[0,0],[1,0],[1,1],[2,1]], z1:[[0,0],[0,1],[1,1],[1,2]], z2:[[0,1],[1,0],[1,1],[2,0]],
 b1:[[0,0],[1,0],[2,0],[2,1],[2,2]], b2:[[0,0],[0,1],[0,2],[1,0],[2,0]], b3:[[0,0],[0,1],[0,2],[1,2],[2,2]], b4:[[0,2],[1,2],[2,0],[2,1],[2,2]]
};
const HAVUZ={kolay:"n1 i2 i2d i3 i3d i4 i4d k2 v1 v2 v3 v4 l1 l2 l3 l4 t1 t2 t3 t4 n1 i2 i3 k2".split(" "),
 orta:Object.keys(S), zor:"i4 i4d i5 i5d k3 d23 d32 b1 b2 b3 b4 l1 l2 j1 j2 s1 s2 z1 z2 k2 t1 t2".split(" ")};
let tahta, tepsi, puan, satir, kombo, bitti, ist=depo("ist")||{rekor:{}};
function rekor(){ return ist.rekor[ayar.seviye]||0; }
function sigar(p,r,c){ return S[p.s].every(([a,b])=>r+a>=0&&r+a<8&&c+b>=0&&c+b<8&&tahta[(r+a)*8+c+b]<0); }
function heryer(p){ for(let r=0;r<8;r++) for(let c=0;c<8;c++) if(sigar(p,r,c)) return true; return false; }
function parca(){ const h=HAVUZ[ayar.seviye]; return {s:h[Math.floor(Math.random()*h.length)], k:Math.floor(Math.random()*RENK.length)}; }
function doldur(){ tepsi=[0,1,2].map(()=>parca());
  if(ayar.seviye!=="zor") for(let d=0;d<15&&!tepsi.some(heryer);d++) tepsi=[0,1,2].map(()=>parca()); }
function yeni(){ tahta=Array(64).fill(-1); puan=0; satir=0; kombo=0; bitti=false; sonucGizle(); doldur(); ciz(); }
function boyut(p){ const c=S[p.s]; return [Math.max(...c.map(x=>x[0]))+1, Math.max(...c.map(x=>x[1]))+1]; }
function parcaH(p,cls,w){ const [h,ww]=boyut(p), on=new Set(S[p.s].map(([a,b])=>a*10+b)); let s=`<div class="${cls}" style="grid-template-columns:repeat(${ww},${w}px)">`;
  for(let a=0;a<h;a++) for(let b=0;b<ww;b++) s+= on.has(a*10+b)?`<i class="dolu" style="background:${RENK[p.k]};width:${w}px;height:${w}px"></i>`:`<i class="bos" style="width:${w}px;height:${w}px"></i>`; return s+"</div>"; }
function ciz(){
  $("tahta").innerHTML=tahta.map(k=>k<0?"<i></i>":`<i class="dolu" style="background:${RENK[k]}"></i>`).join("");
  $("tepsi").innerHTML=tepsi.map((p,i)=>`<div class="bb-slot${p?"":" yok"}${p&&!heryer(p)?" yok":""}" data-i="${i}">${p?parcaH(p,"bb-par",20):""}</div>`).join("");
  $("tepsi").querySelectorAll(".bb-slot").forEach(el=>el.onpointerdown=e=>basla(e,+el.dataset.i));
  if(puan>rekor()){ ist.rekor[ayar.seviye]=puan; depo("ist",ist); }
  $("s1").textContent=puan; $("s2").textContent=rekor(); $("s3").textContent=satir; $("s4").textContent=kombo;
}
let surukle=null;
function hucre(){ const t=$("tahta").getBoundingClientRect(); return {t, cs:(t.width-12-21)/8+3}; }
function basla(e,i){
  const p=tepsi[i]; if(!p||bitti) return; e.preventDefault();
  const {cs}=hucre(), w=cs-3, [h,ww]=boyut(p), el=document.createElement("div");
  el.innerHTML=parcaH(p,"",w); el.firstChild.className="bb-uc"; el.firstChild.style.gap="3px"; const uc=el.firstChild; document.body.appendChild(uc);
  const kalk = e.pointerType==="mouse" ? 0 : 70;
  surukle={i,p,uc,w:ww*cs,h:h*cs,kalk,r:null,c:null}; tasi(e);
  addEventListener("pointermove",tasi); addEventListener("pointerup",birak,{once:true}); addEventListener("pointercancel",birak,{once:true});
}
function tasi(e){ if(!surukle) return; const d=surukle, x=e.clientX-d.w/2, y=e.clientY-d.h/2-d.kalk; d.uc.style.left=x+"px"; d.uc.style.top=y+"px";
  const {t,cs}=hucre(); const c=Math.round((x-t.left-6)/cs), r=Math.round((y-t.top-6)/cs);
  $("tahta").querySelectorAll("i.on").forEach(x=>x.classList.remove("on"));
  if(sigar(d.p,r,c)){ d.r=r; d.c=c; S[d.p.s].forEach(([a,b])=>$("tahta").children[(r+a)*8+c+b].classList.add("on")); } else { d.r=null; } }
function birak(){ const d=surukle; removeEventListener("pointermove",tasi); d.uc.remove(); surukle=null;
  if(d.r===null){ ciz(); return; } koy(d.i,d.r,d.c); }
function koy(i,r,c){
  const p=tepsi[i]; S[p.s].forEach(([a,b])=>tahta[(r+a)*8+c+b]=p.k); puan+=S[p.s].length; tepsi[i]=null;
  const sr=[], ss=[]; for(let k=0;k<8;k++){ let a=true,b=true; for(let j=0;j<8;j++){ if(tahta[k*8+j]<0) a=false; if(tahta[j*8+k]<0) b=false; } if(a) sr.push(k); if(b) ss.push(k); }
  const n=sr.length+ss.length, sil=new Set(); sr.forEach(k=>{ for(let j=0;j<8;j++) sil.add(k*8+j); }); ss.forEach(k=>{ for(let j=0;j<8;j++) sil.add(j*8+k); });
  if(n){ kombo++; const ek=n*10*n+(kombo>1?kombo*10:0); puan+=ek; satir+=n; bildir((n>1?n+" hat! ":"")+(kombo>1?"Kombo x"+kombo+" ":"")+"+"+ek); } else kombo=0;
  if(tepsi.every(x=>!x)) doldur();
  ciz(); sil.forEach(k=>$("tahta").children[k].classList.add("sil"));
  setTimeout(()=>{ sil.forEach(k=>tahta[k]=-1); ciz();
    if(!tepsi.some(x=>x&&heryer(x))){ bitti=true; sonucGoster("Yer kalmadı 🧱", `Puan: ${puan} · ${satir} hat silindi · Rekor: ${rekor()}`); } }, sil.size?330:0);
}
$("sonraki").onclick=yeni;
document.addEventListener("keydown",e=>{ if(!P.acik()&&e.key==="Enter"&&bitti) yeni(); });
$("paylasAc").onclick=()=>P.ac({baslik:["BLOK","BULMACA"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[puan,"Puan"],[satir,"Hat"],[rekor(),"Rekor"]], davet:"Rekorumu geçebilir misin?",
  metin:`7yirmi4 Blok Bulmaca 🧱 ${puan} puan, ${satir} hat sildim!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Blok bulmaca oyunu</h2>
  <p>Son yılların en çok oynanan mobil bulmacalarından biri olan <strong>blok bulmaca</strong> (block puzzle, Block Blast tarzı) artık 7yirmi4'te. 8×8'lik tahtaya alttan gelen renkli blokları yerleştir; dolan satır ve sütunlar patlar, yeni bloklara yer açılır. Süre yok, acele yok: her hamleyi düşünerek yap. Tetris'e benzer ama bloklar düşmez, nereye koyacağına sen karar verirsin.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Alttaki üç bloktan birini parmağınla ya da farenle tutup tahtaya sürükle. Telefonda blok, parmağının biraz üstünde durur ki nereye koyduğunu görebilesin.</li><li>Bloğun yerleşeceği kareler açık renkle gösterilir; bırakınca blok yerleşir.</li><li>Bir satır ya da sütun tamamen dolunca silinir. Aynı anda birden fazla hat silmek ve art arda silmek (kombo) ekstra puan verir.</li><li>Üç blok da yerleşince yeni üç blok gelir. Hiçbir blok sığmazsa oyun biter.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Kolay:</strong> Küçük ve orta bloklar; gelen bloklardan en az birinin sığmasına özen gösterilir.</li><li><strong>Orta:</strong> 3×3 kare ve 5'li çubuklar dahil tüm bloklar.</li><li><strong>Zor:</strong> Ağırlıklı olarak büyük bloklar; yerini iyi planlamak gerekir.</li></ul>
  <h2>Blok bulmaca taktikleri</h2>
  <ul><li>Tahtanın ortasını boş tut; büyük bloklar için 3×3'lük alan bırak.</li><li>Köşelerden ve kenarlardan doldurmaya başla.</li><li>Üç bloğun üçüne de yer kaldığından emin olmadan tahtayı parçalama.</li><li>Kombo için hatları peş peşe tamamlamaya çalış.</li></ul>'''
sss = [("Blok bulmaca ücretsiz mi?", "Evet. Ücretsiz, sınırsız ve reklamsızdır; uygulama indirmeden tarayıcıda oynarsın."),
       ("Block Blast ile aynı mı?", "Oynanış aynı türdendir: 8×8 tahtaya blok yerleştirip satır ve sütun silersin. 7yirmi4 Blok Bulmaca tarayıcıda, reklamsız ve ücretsiz çalışır."),
       ("Rekorum kaydediliyor mu?", "Her seviyedeki rekorun tarayıcında saklanır.")]
yaz("blok-bulmaca", sayfa("blok-bulmaca", "Blok Bulmaca", "Blok Bulmaca Oyna – Block Puzzle (Block Blast Tarzı) Ücretsiz | 7yirmi4",
    "Blok bulmaca oyna: renkli blokları 8×8 tahtaya yerleştir, satır ve sütunları patlat. Block Blast tarzı block puzzle, 3 seviye, telefonda sürükle bırak. Ücretsiz.",
    "blok bulmaca, blok bulmaca oyna, block puzzle, block blast, blok oyunu, wood block puzzle, tahta blok bulmaca, ücretsiz bulmaca oyunu",
    "Blok Bulmaca", "Blokları yerleştir, satır ve sütunları doldurup patlat.", govde, seo, sss, js, "Bulmaca"))

# ======================= YILAN =======================
govde = seviye("Duvarsız · yavaş", "Duvarlı · orta", "Duvarlı · hızlı") + skor("Puan", "Uzunluk", "Rekor", "Oyun") + '''  <style>
  .yl-kap{width:min(100%,440px);margin:0 auto;touch-action:none;user-select:none;position:relative}
  #yl{display:block;width:100%;border-radius:14px;background:#14301f}
  .yl-mesaj{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;color:#fff;font-weight:800;font-size:18px;pointer-events:none;padding:20px;text-shadow:0 2px 6px #000}
  .yl-ok{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(2,52px);gap:6px;justify-content:center;margin:10px 0 0}
  .yl-ok button{border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:12px;font-size:22px;cursor:pointer;touch-action:manipulation}
  </style>
  <section class="kart" aria-live="polite">
    <div class="yl-kap"><canvas id="yl" width="400" height="400" aria-label="Yılan oyun alanı"></canvas><div class="yl-mesaj" id="mesaj">Başlamak için kaydır, yön tuşuna ya da oka bas</div></div>
    <div class="yl-ok"><span></span><button data-y="0,-1" aria-label="Yukarı">▲</button><span></span><button data-y="-1,0" aria-label="Sol">◀</button><button data-y="0,1" aria-label="Aşağı">▼</button><button data-y="1,0" aria-label="Sağ">▶</button></div>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const N=20, cv=$("yl"), g=cv.getContext("2d"), C=cv.width/N, HIZ={kolay:150,orta:115,zor:80};
let yilan, yon, kuyruk, yem, puan, calisiyor, bitti, zam, durdu=false, ist=depo("ist")||{rekor:{},oyun:0};
const rek=()=>ist.rekor[ayar.seviye]||0;
function yemKoy(){ do{ yem=[Math.floor(Math.random()*N),Math.floor(Math.random()*N)]; } while(yilan.some(([x,y])=>x===yem[0]&&y===yem[1])); }
function yeni(){ clearTimeout(zam); yilan=[[9,10],[8,10],[7,10]]; yon=[1,0]; kuyruk=[]; puan=0; calisiyor=false; bitti=false; durdu=false; sonucGizle(); yemKoy(); $("mesaj").textContent="Başlamak için kaydır, yön tuşuna ya da oka bas"; ciz(); skorYaz(); }
function skorYaz(){ if(puan>rek()){ ist.rekor[ayar.seviye]=puan; depo("ist",ist); } $("s1").textContent=puan; $("s2").textContent=yilan.length; $("s3").textContent=rek(); $("s4").textContent=ist.oyun; }
function yonVer(dx,dy){ if(bitti) return; const son=kuyruk.length?kuyruk[kuyruk.length-1]:yon; if(dx===-son[0]&&dy===-son[1]) return; if(dx===son[0]&&dy===son[1]&&calisiyor) return; if(kuyruk.length<3) kuyruk.push([dx,dy]);
  if(!calisiyor){ calisiyor=true; $("mesaj").textContent=""; adim(); } }
function adim(){
  if(durdu) return;
  if(kuyruk.length) yon=kuyruk.shift();
  let [x,y]=yilan[0]; x+=yon[0]; y+=yon[1];
  if(ayar.seviye==="kolay"){ x=(x+N)%N; y=(y+N)%N; }
  const yer = x===yem[0]&&y===yem[1];
  const govdeK = yer?yilan:yilan.slice(0,-1);
  if(x<0||y<0||x>=N||y>=N||govdeK.some(([a,b])=>a===x&&b===y)){ bitir(); return; }
  yilan.unshift([x,y]); if(yer){ puan+=ayar.seviye==="zor"?15:10; yemKoy(); } else yilan.pop();
  ciz(); skorYaz(); zam=setTimeout(adim, Math.max(45, HIZ[ayar.seviye]-Math.floor(yilan.length/4)*3));
}
function bitir(){ bitti=true; calisiyor=false; ist.oyun++; skorYaz(); depo("ist",ist); ciz(true); sonucGoster("Oyun bitti 🐍", `Puan: ${puan} · Uzunluk: ${yilan.length} · Rekor: ${rek()}`); }
function ciz(carpti){
  g.fillStyle="#14301f"; g.fillRect(0,0,cv.width,cv.height);
  for(let i=0;i<N;i++) for(let j=0;j<N;j++) if((i+j)%2){ g.fillStyle="#18381f"; g.fillRect(i*C,j*C,C,C); }
  if(ayar.seviye!=="kolay"){ g.strokeStyle="#7a2b2b"; g.lineWidth=4; g.strokeRect(2,2,cv.width-4,cv.height-4); }
  g.fillStyle="#ff4d5e"; g.beginPath(); g.arc(yem[0]*C+C/2,yem[1]*C+C/2,C*.38,0,7); g.fill(); g.fillStyle="#3fbf74"; g.fillRect(yem[0]*C+C/2-1,yem[1]*C+2,3,C*.25);
  yilan.forEach(([x,y],i)=>{ const t=i/yilan.length; g.fillStyle=carpti&&i===0?"#ffb020":`hsl(${135-t*30},70%,${55-t*18}%)`; const p=i===0?1:2; g.beginPath(); g.roundRect(x*C+p,y*C+p,C-2*p,C-2*p,C*.3); g.fill(); });
  const [hx,hy]=yilan[0]; g.fillStyle="#000"; const ex=yon[1]?C*.25:0, ey=yon[0]?C*.25:0; [[1],[-1]].forEach(([s])=>{ g.beginPath(); g.arc(hx*C+C/2+ex*s+yon[0]*C*.15,hy*C+C/2+ey*s+yon[1]*C*.15,C*.1,0,7); g.fill(); });
}
const TUS={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0],w:[0,-1],s:[0,1],a:[-1,0],d:[1,0]};
document.addEventListener("keydown",e=>{ if(P.acik()) return; const k=TUS[e.key]; if(k){ e.preventDefault(); yonVer(...k); }
  if(e.key===" "&&calisiyor){ e.preventDefault(); durdu=!durdu; $("mesaj").textContent=durdu?"Duraklatıldı":""; if(!durdu) adim(); }
  if(e.key==="Enter"&&bitti) yeni(); });
document.querySelectorAll(".yl-ok button").forEach(b=>b.onpointerdown=e=>{ e.preventDefault(); yonVer(...b.dataset.y.split(",").map(Number)); });
let t0=null; cv.addEventListener("pointerdown",e=>{ t0=[e.clientX,e.clientY]; });
cv.addEventListener("pointermove",e=>{ if(!t0) return; const dx=e.clientX-t0[0], dy=e.clientY-t0[1]; if(Math.max(Math.abs(dx),Math.abs(dy))<24) return;
  if(Math.abs(dx)>Math.abs(dy)) yonVer(Math.sign(dx),0); else yonVer(0,Math.sign(dy)); t0=[e.clientX,e.clientY]; });
cv.addEventListener("pointerup",()=>t0=null);
document.addEventListener("visibilitychange",()=>{ if(document.hidden&&calisiyor&&!durdu){ durdu=true; $("mesaj").textContent="Duraklatıldı · devam için boşluk ya da yön"; } });
const eskiYon=yonVer; yonVer=(dx,dy)=>{ if(durdu&&calisiyor){ durdu=false; $("mesaj").textContent=""; eskiYon(dx,dy); adim(); return; } eskiYon(dx,dy); };
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["YILAN","OYUNU"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[puan,"Puan"],[yilan.length,"Uzunluk"],[rek(),"Rekor"]], davet:"Benim yılanımı geçebilir misin?",
  metin:`7yirmi4 Yılan Oyunu 🐍 ${puan} puan, ${yilan.length} uzunluk!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Klasik yılan oyunu</h2>
  <p>Eski Nokia telefonlarla efsaneleşen <strong>yılan oyunu</strong> (Snake), tarayıcında ve telefonunda. Yılanı yönlendir, kırmızı elmaları ye, her elmada biraz daha uza. Kendi kuyruğuna ya da duvara çarparsan oyun biter. Yılan uzadıkça hızlanır; ne kadar dayanabilirsin?</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Telefonda oyun alanında parmağını kaydırarak ya da alttaki ok düğmeleriyle yön ver.</li><li>Bilgisayarda yön tuşları veya W, A, S, D tuşlarıyla oyna; boşluk tuşu oyunu duraklatır.</li><li>Her elma 10 puan (zor seviyede 15) verir ve yılanı bir kare uzatır.</li><li>Kendine ya da (orta ve zor seviyede) duvara çarpınca oyun biter.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Kolay:</strong> Duvar yok; bir kenardan çıkan yılan karşı kenardan girer. Yavaş başlar.</li><li><strong>Orta:</strong> Kenarlar duvardır, orta hız.</li><li><strong>Zor:</strong> Duvarlı ve hızlı; elma başına 15 puan.</li></ul>
  <h2>İpuçları</h2>
  <ul><li>Uzun yılanla ortada dolaşma; kenarlar boyunca zikzak çizmek kuyruğa çarpma riskini azaltır.</li><li>Elmaya giden en kısa yol her zaman en güvenli yol değildir; çıkış yolunu da düşün.</li></ul>'''
sss = [("Yılan oyunu ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır; indirme gerekmez."), ("Telefonda nasıl yön veririm?", "Oyun alanında parmağını istediğin yöne kaydır ya da alttaki ok düğmelerine dokun."),
       ("Oyunu duraklatabilir miyim?", "Bilgisayarda boşluk tuşuyla duraklatabilirsin. Başka sekmeye geçtiğinde oyun kendiliğinden duraklar.")]
yaz("yilan-oyunu", sayfa("yilan-oyunu", "Yılan Oyunu", "Yılan Oyunu Oyna – Klasik Snake (Nokia Yılan) Ücretsiz | 7yirmi4",
    "Klasik yılan oyunu oyna: elmaları ye, uza, kuyruğuna çarpma. Nokia yılan oyunu (Snake) telefonda kaydırarak, bilgisayarda yön tuşlarıyla. 3 seviye, ücretsiz.",
    "yılan oyunu, yılan oyunu oyna, snake, snake oyunu, nokia yılan oyunu, eski yılan oyunu, solucan oyunu, klasik oyunlar",
    "Yılan Oyunu", "Elmaları ye, uza, kuyruğuna çarpma.", govde, seo, sss, js, "Arcade"))

# ======================= XOX =======================
govde = seviye("Acemi rakip", "Usta rakip", "Yenilmez rakip") + '''  <div class="kategoriler" id="mod"><button data-m="pc">Bilgisayara karşı</button><button data-m="iki">İki kişilik</button></div>
''' + skor("X", "O", "Berabere", "Oynanan") + '''  <style>
  .xox{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;width:min(100%,360px);margin:0 auto}
  .xox button{aspect-ratio:1;border-radius:16px;border:2px solid var(--cizgi);background:var(--zemin);font-size:clamp(44px,15vw,72px);font-weight:900;cursor:pointer;color:var(--yazi);line-height:1}
  .xox button.x{color:#d4121e} .xox button.o{color:#1f4fb5} .xox button.kaz{background:rgba(255,183,3,.3);border-color:#ffb703}
  .xox-sira{text-align:center;font-weight:800;margin:0 0 10px;font-size:17px}
  </style>
  <section class="kart" aria-live="polite">
    <p class="xox-sira" id="sira"></p>
    <div class="xox" id="xox"></div>
''' + sonuc("Yeni el →") + '''  </section>'''
js = SEV_JS + r"""
const HAT=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
let mod=depo("mod")||"pc", t, sira, bitti, ilk="X", ist=depo("ist")||{X:0,O:0,B:0,N:0};
const kazanan=b=>{ for(const h of HAT) if(b[h[0]]&&b[h[0]]===b[h[1]]&&b[h[1]]===b[h[2]]) return h; return null; };
function mm(b,p){ const h=kazanan(b); if(h) return b[h[0]]==="O"?10:-10; if(b.every(x=>x)) return 0;
  let en=p==="O"?-99:99; b.forEach((x,i)=>{ if(x) return; b[i]=p; const v=mm(b,p==="O"?"X":"O"); b[i]=""; en=p==="O"?Math.max(en,v):Math.min(en,v); }); return en; }
function pc(){ const bos=t.map((x,i)=>x?-1:i).filter(i=>i>=0); const r=Math.random();
  if(ayar.seviye==="kolay"&&r<.75 || ayar.seviye==="orta"&&r<.25) return bos[Math.floor(Math.random()*bos.length)];
  let en=-99, sec=[]; bos.forEach(i=>{ t[i]="O"; const v=mm(t,"X"); t[i]=""; if(v>en){ en=v; sec=[i]; } else if(v===en) sec.push(i); }); return sec[Math.floor(Math.random()*sec.length)]; }
function yeni(){ t=Array(9).fill(""); bitti=false; sira=ilk; ilk=ilk==="X"?"O":"X"; sonucGizle();
  document.querySelectorAll("#mod button").forEach(b=>b.classList.toggle("secili",b.dataset.m===mod)); ciz(); if(mod==="pc"&&sira==="O") setTimeout(()=>oyna(pc()),450); }
const ad=p=>mod==="pc"?(p==="X"?"Sen (X)":"Bilgisayar (O)"):p;
function ciz(h){ $("xox").innerHTML=t.map((x,i)=>`<button data-i="${i}" class="${x.toLowerCase()}${h&&h.includes(i)?" kaz":""}" aria-label="Kare ${i+1}" ${x||bitti?"disabled":""}>${x}</button>`).join("");
  $("xox").querySelectorAll("button").forEach(b=>b.onclick=()=>{ if(mod==="pc"&&sira==="O") return; oyna(+b.dataset.i); });
  $("sira").textContent=bitti?"":(mod==="pc"&&sira==="O"?"Bilgisayar düşünüyor…":"Sıra: "+ad(sira));
  $("s1").textContent=ist.X; $("s2").textContent=ist.O; $("s3").textContent=ist.B; $("s4").textContent=ist.N;
  document.querySelector(".skor div:nth-child(1) span").textContent=mod==="pc"?"Sen":"X"; document.querySelector(".skor div:nth-child(2) span").textContent=mod==="pc"?"Bilgisayar":"O"; }
function oyna(i){ if(bitti||t[i]) return; t[i]=sira; const h=kazanan(t);
  if(h||t.every(x=>x)){ bitti=true; ist.N++; if(h) ist[sira]++; else ist.B++; depo("ist",ist); ciz(h);
    sonucGoster(h?(mod==="pc"?(sira==="X"?"Kazandın! 🏆":"Bilgisayar kazandı"):sira+" kazandı! 🏆"):"Berabere 🤝", `Toplam: ${ad("X")} ${ist.X} – ${ist.O} ${ad("O")} · ${ist.B} berabere`); return; }
  sira=sira==="X"?"O":"X"; ciz(); if(mod==="pc"&&sira==="O") setTimeout(()=>oyna(pc()),450); }
document.querySelectorAll("#mod button").forEach(b=>b.onclick=()=>{ mod=b.dataset.m; depo("mod",mod); ist={X:0,O:0,B:0,N:0}; depo("ist",ist); ilk="X"; yeni(); });
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key>="1"&&e.key<="9"&&!(mod==="pc"&&sira==="O")) oyna(+e.key-1); if(e.key==="Enter"&&bitti) yeni(); });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["X O X"], alt:(mod==="pc"?"Bilgisayara karşı · "+SEVAD[ayar.seviye]:"İki kişilik"), kutular:[[ist.X,mod==="pc"?"Sen":"X"],[ist.O,mod==="pc"?"Bilgisayar":"O"],[ist.B,"Berabere"]], davet:"Bir el XOX?",
  metin:`7yirmi4 XOX: ${ad("X")} ${ist.X} – ${ist.O} ${ad("O")} ❌⭕\nSen de oyna 👉 ${SITE}`});
seviyeKur(()=>{ ilk="X"; yeni(); }); yeni();
"""
seo = '''  <h2>XOX oyunu (Tic Tac Toe)</h2>
  <p>Herkesin çocukken kâğıda çizerek oynadığı <strong>XOX</strong> (tic tac toe, üç taş) oyununu bilgisayara karşı ya da aynı cihazda arkadaşınla oyna. 3×3'lük tahtada sırayla X ve O koyulur; yatay, dikey ya da çapraz üçlüyü ilk tamamlayan kazanır.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Boş bir kareye dokunarak işaretini koy. Sen X'sin, bilgisayar O.</li><li>Üç işaretini aynı hizaya getiren kazanır; tahta dolar ve kimse hizalayamazsa el berabere biter.</li><li>Her yeni elde başlayan taraf değişir. Bilgisayarda 1–9 tuşlarıyla da oynayabilirsin.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Acemi:</strong> Bilgisayar çoğunlukla rastgele oynar.</li><li><strong>Usta:</strong> Genellikle en iyi hamleyi yapar ama ara sıra hata eder.</li><li><strong>Yenilmez:</strong> Bilgisayar her olasılığı hesaplar (minimax); en iyi ihtimalle berabere kalabilirsin.</li></ul>
  <h2>XOX'ta kazanma taktikleri</h2>
  <ul><li>Başlıyorsan köşeye koy: rakip ortaya koymazsa kazanma şansın artar.</li><li>İki hat birden tehdit eden "çatal" hamleleri ara.</li><li>Rakibin iki işareti yan yanaysa hemen üçüncü kareyi kapat.</li></ul>'''
sss = [("XOX iki kişilik oynanır mı?", "Evet. İki kişilik modunda aynı telefon ya da bilgisayarda sırayla oynarsınız."),
       ("Yenilmez seviyede kazanmak mümkün mü?", "Hayır; o seviyede bilgisayar kusursuz oynar. Doğru oynarsan berabere kalırsın."), ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("xox-oyunu", sayfa("xox-oyunu", "XOX", "XOX Oyunu Oyna – Tic Tac Toe (Bilgisayara Karşı ve 2 Kişilik) | 7yirmi4",
    "XOX oyunu oyna: tic tac toe bilgisayara karşı 3 seviye ya da 2 kişilik. Üç taşı hizala, kazan. Telefonda ve bilgisayarda ücretsiz.",
    "xox, xox oyunu, xox oyna, tic tac toe, iki kişilik oyunlar, 2 kişilik oyunlar, x o x, üç taş oyunu",
    "XOX Oyunu", "Üç işaretini aynı hizaya getiren kazanır.", govde, seo, sss, js, "Strateji"))

# ======================= BAĞLANTILAR =======================
BULM = []
for satir in open("baglantilar.txt", encoding="utf-8"):
    satir = satir.strip()
    if not satir or satir.startswith("#"): continue
    gruplar = []
    for g in satir.split("|"):
        ad, k = g.split(":", 1)
        gruplar.append([ad.strip(), [x.strip() for x in k.split(",")]])
    tum = sum([g[1] for g in gruplar], [])
    assert len(gruplar) == 4 and len(tum) == 16 and len(set(tum)) == 16, satir
    BULM.append(gruplar)
print("bağlantılar", len(BULM))
govde = seviye("6 hata hakkı", "4 hata hakkı", "3 hata hakkı") + skor("Çözülen", "Seri", "En iyi seri", "Bulmaca") + '''  <style>
  .bg-cozum{display:grid;gap:6px;margin-bottom:6px}
  .bg-cozum div{border-radius:12px;padding:10px;text-align:center;color:#16181d}
  .bg-cozum b{display:block;font-size:14px;text-transform:uppercase;letter-spacing:.3px} .bg-cozum span{font-size:13.5px}
  .bg{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
  .bg button{min-height:64px;border-radius:12px;border:0;background:var(--zemin);color:var(--yazi);font-weight:800;font-size:clamp(10.5px,2.9vw,14px);cursor:pointer;padding:4px;word-break:break-word;line-height:1.15}
  .bg button.sec{background:#4a4f5c;color:#fff}
  .bg.salla{animation:salla .35s}
  @keyframes salla{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
  .bg-alt{display:flex;justify-content:center;gap:8px;margin-top:12px;flex-wrap:wrap}
  .bg-alt button{padding:9px 16px;border-radius:999px;border:1px solid var(--yazi);background:transparent;color:var(--yazi);font-weight:700;cursor:pointer}
  .bg-alt button:disabled{opacity:.35;cursor:default} .bg-alt #gonder{background:var(--yazi);color:var(--zemin)}
  .bg-hak{text-align:center;margin:10px 0 0;font-size:14px;color:var(--soluk)} .bg-hak i{display:inline-block;width:12px;height:12px;border-radius:50%;background:#4a4f5c;margin:0 3px;vertical-align:middle}
  </style>
  <section class="kart" aria-live="polite">
    <p style="margin:0 0 10px;text-align:center;font-size:14.5px">Ortak bağlantısı olan <b>4 kelimeyi</b> seç, gönder. Dört grubu da bul.</p>
    <div class="bg-cozum" id="cozum"></div>
    <div class="bg" id="bg"></div>
    <p class="bg-hak" id="hak"></p>
    <div class="bg-alt"><button id="karis">Karıştır</button><button id="temizle">Seçimi kaldır</button><button id="gonder">Gönder</button></div>
''' + sonuc("Yeni bulmaca →") + '''  </section>'''
js = SEV_JS + "const BULM=" + json.dumps(BULM, ensure_ascii=False) + ";\n" + r"""
const RNK=["#f9df6d","#a0c35a","#b0c4ef","#ba81c5"], HAK={kolay:6,orta:4,zor:3};
let b, kelimeler, secili, cozulen, hata, bitti, denenen, ist=depo("ist")||{cozulen:0,seri:0,enIyi:0,oynanan:0};
function yeni(){ b=siradan(BULM.map((x,i)=>i),"bag",i=>i); const p=BULM[b]; kelimeler=karistir(p.flatMap(g=>g[1])); secili=new Set(); cozulen=[]; hata=0; bitti=false; denenen=new Set(); sonucGizle(); ciz(); }
function grupNo(k){ return BULM[b].findIndex(g=>g[1].includes(k)); }
function ciz(){
  $("cozum").innerHTML=cozulen.map(i=>`<div style="background:${RNK[i]}"><b>${BULM[b][i][0]}</b><span>${BULM[b][i][1].join(", ")}</span></div>`).join("");
  const kalan=kelimeler.filter(k=>!cozulen.includes(grupNo(k)));
  $("bg").innerHTML=kalan.map(k=>`<button class="${secili.has(k)?"sec":""}" ${bitti?"disabled":""}>${k}</button>`).join("");
  $("bg").querySelectorAll("button").forEach(x=>x.onclick=()=>{ const k=x.textContent; if(secili.has(k)) secili.delete(k); else if(secili.size<4) secili.add(k); ciz(); });
  const h=HAK[ayar.seviye]-hata; $("hak").innerHTML="Kalan hata hakkı: "+"<i></i>".repeat(Math.max(0,h));
  $("gonder").disabled=secili.size!==4||bitti; $("temizle").disabled=!secili.size||bitti; $("karis").disabled=bitti;
  $("s1").textContent=ist.cozulen; $("s2").textContent=ist.seri; $("s3").textContent=ist.enIyi; $("s4").textContent=ist.oynanan;
}
function gonder(){ if(secili.size!==4||bitti) return; const s=[...secili], anahtar=[...s].sort().join("|");
  if(denenen.has(anahtar)){ bildir("Bunu zaten denedin"); return; } denenen.add(anahtar);
  const say={}; s.forEach(k=>{ const g=grupNo(k); say[g]=(say[g]||0)+1; }); const en=Math.max(...Object.values(say));
  if(en===4){ cozulen.push(grupNo(s[0])); secili.clear(); if(cozulen.length===4) return bitir(true); ciz(); return; }
  hata++; $("bg").classList.remove("salla"); void $("bg").offsetWidth; $("bg").classList.add("salla"); if(en===3) bildir("Bir eksik!");
  if(hata>=HAK[ayar.seviye]){ secili.clear(); [0,1,2,3].forEach(i=>{ if(!cozulen.includes(i)) cozulen.push(i); }); return bitir(false); } ciz(); }
function bitir(ok){ bitti=true; ist.oynanan++; if(ok){ ist.cozulen++; ist.seri++; if(ist.seri>ist.enIyi) ist.enIyi=ist.seri; } else ist.seri=0; depo("ist",ist); ciz();
  sonucGoster(ok?(hata===0?"Kusursuz! 🏆":"Tebrikler! 🎉"):"Hakların bitti 😕", ok?`Dört grubu ${hata} hatayla buldun · Seri: ${ist.seri}`:"Doğru gruplar yukarıda."); }
$("gonder").onclick=gonder; $("temizle").onclick=()=>{ secili.clear(); ciz(); }; $("karis").onclick=()=>{ kelimeler=karistir(kelimeler); ciz(); };
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="Enter"){ if(bitti) yeni(); else gonder(); } });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["BAĞLANTILAR"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[ist.cozulen,"Çözülen"],[hata,"Hata"],[ist.enIyi,"En iyi seri"]], davet:"Dört grubu sen bulabilir misin?",
  metin:`7yirmi4 Bağlantılar 🟨🟩🟦🟪 ${bitti&&cozulen.length===4&&hata<HAK[ayar.seviye]?"Çözdüm":"Denedim"}, ${hata} hata!\nSen de dene 👉 ${SITE}`});
seviyeKur(()=>{ hata=0; ciz(); }); yeni();
"""
seo = '''  <h2>Bağlantılar: Türkçe kelime gruplama oyunu</h2>
  <p>Dünyada milyonlarca kişinin her gün oynadığı NYT <strong>Connections</strong> oyununun Türkçe karşılığı. 16 kelimenin arasında, ortak bir bağlantısı olan dört gruplu dörtlüleri bul: meyveler, nehirler, çalgılar, takım lakapları… Ama dikkat: bazı kelimeler birden fazla gruba uyuyormuş gibi görünür.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Aynı gruba ait olduğunu düşündüğün dört kelimeyi seç ve Gönder'e bas.</li><li>Doğruysa grup renkli bir şerit olarak yukarı yerleşir: sarı en kolay, mor en zor gruptur.</li><li>Yanlışsa bir hata hakkın gider. Seçtiğin dört kelimeden üçü aynı gruptansa "Bir eksik!" uyarısı çıkar.</li><li>Dört grubu da bulursan bulmacayı çözersin; hakların biterse doğru gruplar gösterilir.</li></ol>
  <h2>Seviyeler</h2>
  <p>Seviyeler hata hakkını belirler: kolayda 6, ortada 4 (orijinal kural), zorda 3 hata hakkın var. Günlük sınır yok; bir bulmaca bitince hemen yenisine geçebilirsin.</p>
  <h2>İpuçları</h2>
  <ul><li>Önce en emin olduğun grubu gönder; kalan kelimeler azaldıkça diğer gruplar netleşir.</li><li>Bir kelime iki gruba da uyuyorsa onu sona bırak.</li><li>Karıştır düğmesi kelimelere yeni bir gözle bakmanı sağlar.</li></ul>'''
sss = [("Bağlantılar oyunu Connections ile aynı mı?", "Kurallar NYT Connections ile aynıdır; bulmacalar Türkçe olarak 7yirmi4 için hazırlanmıştır."),
       ("Günde kaç bulmaca çözebilirim?", "Sınır yok. Bir bulmaca bitince Yeni bulmaca düğmesiyle devam edebilirsin."), ("Grup renkleri ne anlama geliyor?", "Sarı en kolay, yeşil kolay-orta, mavi orta-zor, mor en zor gruptur.")]
yaz("baglantilar", sayfa("baglantilar", "Bağlantılar", "Bağlantılar Oyunu – Türkçe Connections (Kelime Gruplama) Oyna | 7yirmi4",
    "Türkçe Connections: 16 kelimeyi ortak bağlantılarına göre 4 gruba ayır. Bağlantılar kelime gruplama oyunu, 3 seviye, sınırsız bulmaca, ücretsiz.",
    "bağlantılar, connections, connections türkçe, nyt connections, kelime gruplama, kelime oyunu, 4 grup kelime, türkçe connections oyunu",
    "Bağlantılar", "16 kelime, 4 gizli grup. Bağlantıyı bul.", govde, seo, sss, js, "Kelime oyunu"))
