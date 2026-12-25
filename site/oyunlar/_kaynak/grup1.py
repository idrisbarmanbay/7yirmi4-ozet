from ek import *

# ======================= SUDOKU =======================
govde = seviye("~40 açık hücre", "~32 açık hücre", "~26 açık hücre") + skor("Süre", "Hata", "Çözülen", "En iyi süre") + '''  <style>
  .sdk{display:grid;grid-template-columns:repeat(9,1fr);width:min(100%,460px);margin:0 auto 12px;border:2px solid var(--yazi);border-radius:8px;overflow:hidden;background:var(--kart);user-select:none}
  .sdk div{aspect-ratio:1;display:grid;place-items:center;font-size:clamp(17px,5.2vw,26px);font-weight:700;border-right:1px solid var(--cizgi);border-bottom:1px solid var(--cizgi);cursor:pointer;position:relative;color:var(--vurgu)}
  .sdk div.sabit{color:var(--yazi);font-weight:800}
  .sdk div:nth-child(9n+3),.sdk div:nth-child(9n+6){border-right:2px solid var(--yazi)}
  .sdk div:nth-child(n+19):nth-child(-n+27),.sdk div:nth-child(n+46):nth-child(-n+54){border-bottom:2px solid var(--yazi)}
  .sdk div.ilgili{background:rgba(212,18,30,.06)} .sdk div.ayni{background:rgba(212,18,30,.16)} .sdk div.secili{background:rgba(212,18,30,.3)}
  .sdk div.hata{color:#fff;background:var(--vurgu)!important}
  .sdk div .not{position:absolute;inset:2px;display:grid;grid-template-columns:repeat(3,1fr);font-size:clamp(7px,2vw,10px);color:var(--soluk);font-weight:600;line-height:1}
  .sdk div .not span{display:grid;place-items:center}
  .tus9{display:grid;grid-template-columns:repeat(9,1fr);gap:5px;width:min(100%,460px);margin:0 auto 8px}
  .tus9 button{padding:12px 0;border:0;border-radius:8px;background:var(--cizgi);color:var(--yazi);font-size:20px;font-weight:800;cursor:pointer}
  .tus9 button.bitti{opacity:.25}
  .araclar{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-bottom:6px}
  .araclar button{padding:8px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;font-size:14px;cursor:pointer}
  .araclar button.acik{background:var(--yazi);color:var(--zemin)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="sdk" id="sdk"></div>
    <div class="tus9" id="tus9"></div>
    <div class="araclar"><button id="sil">⌫ Sil</button><button id="notB">✎ Not: kapalı</button><button id="ipucuB">💡 İpucu</button><button id="yeniB">↻ Yeni</button></div>
''' + sonuc("Yeni sudoku →") + '''  </section>'''
js = SEV_JS + r"""
const ACIK={kolay:40,orta:32,zor:26};
let cozum=[], tablo=[], sabit=[], notlar=[], secili=-1, notMod=false, hata=0, sure=0, zam=null, bitti=false;
let ist=depo("ist")||{cozulen:0,enIyi:{}};
function karisikDiz(){ return karistir([1,2,3,4,5,6,7,8,9]); }
function uygun(g,i,n){ const r=Math.floor(i/9), c=i%9, br=r-r%3, bc=c-c%3;
  for(let k=0;k<9;k++){ if(g[r*9+k]===n||g[k*9+c]===n) return false; const rr=br+Math.floor(k/3), cc=bc+k%3; if(g[rr*9+cc]===n) return false; } return true; }
function doldur(g){ const i=g.indexOf(0); if(i<0) return true; for(const n of karisikDiz()){ if(uygun(g,i,n)){ g[i]=n; if(doldur(g)) return true; g[i]=0; } } return false; }
function say(g,lim){ const i=g.indexOf(0); if(i<0) return 1; let t=0; for(let n=1;n<=9;n++){ if(uygun(g,i,n)){ g[i]=n; t+=say(g,lim); g[i]=0; if(t>=lim) return t; } } return t; }
function uret(){
  const g=Array(81).fill(0); doldur(g); cozum=g.slice(); const p=g.slice(); let acik=81;
  for(const i of karistir([...Array(81).keys()])){ if(acik<=ACIK[ayar.seviye]) break; const v=p[i]; p[i]=0; if(say(p.slice(),2)!==1) p[i]=v; else acik--; }
  return p;
}
function yeni(){
  clearInterval(zam); bitti=false; sonucGizle(); tablo=uret(); sabit=tablo.map(v=>v>0); notlar=Array(81).fill(0).map(()=>new Set()); secili=tablo.indexOf(0); hata=0; sure=0;
  zam=setInterval(()=>{ if(!document.hidden&&!bitti){ sure++; skorYaz(); } },1000); ciz(); skorYaz();
}
function skorYaz(){ $("s1").textContent=sureYaz(sure); $("s2").textContent=hata; $("s3").textContent=ist.cozulen; const e=ist.enIyi[ayar.seviye]; $("s4").textContent=e?sureYaz(e):"-"; }
function ciz(){
  const sv=secili>=0?tablo[secili]:0, sr=Math.floor(secili/9), sc=secili%9;
  $("sdk").innerHTML=tablo.map((v,i)=>{ const r=Math.floor(i/9), c=i%9; let k=[];
    if(sabit[i]) k.push("sabit"); if(i===secili) k.push("secili"); else if(sv&&v===sv) k.push("ayni"); else if(secili>=0&&(r===sr||c===sc||(Math.floor(r/3)===Math.floor(sr/3)&&Math.floor(c/3)===Math.floor(sc/3)))) k.push("ilgili");
    if(v&&!sabit[i]&&v!==cozum[i]) k.push("hata");
    const ic = v ? v : (notlar[i].size? '<span class="not">'+[1,2,3,4,5,6,7,8,9].map(n=>`<span>${notlar[i].has(n)?n:""}</span>`).join("")+'</span>' : "");
    return `<div class="${k.join(" ")}" data-i="${i}">${ic}</div>`; }).join("");
  $("sdk").querySelectorAll("div[data-i]").forEach(d=>d.onclick=()=>{ secili=+d.dataset.i; ciz(); });
  const adet=n=>tablo.filter((v,i)=>v===n&&v===cozum[i]).length;
  $("tus9").innerHTML=[1,2,3,4,5,6,7,8,9].map(n=>`<button data-n="${n}" class="${adet(n)>=9?"bitti":""}">${n}</button>`).join("");
  $("tus9").querySelectorAll("button").forEach(b=>b.onclick=()=>yaz(+b.dataset.n));
}
function yaz(n){
  if(bitti||secili<0||sabit[secili]) return;
  if(notMod&&!tablo[secili]){ const s=notlar[secili]; s.has(n)?s.delete(n):s.add(n); ciz(); return; }
  tablo[secili]=n; notlar[secili].clear();
  if(n!==cozum[secili]){ hata++; bildir("Bu hücreye "+n+" uymuyor"); }
  else { const r=Math.floor(secili/9), c=secili%9; for(let k=0;k<81;k++){ const rr=Math.floor(k/9), cc=k%9; if(rr===r||cc===c||(Math.floor(rr/3)===Math.floor(r/3)&&Math.floor(cc/3)===Math.floor(c/3))) notlar[k].delete(n); } }
  ciz(); skorYaz(); kontrol();
}
function kontrol(){
  if(tablo.every((v,i)=>v===cozum[i])){ bitti=true; clearInterval(zam); ist.cozulen++; const e=ist.enIyi[ayar.seviye]; const rekor=!e||sure<e; if(rekor) ist.enIyi[ayar.seviye]=sure; depo("ist",ist); skorYaz();
    sonucGoster(rekor?"Yeni rekor! 🏆":"Tebrikler! 🎉", `${SEVAD[ayar.seviye]} sudoku ${sureYaz(sure)} sürede çözüldü · ${hata} hata`); }
}
$("sil").onclick=()=>{ if(bitti||secili<0||sabit[secili]) return; tablo[secili]=0; notlar[secili].clear(); ciz(); };
$("notB").onclick=()=>{ notMod=!notMod; $("notB").textContent="✎ Not: "+(notMod?"açık":"kapalı"); $("notB").classList.toggle("acik",notMod); };
$("ipucuB").onclick=()=>{ if(bitti) return; let i=(secili>=0&&tablo[secili]!==cozum[secili])?secili:tablo.findIndex((v,k)=>v!==cozum[k]); if(i<0) return; tablo[i]=cozum[i]; sabit[i]=true; notlar[i].clear(); secili=i; sure+=30; bildir("İpucu: +30 sn"); ciz(); skorYaz(); kontrol(); };
$("yeniB").onclick=yeni; $("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["SUDOKU"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[bitti?sureYaz(sure):"-","Süre"],[hata,"Hata"],[ist.cozulen,"Çözülen"]], davet:"Sen kaç dakikada çözersin?",
  metin:`7yirmi4 Sudoku (${SEVAD[ayar.seviye]}) 🧩 ${bitti?sureYaz(sure)+" sürede çözdüm!":"oynuyorum"} · ${hata} hata\nSen de dene 👉 ${SITE}`});
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key>="1"&&e.key<="9"){ yaz(+e.key); return; } if(e.key==="Backspace"||e.key==="Delete"||e.key==="0"){ $("sil").click(); return; }
  const m={ArrowUp:-9,ArrowDown:9,ArrowLeft:-1,ArrowRight:1}[e.key]; if(m!==undefined){ e.preventDefault(); secili=Math.min(80,Math.max(0,(secili<0?0:secili)+m)); ciz(); } if(e.key.toLowerCase()==="n") $("notB").click(); });
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Online sudoku oyna</h2>
  <p>7yirmi4 Sudoku, tarayıcıda ücretsiz ve sınırsız oynanan klasik 9×9 sayı bulmacasıdır. Her bulmaca bilgisayar tarafından yeniden üretilir ve <strong>tek çözümlü</strong> olduğu kontrol edilir; yani aynı sudokuyu iki kez görmezsin. Kolay, orta ve zor seviyeler açık hücre sayısına göre ayrılır.</p>
  <h2>Sudoku kuralları</h2>
  <ul><li>Her satırda 1'den 9'a kadar her rakam yalnızca bir kez bulunur.</li><li>Her sütunda 1'den 9'a kadar her rakam yalnızca bir kez bulunur.</li><li>Kalın çizgilerle ayrılmış her 3×3 kutuda 1'den 9'a kadar her rakam yalnızca bir kez bulunur.</li></ul>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Boş bir hücreye dokun, alttaki rakam tuşlarından birini seç (klavyede 1-9 ve ok tuşları da çalışır).</li><li>Yanlış rakam kırmızı yanar ve hata sayacı artar.</li><li>"Not" modunu açarak hücreye küçük aday rakamlar yazabilirsin.</li><li>Takıldığında "İpucu" seçili hücrenin doğru rakamını gösterir; süreye 30 saniye eklenir.</li></ol>
  <h2>Sudoku çözme taktikleri</h2>
  <ul><li><strong>Tek aday:</strong> Bir hücreye yalnızca tek bir rakam uyuyorsa onu yaz.</li><li><strong>Gizli tekli:</strong> Bir satır, sütun ya da kutuda bir rakam yalnızca tek bir hücreye girebiliyorsa oraya yaz.</li><li><strong>Not al:</strong> Zor bulmacalarda adayları not modunda işaretlemek eleme yapmayı kolaylaştırır.</li></ul>'''
sss = [("Sudoku ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır; üyelik gerekmez."),
       ("Her sudokunun tek çözümü var mı?", "Evet, bulmaca üretilirken tek çözümlü olduğu kontrol edilir."),
       ("En iyi sürem kaydediliyor mu?", "Her seviye için en iyi süren ve çözdüğün bulmaca sayısı tarayıcında saklanır.")]
yaz("sudoku", sayfa("sudoku", "Sudoku", "Sudoku Oyna – Online Ücretsiz Sudoku (Kolay, Orta, Zor) | 7yirmi4",
    "Online sudoku oyna: kolay, orta ve zor seviye, tek çözümlü sınırsız sudoku. Not alma, ipucu, hata kontrolü ve süre. Ücretsiz, üyeliksiz, telefonda da çalışır.",
    "sudoku, sudoku oyna, online sudoku, ücretsiz sudoku, kolay sudoku, zor sudoku, sudoku bulmaca",
    "Sudoku", "Her satır, sütun ve 3×3 kutuya 1-9 arası rakamları yerleştir.", govde, seo, sss, js, "Bulmaca"))

# ======================= 2048 =======================
govde = skor("Puan", "En yüksek", "En büyük kare", "Hamle") + '''  <style>
  .t48{position:relative;width:min(100%,440px);aspect-ratio:1;margin:0 auto 12px;background:#bbada0;border-radius:12px;padding:8px;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(4,1fr);gap:8px;touch-action:none;user-select:none}
  .t48 div{border-radius:8px;background:rgba(238,228,218,.35);display:grid;place-items:center;font-weight:900;font-size:clamp(20px,8vw,40px);color:#776e65;transition:transform .08s}
  .t48 div.yeni{animation:cik .15s} @keyframes cik{from{transform:scale(.3)}}
  .t48 div.bir{animation:bir .15s} @keyframes bir{50%{transform:scale(1.15)}}
  </style>
  <section class="kart" aria-live="polite">
    <div class="kust"><span>Kaydır ya da ok tuşlarını kullan</span><button class="btn ikincil" id="yeniB" style="padding:6px 14px;font-size:13px">↻ Yeni oyun</button></div>
    <div class="t48" id="t48"></div>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const RENK={2:["#eee4da","#776e65"],4:["#ede0c8","#776e65"],8:["#f2b179","#fff"],16:["#f59563","#fff"],32:["#f67c5f","#fff"],64:["#f65e3b","#fff"],128:["#edcf72","#fff"],256:["#edcc61","#fff"],512:["#edc850","#fff"],1024:["#edc53f","#fff"],2048:["#edc22e","#fff"]};
let g=[], puan=0, hamle=0, bitti=false, kazandi=false, yeniI=-1, birI=[];
let ist=depo("ist")||{enYuksek:0,enBuyuk:0};
function bos(){ return g.map((v,i)=>v?-1:i).filter(i=>i>=0); }
function ekle(){ const b=bos(); if(!b.length) return; const i=b[Math.floor(Math.random()*b.length)]; g[i]=Math.random()<.9?2:4; yeniI=i; }
function yeni(){ g=Array(16).fill(0); puan=0; hamle=0; bitti=false; kazandi=false; sonucGizle(); ekle(); ekle(); ciz(); }
function skorYaz(){ ist.enYuksek=Math.max(ist.enYuksek,puan); ist.enBuyuk=Math.max(ist.enBuyuk,Math.max(...g)); depo("ist",ist);
  $("s1").textContent=puan; $("s2").textContent=ist.enYuksek; $("s3").textContent=Math.max(...g); $("s4").textContent=hamle; }
function ciz(){ $("t48").innerHTML=g.map((v,i)=>{ const r=RENK[v]||["#3c3a32","#fff"]; const fs=v>=1024?"clamp(16px,6vw,30px)":v>=128?"clamp(18px,7vw,34px)":"";
  return `<div class="${i===yeniI?"yeni":""} ${birI.includes(i)?"bir":""}" style="${v?`background:${r[0]};color:${r[1]};`:""}${fs?"font-size:"+fs:""}">${v||""}</div>`; }).join(""); skorYaz(); }
function satirKaydir(a){ let s=a.filter(x=>x), out=[], birles=[]; for(let i=0;i<s.length;i++){ if(s[i]===s[i+1]){ out.push(s[i]*2); puan+=s[i]*2; birles.push(out.length-1); i++; } else out.push(s[i]); } while(out.length<4) out.push(0); return [out,birles]; }
function hareket(yon){
  if(bitti) return; const once=g.join(); birI=[];
  for(let k=0;k<4;k++){ let idx=[0,1,2,3].map(j=> yon==="sol"?k*4+j : yon==="sag"?k*4+3-j : yon==="yukari"?j*4+k : (3-j)*4+k);
    const [o,b]=satirKaydir(idx.map(i=>g[i])); idx.forEach((i,j)=>g[i]=o[j]); b.forEach(j=>birI.push(idx[j])); }
  if(g.join()===once) return; hamle++; ekle(); ciz();
  if(!kazandi && g.includes(2048)){ kazandi=true; sonucGoster("2048! 🏆", `${hamle} hamlede 2048'e ulaştın · Puan: ${puan}. Devam edebilirsin!`); }
  if(!bos().length && !g.some((v,i)=>(i%4<3&&v===g[i+1])||(i<12&&v===g[i+4]))){ bitti=true; sonucGoster("Oyun bitti", `Puan: ${puan} · En büyük kare: ${Math.max(...g)}`); }
}
document.addEventListener("keydown",e=>{ if(P.acik()) return; const m={ArrowLeft:"sol",ArrowRight:"sag",ArrowUp:"yukari",ArrowDown:"asagi",a:"sol",d:"sag",w:"yukari",s:"asagi"}[e.key]; if(m){ e.preventDefault(); hareket(m); } });
let bx=0,by=0; const t=$("t48");
t.addEventListener("touchstart",e=>{ bx=e.touches[0].clientX; by=e.touches[0].clientY; },{passive:true});
t.addEventListener("touchmove",e=>e.preventDefault(),{passive:false});
t.addEventListener("touchend",e=>{ const dx=e.changedTouches[0].clientX-bx, dy=e.changedTouches[0].clientY-by; if(Math.max(Math.abs(dx),Math.abs(dy))<25) return; hareket(Math.abs(dx)>Math.abs(dy)?(dx>0?"sag":"sol"):(dy>0?"asagi":"yukari")); });
let px=0,py=0,basili=false; t.addEventListener("pointerdown",e=>{ if(e.pointerType==="touch") return; basili=true; px=e.clientX; py=e.clientY; });
addEventListener("pointerup",e=>{ if(!basili) return; basili=false; const dx=e.clientX-px, dy=e.clientY-py; if(Math.max(Math.abs(dx),Math.abs(dy))<25) return; hareket(Math.abs(dx)>Math.abs(dy)?(dx>0?"sag":"sol"):(dy>0?"asagi":"yukari")); });
$("yeniB").onclick=yeni; $("sonraki").onclick=()=>{ if(bitti) yeni(); else sonucGizle(); };
$("paylasAc").onclick=()=>P.ac({baslik:["2048"], alt:"Puan: "+puan, kutular:[[puan,"Puan"],[Math.max(...g),"En büyük"],[hamle,"Hamle"]], davet:"Beni geçebilir misin?",
  metin:`7yirmi4 2048 🔢 Puanım: ${puan} · En büyük kare: ${Math.max(...g)}\nSen de dene 👉 ${SITE}`});
yeni();
"""
seo = '''  <h2>2048 oyunu nedir?</h2>
  <p>2048, 4×4'lük bir tabloda aynı sayıları kaydırarak birleştirdiğin popüler bir sayı bulmacasıdır. İki aynı kare çarpıştığında toplamları tek bir kareye dönüşür: 2+2=4, 4+4=8… Amaç 2048 karesine ulaşmaktır; ulaştıktan sonra daha yüksek puan için devam edebilirsin.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Telefonda parmağınla sağa, sola, yukarı ya da aşağı kaydır; bilgisayarda ok tuşlarını (veya W A S D) kullan.</li><li>Her hamlede tüm kareler o yöne kayar ve boş bir yere yeni bir 2 ya da 4 gelir.</li><li>Hamle yapacak yer kalmadığında oyun biter.</li></ol>
  <h2>2048 taktikleri</h2>
  <ul><li>En büyük kareyi bir köşede tut ve oradan uzaklaştırma.</li><li>Mümkün olduğunca iki yön (örneğin aşağı ve sol) kullan; üçüncü yönü yalnızca gerektiğinde kullan.</li><li>Büyük kareleri köşeden başlayarak bir sıra halinde diz.</li></ul>'''
sss = [("2048 ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("2048'e ulaşınca oyun biter mi?", "Hayır, 2048'e ulaştıktan sonra daha yüksek puan için oynamaya devam edebilirsin."),
       ("En yüksek puanım kaydediliyor mu?", "En yüksek puanın ve ulaştığın en büyük kare tarayıcında saklanır.")]
yaz("2048-oyunu", sayfa("2048-oyunu", "2048", "2048 Oyunu Oyna – Online Ücretsiz 2048 | 7yirmi4",
    "2048 oyna: kareleri kaydır, aynı sayıları birleştir, 2048'e ulaş. Telefonda kaydırma, bilgisayarda ok tuşları. Ücretsiz, sınırsız, en yüksek puan kaydı.",
    "2048, 2048 oyna, 2048 oyunu, online 2048, sayı birleştirme oyunu, zeka oyunu",
    "2048", "Kareleri kaydır, aynı sayıları birleştir ve 2048'e ulaş.", govde, seo, sss, js, "Bulmaca"))

# ======================= MAYIN TARLASI =======================
govde = seviye("9×9 · 10 mayın", "12×12 · 24 mayın", "16×16 · 40 mayın") + skor("Süre", "Kalan mayın", "Kazanılan", "En iyi süre") + '''  <style>
  .myn{display:grid;gap:2px;width:min(100%,520px);margin:0 auto 10px;user-select:none;touch-action:manipulation}
  .myn button{aspect-ratio:1;border:0;border-radius:4px;background:#b9c2cf;font-weight:900;font-size:clamp(11px,3.6vw,18px);padding:0;cursor:pointer;color:#16181d;box-shadow:inset 0 -2px 0 rgba(0,0,0,.15)}
  .myn button.acik{background:var(--kart);box-shadow:none;cursor:default;border:1px solid var(--cizgi)}
  .myn button.mayin{background:var(--vurgu)}
  .mod{display:flex;justify-content:center;gap:6px;margin-bottom:10px}
  .mod button{padding:8px 16px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;cursor:pointer}
  .mod button.secili{background:var(--yazi);color:var(--zemin)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="mod"><button id="mKaz" class="secili">⛏ Kaz</button><button id="mBay">🚩 Bayrak</button><button id="yeniB">↻ Yeni</button></div>
    <div class="myn" id="myn"></div>
    <p style="text-align:center;font-size:13px;color:var(--soluk);margin:0 0 4px">İpucu: bilgisayarda sağ tık, telefonda basılı tutma bayrak koyar.</p>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const AYAR={kolay:[9,10],orta:[12,24],zor:[16,40]};
const RENKS=["","#1565c0","#2e7d32","#c62828","#283593","#6d4c41","#00838f","#000","#555"];
let N=9, M=10, mayin=[], acik=[], bayrak=[], ilk=true, bitti=false, sure=0, zam=null, mod="kaz";
let ist=depo("ist")||{kazanilan:0,enIyi:{}};
function kom(i){ const r=Math.floor(i/N), c=i%N, o=[]; for(let dr=-1;dr<=1;dr++) for(let dc=-1;dc<=1;dc++){ if(!dr&&!dc) continue; const rr=r+dr, cc=c+dc; if(rr>=0&&rr<N&&cc>=0&&cc<N) o.push(rr*N+cc); } return o; }
function yeni(){ [N,M]=AYAR[ayar.seviye]; mayin=Array(N*N).fill(false); acik=Array(N*N).fill(false); bayrak=Array(N*N).fill(false); ilk=true; bitti=false; sure=0; clearInterval(zam); zam=null; sonucGizle(); $("myn").style.gridTemplateColumns=`repeat(${N},1fr)`; ciz(); }
function yerlestir(guv){ const yasak=new Set([guv,...kom(guv)]); const ad=karistir([...Array(N*N).keys()].filter(i=>!yasak.has(i))).slice(0,M); ad.forEach(i=>mayin[i]=true); }
function sayi(i){ return kom(i).filter(k=>mayin[k]).length; }
function skorYaz(){ $("s1").textContent=sureYaz(sure); $("s2").textContent=M-bayrak.filter(Boolean).length; $("s3").textContent=ist.kazanilan; const e=ist.enIyi[ayar.seviye]; $("s4").textContent=e?sureYaz(e):"-"; }
function ciz(){ $("myn").innerHTML=mayin.map((m,i)=>{ if(acik[i]){ if(m) return `<button class="acik mayin">💣</button>`; const n=sayi(i); return `<button class="acik" style="color:${RENKS[n]}">${n||""}</button>`; }
    return `<button data-i="${i}" aria-label="Kapalı hücre">${bayrak[i]?"🚩":(bitti&&m?"💣":"")}</button>`; }).join("");
  $("myn").querySelectorAll("button[data-i]").forEach(b=>{ const i=+b.dataset.i; let uzun=null, uzunOldu=false;
    b.onclick=()=>{ if(uzunOldu){ uzunOldu=false; return; } mod==="bay"?bayrakla(i):kaz(i); };
    b.oncontextmenu=e=>{ e.preventDefault(); bayrakla(i); };
    b.addEventListener("touchstart",()=>{ uzunOldu=false; uzun=setTimeout(()=>{ uzunOldu=true; bayrakla(i); if(navigator.vibrate) navigator.vibrate(30); },420); },{passive:true});
    b.addEventListener("touchend",()=>clearTimeout(uzun)); b.addEventListener("touchmove",()=>clearTimeout(uzun),{passive:true}); });
  skorYaz(); }
function bayrakla(i){ if(bitti||acik[i]) return; bayrak[i]=!bayrak[i]; ciz(); }
function kaz(i){
  if(bitti||bayrak[i]||acik[i]) return;
  if(ilk){ ilk=false; yerlestir(i); zam=setInterval(()=>{ if(!bitti){ sure++; skorYaz(); } },1000); }
  if(mayin[i]){ acik[i]=true; bitti=true; clearInterval(zam); mayin.forEach((m,k)=>{ if(m) acik[k]=true; }); ciz(); sonucGoster("Mayına bastın 💥", "Tekrar dene!"); return; }
  const y=[i]; while(y.length){ const k=y.pop(); if(acik[k]||bayrak[k]) continue; acik[k]=true; if(sayi(k)===0) kom(k).forEach(n=>{ if(!acik[n]) y.push(n); }); }
  ciz();
  if(acik.filter(Boolean).length===N*N-M){ bitti=true; clearInterval(zam); ist.kazanilan++; const e=ist.enIyi[ayar.seviye]; const rekor=!e||sure<e; if(rekor) ist.enIyi[ayar.seviye]=sure; depo("ist",ist); mayin.forEach((m,k)=>{ if(m) bayrak[k]=true; }); ciz();
    sonucGoster(rekor?"Yeni rekor! 🏆":"Kazandın! 🎉", `${SEVAD[ayar.seviye]} seviye ${sureYaz(sure)} sürede temizlendi`); }
}
$("mKaz").onclick=()=>{ mod="kaz"; $("mKaz").classList.add("secili"); $("mBay").classList.remove("secili"); };
$("mBay").onclick=()=>{ mod="bay"; $("mBay").classList.add("secili"); $("mKaz").classList.remove("secili"); };
$("yeniB").onclick=yeni; $("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>{ const kaz=bitti&&!mayin.some((m,k)=>m&&acik[k]); P.ac({baslik:["MAYIN","TARLASI"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[kaz?sureYaz(sure):"-","Süre"],[ist.kazanilan,"Kazanılan"],[M,"Mayın"]], davet:"Sen daha hızlı temizleyebilir misin?",
  metin:`7yirmi4 Mayın Tarlası (${SEVAD[ayar.seviye]}) 💣 ${kaz?sureYaz(sure)+" sürede temizledim!":"Bu sefer mayına bastım!"}\nSen de dene 👉 ${SITE}`}); };
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Online mayın tarlası oyna</h2>
  <p>Mayın Tarlası (Minesweeper), gizli mayınlara basmadan tüm güvenli kareleri açmaya çalıştığın klasik bir mantık oyunudur. 7yirmi4 sürümü tarayıcıda ücretsiz çalışır; ilk tıkladığın kare ve çevresi her zaman güvenlidir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Bir kareye dokunarak kaz. Açılan sayı, o karenin çevresindeki 8 karede kaç mayın olduğunu gösterir.</li><li>Mayın olduğunu düşündüğün kareye bayrak koy: bilgisayarda sağ tık, telefonda basılı tut ya da "Bayrak" modunu seç.</li><li>Mayın olmayan tüm kareleri açtığında kazanırsın.</li></ol>
  <h2>Seviyeler</h2>
  <table><thead><tr><th>Seviye</th><th>Alan</th><th>Mayın</th></tr></thead><tbody><tr><td>Kolay</td><td>9×9</td><td>10</td></tr><tr><td>Orta</td><td>12×12</td><td>24</td></tr><tr><td>Zor</td><td>16×16</td><td>40</td></tr></tbody></table>
  <h2>Taktikler</h2>
  <ul><li>"1" yazan bir karenin çevresinde tek kapalı kare kalmışsa o kare mayındır.</li><li>Bir sayının çevresindeki bayrak sayısı sayıya eşitse, diğer kapalı komşular güvenlidir.</li><li>Köşelerden ve kenarlardan başlayan desenler (1-2-1, 1-1) çözümü hızlandırır.</li></ul>'''
sss = [("Mayın tarlası ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Telefonda bayrak nasıl konur?", "Kareye basılı tut ya da üstteki Bayrak modunu seçip kareye dokun."),
       ("İlk tıklamada mayına basabilir miyim?", "Hayır, ilk açtığın kare ve çevresi her zaman mayınsızdır.")]
yaz("mayin-tarlasi", sayfa("mayin-tarlasi", "Mayın Tarlası", "Mayın Tarlası Oyna – Online Ücretsiz Minesweeper | 7yirmi4",
    "Online mayın tarlası oyna: kolay 9×9, orta 12×12, zor 16×16. İlk tık güvenli, telefonda basılı tutarak bayrak. Ücretsiz, sınırsız, en iyi süre kaydı.",
    "mayın tarlası, mayın tarlası oyna, minesweeper, online mayın tarlası, mayın tarlası oyunu, zeka oyunu",
    "Mayın Tarlası", "Mayınlara basmadan tüm güvenli kareleri aç.", govde, seo, sss, js, "Bulmaca"))

# ======================= HAFIZA KARTLARI =======================
govde = seviye("6 çift · 4×3", "8 çift · 4×4", "12 çift · 6×4") + skor("Hamle", "Süre", "Bulunan", "En az hamle") + '''  <style>
  .hfz{display:grid;gap:8px;width:min(100%,520px);margin:0 auto 12px;perspective:800px}
  .hfz button{aspect-ratio:3/4;border:0;padding:0;background:none;cursor:pointer;position:relative;transform-style:preserve-3d;transition:transform .35s}
  .hfz button.acik,.hfz button.bulundu{transform:rotateY(180deg)}
  .hfz button span{position:absolute;inset:0;border-radius:12px;display:grid;place-items:center;backface-visibility:hidden;-webkit-backface-visibility:hidden}
  .hfz .on{background:linear-gradient(135deg,#e01b28,#8f0a13);color:#fff;font-weight:900;font-size:clamp(16px,5vw,26px)}
  .hfz .arka{background:var(--kart);border:2px solid var(--cizgi);transform:rotateY(180deg);font-size:clamp(28px,9vw,48px)}
  .hfz button.bulundu .arka{border-color:var(--yesil);background:rgba(31,138,76,.08)}
  </style>
  <section class="kart" aria-live="polite">
    <div class="hfz" id="hfz"></div>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const EMO=["🍎","🚗","⚽","🎈","🐱","🌙","⭐","🎵","🍉","🐟","🌻","🚀","🏠","🎁","🍩","🐢","🦋","☕","🎲","🧩"];
const AY={kolay:[6,4],orta:[8,4],zor:[12,6]};
let kartlar=[], acikI=[], bulunan=0, hamle=0, sure=0, zam=null, kilit=false, bitti=false;
let ist=depo("ist")||{enAz:{}};
function yeni(){ const [n,s]=AY[ayar.seviye]; kartlar=karistir(karistir(EMO).slice(0,n).flatMap(e=>[e,e])).map(e=>({e,b:false})); acikI=[]; bulunan=0; hamle=0; sure=0; bitti=false; clearInterval(zam); zam=null; sonucGizle();
  $("hfz").style.gridTemplateColumns=`repeat(${s},1fr)`; ciz(); }
function skorYaz(){ $("s1").textContent=hamle; $("s2").textContent=sureYaz(sure); $("s3").textContent=bulunan+"/"+kartlar.length/2; const e=ist.enAz[ayar.seviye]; $("s4").textContent=e||"-"; }
function ciz(){ $("hfz").innerHTML=kartlar.map((k,i)=>`<button data-i="${i}" class="${k.b?"bulundu":acikI.includes(i)?"acik":""}" aria-label="Kart ${i+1}"><span class="on">7</span><span class="arka">${k.e}</span></button>`).join("");
  $("hfz").querySelectorAll("button").forEach(b=>b.onclick=()=>cevir(+b.dataset.i)); skorYaz(); }
function cevir(i){
  if(kilit||bitti||kartlar[i].b||acikI.includes(i)) return;
  if(!zam) zam=setInterval(()=>{ if(!bitti){ sure++; skorYaz(); } },1000);
  acikI.push(i); $("hfz").children[i].classList.add("acik");
  if(acikI.length===2){ hamle++; const [a,b]=acikI;
    if(kartlar[a].e===kartlar[b].e){ kartlar[a].b=kartlar[b].b=true; bulunan++; acikI=[]; setTimeout(ciz,350);
      if(bulunan===kartlar.length/2){ bitti=true; clearInterval(zam); const e=ist.enAz[ayar.seviye]; const rekor=!e||hamle<e; if(rekor) ist.enAz[ayar.seviye]=hamle; depo("ist",ist);
        setTimeout(()=>{ skorYaz(); sonucGoster(rekor?"Yeni rekor! 🏆":"Tebrikler! 🎉", `${hamle} hamle · ${sureYaz(sure)}`); },400); } }
    else { kilit=true; setTimeout(()=>{ acikI=[]; kilit=false; ciz(); },800); }
  }
  skorYaz();
}
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["HAFIZA","KARTLARI"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[hamle,"Hamle"],[sureYaz(sure),"Süre"],[ist.enAz[ayar.seviye]||"-","En az"]], davet:"Hafızana güveniyor musun?",
  metin:`7yirmi4 Hafıza Kartları (${SEVAD[ayar.seviye]}) 🧠 ${hamle} hamlede, ${sureYaz(sure)} sürede bitirdim!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Hafıza kartları oyunu</h2>
  <p>Kartları ikişer ikişer çevirip aynı resimleri eşleştirdiğin klasik bir <strong>hafıza oyunu</strong>dur (eşleştirme oyunu, memory). Çocuklardan yetişkinlere herkes için dikkat ve kısa süreli bellek egzersizidir. Ücretsiz, sınırsız ve telefonda çalışır.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Bir karta dokun, resmini gör; sonra ikinci bir kart çevir.</li><li>İki resim aynıysa kartlar açık kalır; farklıysa kısa süre sonra kapanır.</li><li>Tüm çiftleri en az hamlede ve en kısa sürede bulmaya çalış.</li></ol>
  <h2>İpuçları</h2>
  <ul><li>Kartların yerlerini satır satır hatırlamaya çalış.</li><li>Yeni bir kart açtığında önce daha önce gördüğün resimleri düşün.</li><li>Kolay seviyede başlayıp ısındıktan sonra zor seviyeye geç.</li></ul>'''
sss = [("Hafıza oyunu ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Çocuklar oynayabilir mi?", "Evet, metin okumayı gerektirmediği için her yaşa uygundur."),
       ("Rekorum kaydediliyor mu?", "Her seviyedeki en az hamle sayın tarayıcında saklanır.")]
yaz("hafiza-oyunu", sayfa("hafiza-oyunu", "Hafıza Kartları", "Hafıza Oyunu – Online Kart Eşleştirme Oyunu | 7yirmi4",
    "Hafıza kartları oyunu: kartları çevir, eşleri bul. Kolay, orta, zor seviye; hamle ve süre sayacı. Her yaşa uygun, ücretsiz online eşleştirme oyunu.",
    "hafıza oyunu, kart eşleştirme oyunu, eşleştirme oyunu, memory oyunu, hafıza kartları, çocuk oyunları",
    "Hafıza Kartları", "Kartları çevir, aynı resimleri eşleştir.", govde, seo, sss, js, "Hafıza oyunu"))

# ======================= SAYI BULMACA =======================
govde = seviye("3 haneli", "4 haneli", "5 haneli") + skor("Tahmin", "Çözülen", "Ortalama", "En az tahmin") + '''  <style>
  .giris{display:flex;justify-content:center;gap:6px;margin:4px 0 10px}
  .giris span{width:46px;height:56px;border:2px solid var(--cizgi);border-radius:10px;display:grid;place-items:center;font-size:28px;font-weight:900;background:var(--kart)}
  .giris span.dolu{border-color:var(--yazi)}
  .numpad{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;max-width:360px;margin:0 auto 8px}
  .numpad button{padding:13px 0;border:0;border-radius:10px;background:var(--cizgi);color:var(--yazi);font-size:20px;font-weight:800;cursor:pointer}
  .numpad button:disabled{opacity:.3}
  .numpad .genis{grid-column:span 2;background:var(--vurgu);color:#fff}
  .gecmis{list-style:none;padding:0;margin:8px auto 0;max-width:360px;max-height:260px;overflow:auto}
  .gecmis li{display:flex;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--cizgi);font-variant-numeric:tabular-nums;font-size:17px}
  .gecmis b{letter-spacing:3px} .art{color:var(--yesil);font-weight:800} .eks{color:var(--vurgu);font-weight:800}
  </style>
  <section class="kart" aria-live="polite">
    <p style="text-align:center;margin:0 0 6px;color:var(--soluk);font-size:14px">Rakamları farklı gizli sayıyı bul. <span class="art">+</span> doğru yerdeki, <span class="eks">−</span> yanlış yerdeki rakam sayısıdır.</p>
    <div class="giris" id="giris"></div>
    <div class="numpad" id="numpad"></div>
    <ul class="gecmis" id="gecmis"></ul>
''' + sonuc("Yeni sayı →") + '''  </section>'''
js = SEV_JS + r"""
const HANE={kolay:3,orta:4,zor:5};
let n=4, gizli="", yazilan="", tahminler=[], bitti=false;
let ist=depo("ist")||{cozulen:{},toplam:{},enAz:{}};
function yeni(){ n=HANE[ayar.seviye]; let d=karistir([0,1,2,3,4,5,6,7,8,9]); if(d[0]===0) d.push(d.shift()); gizli=d.slice(0,n).join(""); yazilan=""; tahminler=[]; bitti=false; sonucGizle(); ciz(); }
function skorYaz(){ const s=ayar.seviye, c=ist.cozulen[s]||0; $("s1").textContent=tahminler.length; $("s2").textContent=c; $("s3").textContent=c?(ist.toplam[s]/c).toFixed(1):"-"; $("s4").textContent=ist.enAz[s]||"-"; }
function ciz(){
  $("giris").innerHTML=[...Array(n)].map((_,i)=>`<span class="${yazilan[i]?"dolu":""}">${yazilan[i]||""}</span>`).join("");
  $("numpad").innerHTML=[1,2,3,4,5,6,7,8,9,0].map(d=>`<button data-d="${d}" ${yazilan.includes(String(d))||(d===0&&!yazilan.length)||bitti?"disabled":""}>${d}</button>`).join("")+`<button data-d="sil" class="" style="grid-column:span 2">⌫ Sil</button><button data-d="ok" class="genis" style="grid-column:span 3" ${yazilan.length<n||bitti?"disabled":""}>Tahmin et ✓</button>`;
  $("numpad").querySelectorAll("button").forEach(b=>b.onclick=()=>tus(b.dataset.d));
  $("gecmis").innerHTML=tahminler.slice().reverse().map((t,i)=>`<li><span>${tahminler.length-i}.</span><b>${t.s}</b><span><span class="art">+${t.a}</span> <span class="eks">−${t.e}</span></span></li>`).join("");
  skorYaz();
}
function tus(d){
  if(bitti) return;
  if(d==="sil"){ yazilan=yazilan.slice(0,-1); }
  else if(d==="ok"){ if(yazilan.length<n) return; let a=0,e=0; [...yazilan].forEach((c,i)=>{ if(gizli[i]===c) a++; else if(gizli.includes(c)) e++; });
    tahminler.push({s:yazilan,a,e}); yazilan="";
    if(a===n){ bitti=true; const s=ayar.seviye; ist.cozulen[s]=(ist.cozulen[s]||0)+1; ist.toplam[s]=(ist.toplam[s]||0)+tahminler.length; if(!ist.enAz[s]||tahminler.length<ist.enAz[s]) ist.enAz[s]=tahminler.length; depo("ist",ist);
      ciz(); sonucGoster("Buldun! 🎉", `Gizli sayı ${gizli} · ${tahminler.length} tahminde`); return; } }
  else if(yazilan.length<n && !yazilan.includes(d) && !(d==="0"&&!yazilan.length)) yazilan+=d;
  ciz();
}
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(/^[0-9]$/.test(e.key)) tus(e.key); else if(e.key==="Backspace") tus("sil"); else if(e.key==="Enter"){ e.preventDefault(); bitti?yeni():tus("ok"); } });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["SAYI","BULMACA"], alt:n+" haneli · "+SEVAD[ayar.seviye], kutular:[[tahminler.length,"Tahmin"],[ist.cozulen[ayar.seviye]||0,"Çözülen"],[ist.enAz[ayar.seviye]||"-","En az"]], davet:"Sen kaç tahminde bulursun?",
  metin:`7yirmi4 Sayı Bulmaca (${n} haneli) 🔢 ${bitti?tahminler.length+" tahminde buldum!":"oynuyorum"}\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Sayı bulmaca oyunu nedir?</h2>
  <p>Bilgisayarın tuttuğu, rakamları birbirinden farklı gizli sayıyı artı (+) ve eksi (−) ipuçlarıyla bulmaya çalıştığın klasik bir mantık oyunudur. Türkiye'de okullarda kâğıt kalemle oynanan "sayı bulmaca" oyununun online sürümüdür; dünyada "Bulls and Cows" ya da Mastermind olarak bilinir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Seviyeni seç: 3, 4 ya da 5 haneli sayı. Sayının rakamları birbirinden farklıdır ve 0 ile başlamaz.</li><li>Bir tahmin yaz ve "Tahmin et"e bas.</li><li><strong>+</strong> sayısı, tahminindeki kaç rakamın gizli sayıda <em>doğru yerde</em> olduğunu; <strong>−</strong> sayısı, kaç rakamın gizli sayıda olduğu ama <em>yanlış yerde</em> durduğunu gösterir.</li><li>Tüm rakamlar doğru yerde olduğunda (+4 gibi) sayıyı bulmuş olursun.</li></ol>
  <h2>Örnek</h2>
  <p>Gizli sayı 4271 olsun. 1234 tahmini için sonuç <strong>+1 −2</strong> olur: 2 doğru yerde; 1 ve 4 sayıda var ama yerleri yanlış; 3 sayıda yok.</p>
  <h2>Taktik</h2>
  <ul><li>İlk iki tahminde birbirinden tamamen farklı rakamlar kullan (örneğin 1234 ve 5678); hangi rakamların sayıda olduğunu hızla öğrenirsin.</li><li>Sonraki tahminlerde rakamların yerlerini değiştirerek + sayısını artır.</li></ul>'''
sss = [("Sayı bulmaca ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır."), ("Gizli sayıda aynı rakam iki kez olabilir mi?", "Hayır, rakamlar birbirinden farklıdır ve sayı 0 ile başlamaz."),
       ("Tahmin sınırı var mı?", "Hayır; amaç sayıyı olabildiğince az tahminde bulmaktır.")]
yaz("sayi-bulmaca", sayfa("sayi-bulmaca", "Sayı Bulmaca", "Sayı Bulmaca Oyunu – Artı Eksi ile Gizli Sayıyı Bul | 7yirmi4",
    "Sayı bulmaca oyna: rakamları farklı gizli sayıyı + ve − ipuçlarıyla bul. 3, 4 ve 5 haneli seviyeler, sınırsız oyun, istatistikler. Ücretsiz online mantık oyunu.",
    "sayı bulmaca, sayı bulmaca oyunu, artı eksi oyunu, gizli sayı bulma, bulls and cows, mastermind, zeka oyunu",
    "Sayı Bulmaca", "Gizli sayıyı artı ve eksi ipuçlarıyla bul.", govde, seo, sss, js, "Bulmaca"))
